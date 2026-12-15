"""Write the Qwen3 attention-only PEFT weights as a GGUF LoRA adapter."""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "deps"))
import gguf
import numpy as np
from safetensors.numpy import load_file


def export(adapter, output):
    config = json.loads((adapter / "adapter_config.json").read_text(encoding="utf-8"))
    base = json.loads((HERE / "hf-qwen3-4b" / "config.json").read_text(encoding="utf-8"))
    if base["model_type"] != "qwen3" or config["peft_type"] != "LORA" or config.get("use_rslora"):
        raise ValueError("This exporter expects standard Qwen3 LoRA attention weights.")
    rank = config["r"]
    arch = gguf.MODEL_ARCH.QWEN3
    names = gguf.get_tensor_name_map(arch, base["num_hidden_layers"])
    writer = gguf.GGUFWriter(str(output), gguf.MODEL_ARCH_NAMES[arch])
    writer.add_type("adapter")
    writer.add_string("adapter.type", "lora")
    writer.add_float32("adapter.lora.alpha", config["lora_alpha"])
    tensors = load_file(str(adapter / "adapter_model.safetensors"))
    sides = {}
    for key, array in tensors.items():
        stem, separator, tail = key.removeprefix("base_model.model.").rpartition(".lora_")
        side = tail.split(".")[0].lower()
        if not separator or side not in ("a", "b") or array.ndim != 2:
            raise ValueError(f"Unexpected PEFT tensor {key}")
        mapped = names.get_name(stem + ".weight", try_suffixes=(".weight",))
        if not mapped or array.shape[0 if side == "a" else 1] != rank:
            raise ValueError(f"Invalid Qwen3 adapter mapping for {key}, shape {array.shape}")
        sides.setdefault(mapped, set()).add(side)
        writer.add_tensor(mapped + ".lora_" + side, np.ascontiguousarray(array, dtype=np.float16))
    if not sides or any(pair != {"a", "b"} for pair in sides.values()):
        raise ValueError("Every adapted weight must have an A and B tensor.")
    writer.write_header_to_file()
    writer.write_kv_data_to_file()
    writer.write_tensors_to_file()
    writer.close()
    print(f"Wrote {len(tensors)} tensors to {output}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("adapter", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    export(args.adapter, args.output)
