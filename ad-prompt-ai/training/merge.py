"""Merge the studio's attention LoRA into a separate Ollama-compatible GGUF."""
import os, struct, sys, json
from pathlib import Path
os.environ["OPENBLAS_NUM_THREADS"] = "2"
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here / "deps"))
import gguf
import numpy as np

run = Path(sys.argv[1])
models = here.parent / "models"
layers = json.loads((models / "manifests/registry.ollama.ai/library/qwen3/4b").read_bytes())["layers"]
files = {x["mediaType"].split(".")[-1]: models / "blobs" / x["digest"].replace(":", "-") for x in layers}
base = gguf.GGUFReader(str(files["model"]))
adapter = gguf.GGUFReader(str(run / "ad-prompt-lora.gguf"))
weights = {t.name:t.data.astype(np.float32) for t in adapter.tensors}
alpha = float(adapter.fields["adapter.lora.alpha"].parts[-1][0])
stage = Path(sys.argv[2]) if len(sys.argv)>2 else run
dest = stage / "merged.gguf"
q8 = gguf.GGMLQuantizationType.Q8_0
with files["model"].open("rb") as source, dest.open("wb") as out:
    header = bytearray(source.read(base.data_offset))
    out.write(header)
    count = 0
    for t in base.tensors:
        dtype = t.tensor_type
        data = t.data
        if t.name + ".lora_a" in weights:
            a = weights.pop(t.name + ".lora_a")
            b = weights.pop(t.name + ".lora_b")
            w = gguf.dequantize(t.data, dtype)
            assert (b.shape[0],a.shape[1]) == w.shape
            w += (b @ a) * (alpha / a.shape[0])
            assert np.isfinite(w).all()
            data = gguf.quantize(w, q8)
            dtype = q8
            count += 1
            if count % 36 == 0:
                print("Merged", count, flush=True)
        pos = t.field.offset + sum(x.nbytes for x in t.field.parts[:-2])
        assert struct.unpack_from("<IQ", header, pos) == (int(t.tensor_type), t.data_offset - base.data_offset)
        out.write(bytes(-out.tell() % base.alignment))
        struct.pack_into("<IQ", header, pos, int(dtype), out.tell() - base.data_offset)
        out.write(data)
    assert count == 144 and not weights
    out.seek(0)
    out.write(header)
check = gguf.GGUFReader(str(dest))
assert len(check.tensors) == len(base.tensors)
assert all(x.name == y.name and list(x.shape) == list(y.shape) for x,y in zip(check.tensors,base.tensors))
template = files["template"].read_text(encoding="utf8")
params = json.loads(files["params"].read_bytes())
lines = ['FROM ./merged.gguf', 'TEMPLATE """' + template + '"""']
for key, value in params.items():
    for item in (value if isinstance(value,list) else [value]):
        lines.append(f"PARAMETER {key} {json.dumps(item)}")
(stage / "Modelfile").write_text("\n".join(lines)+"\n", encoding="utf8")
