import json, random, sys, time, os
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
os.environ["HF_HUB_OFFLINE"] = "1"
import train as t
import bitsandbytes as bnb
torch = t.torch
rank = int(sys.argv[1])
out = Path("D:/Ad-Prompt-Studio-V7") / sys.argv[2]
out.mkdir(parents=True, exist_ok=False)
data = here / "Golden-100"
ck = here.parent / "hf-qwen3-4b"
torch.manual_seed(707)
print(out, torch.cuda.get_device_name(), rank)
tok = t.AutoTokenizer.from_pretrained(ck, local_files_only=True)
rows = t.dataset(data/"train.jsonl", tok, 1024)
val = t.dataset(data/"validation.jsonl", tok, 1024)
assert (len(rows), len(val)) == (80, 10)
base = t.AutoModelForCausalLM.from_pretrained(ck, torch_dtype=torch.bfloat16,
    local_files_only=True, device_map={"":0}, attn_implementation="sdpa")
assert base.is_loaded_in_4bit
base.requires_grad_(False)
base.config.use_cache = False
base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
base.enable_input_require_grads()
m = t.get_peft_model(base, t.LoraConfig(r=rank,lora_alpha=rank*2,lora_dropout=.05,
    target_modules=["q_proj","k_proj","v_proj","o_proj","up_proj","gate_proj","down_proj"],
    task_type="CAUSAL_LM"))
m.print_trainable_parameters()
params = [p for p in m.parameters() if p.requires_grad]
opt = bnb.optim.AdamW8bit(params,lr=6e-5)
start = time.monotonic()
report = dict(rank=rank,trainable=sum(p.numel() for p in params),epochs=[],best=None)
def log(*args):
    print(round(time.monotonic()-start,1),"s",*args,"peak MiB",torch.cuda.max_memory_allocated()//2**20)
def save():
    tmp = out/"metrics.tmp"
    tmp.write_text(json.dumps(report,indent=2))
    tmp.replace(out/"metrics.json")
best = report["baseline"] = t.evaluate(m,val)
log("base validation loss",best)
save()
step = 0
for epoch,lr in enumerate([6e-5,5e-5,3e-5,2e-5,1e-5],1):
    random.Random(707+epoch).shuffle(rows)
    if epoch==1:
        rows.insert(0,rows.pop(max(range(len(rows)),key=lambda i:len(rows[i][0]))))
    total = 0
    m.train()
    for i in range(0,len(rows),4):
        step += 1
        opt.param_groups[0]["lr"] = lr*min(1,step/5)
        opt.zero_grad(set_to_none=True)
        for row in rows[i:i+4]:
            loss,_ = t.row_loss(m,row)
            (loss/4).backward()
            total += loss.item()
        torch.nn.utils.clip_grad_norm_(params,1.,error_if_nonfinite=True)
        opt.step()
        torch.cuda.synchronize()
        log("epoch",epoch,"rows",i+4,"step",step,"mean loss",round(total/(i+4),4))
    opt.zero_grad(set_to_none=True)
    score = t.evaluate(m,val)
    log("validation",score)
    report["epochs"].append(dict(epoch=epoch,train=total/80,validation=score))
    if score < best:
        m.save_pretrained(out/f"epoch-{epoch}")
        best = score
        report["best"] = epoch
    save()
    if epoch-(report["best"] or 0)>=2:
        break
print("Training done",report)
