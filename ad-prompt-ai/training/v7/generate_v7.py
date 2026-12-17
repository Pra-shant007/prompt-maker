"""Generate an unedited commercial from the best saved V7 adapter."""
import argparse, json, sys
from pathlib import Path
here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("brief")
parser.add_argument("--run", type=Path, default=Path("D:/Ad-Prompt-Studio-V7/gold-01"))
parser.add_argument("--seed", type=int, default=707)
args = parser.parse_args()
metrics = json.loads((args.run/"metrics.json").read_text())
if not metrics["best"]:
    sys.exit("No checkpoint has beaten the baseline yet.")
adapter = args.run / f"epoch-{metrics['best']}"
with (here/"Golden-100/train.jsonl").open(encoding="utf8") as data:
    system = json.loads(next(data))["prompt"][0]
sys.path.insert(0,str(here.parent))
import train as t
base = here.parent/"hf-qwen3-4b"
tok = t.AutoTokenizer.from_pretrained(base,local_files_only=True)
model = t.AutoModelForCausalLM.from_pretrained(base,torch_dtype=t.torch.bfloat16,
    local_files_only=True,device_map={"":0},attn_implementation="sdpa")
model = t.PeftModel.from_pretrained(model,adapter,local_files_only=True).eval()
ids = tok.apply_chat_template([system,dict(role="user",content=args.brief)],
    add_generation_prompt=True,enable_thinking=False,return_tensors="pt").to("cuda")
t.torch.manual_seed(args.seed)
with t.torch.inference_mode():
    output = model.generate(input_ids=ids,attention_mask=t.torch.ones_like(ids),
        max_new_tokens=1100,do_sample=True,temperature=.75,top_p=.92)
raw = tok.decode(output[0,ids.shape[1]:],skip_special_tokens=True)
print(raw,flush=True)
json.loads(raw)
