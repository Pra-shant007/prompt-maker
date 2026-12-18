"""V7.1 local Ring-450 continuation. Never overwrite a previous run."""
from pathlib import Path
import sys, os, time, json, random, math, hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
os.environ["HF_HUB_OFFLINE"]="1"
import train as t
import bitsandbytes as bnb
from safetensors import safe_open
torch=t.torch
rank=int(sys.argv[1])
assert rank>=64
home=Path("D:/Ad-Prompt-Studio-V7")
out=home/sys.argv[2]
resume="--resume" in sys.argv
out.mkdir(exist_ok=resume)
previous=json.loads((out/"metrics.json").read_text("utf8")) if resume else {}
if resume:
    assert previous["status"]=="training" and previous["rank"]==rank
    sys.stdout=(here/(out.name+".log")).open("a",encoding="utf8",buffering=1)
    print("Resuming",time.ctime())
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
legacy_resume=resume and not (out/"resume.pt").exists()
old=out/"progress-2" if legacy_resume else home/"gold-01/epoch-2"
source_rank=rank if legacy_resume else 64
data=here/"ring-library/Ring-450/splits"
basepath=here.parent/"hf-qwen3-4b"
start=time.monotonic()
def log(*x):
    print(round(time.monotonic()-start,1),"s",*x,"peak MiB",torch.cuda.max_memory_allocated()//2**20,flush=True)
torch.manual_seed(710)
log(torch.cuda.get_device_name(),out,rank)
tok=t.AutoTokenizer.from_pretrained(basepath,local_files_only=True)
train,val,test=[t.dataset(data/(s+".jsonl"),tok,2048) for s in ("train","validation","test")]
assert [len(train),len(val),len(test)]==[360,45,45]
assert len({tuple(ids[:n]) for ids,n in train+val+test})==450
lengths=[len(r[0]) for r in train+val+test]
log("train/validation/test=360/45/45 tokens",min(lengths),max(lengths),"over old cap",sum(x>1024 for x in lengths))
system=json.loads((data/"train.jsonl").read_text("utf8").splitlines()[0])["prompt"][0]
base=t.AutoModelForCausalLM.from_pretrained(basepath,torch_dtype=torch.bfloat16,device_map={"":0},attn_implementation="sdpa",local_files_only=True)
assert base.is_loaded_in_4bit
base.requires_grad_(False)
base.config.use_cache=False
base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
base.enable_input_require_grads()
cfg=t.LoraConfig.from_pretrained(old)
assert cfg.r==source_rank and cfg.lora_alpha==source_rank*2
cfg.r=rank
cfg.lora_alpha=2*rank
cfg.inference_mode=False
m=t.get_peft_model(base,cfg)
params=[p for p in m.parameters() if p.requires_grad]
# Preserve B @ A and alpha/r. New A rows retain random initialisation, new B columns start at zero.
with torch.no_grad(),safe_open(str(old/"adapter_model.safetensors"),framework="pt",device="cpu") as weights:
    used=set()
    for name,p in m.named_parameters():
        if not p.requires_grad: continue
        key=name.replace(".default.",".")
        w=weights.get_tensor(key)
        used.add(key)
        if ".lora_A." in name:
            assert w.shape==(source_rank,p.shape[1])
            p[:source_rank].copy_(w)
        else:
            assert ".lora_B." in name and w.shape==(p.shape[0],source_rank)
            p.zero_()
            p[:,:source_rank].copy_(w)
    assert used==set(weights.keys()) and len(used)==504
m.print_trainable_parameters()
opt=bnb.optim.AdamW8bit(params,lr=3e-5)
def loss(row,back=False):
    ids,prefix=row
    x=torch.tensor([ids],device="cuda")
    states=base.model(input_ids=x,use_cache=False).last_hidden_state[0,prefix-1:-1]
    h=states.detach().requires_grad_(back)
    count=len(h)
    total=torch.zeros((),device="cuda")
    for a in range(0,count,96):
        z=base.lm_head(h[a:a+96])
        part=torch.nn.functional.cross_entropy(z.float(),x[0,prefix+a:prefix+a+96],reduction="sum")/count
        if back: (part/4).backward()
        total+=part.detach()
        del z,part
    if back: states.backward(h.grad)
    return total.item(),count
@torch.no_grad()
def evaluate(rows):
    m.eval()
    values=[loss(r) for r in rows]
    result=sum(v*n for v,n in values)/sum(n for v,n in values)
    assert math.isfinite(result)
    return result
report=dict(version="7.1",source=str(old),rank=rank,trainable=sum(p.numel() for p in params),train=360,validation=45,test=45,context=2048,generation_limit=2048,max_tokens=max(lengths),system=system,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in data.glob("*.jsonl")},best=None,epochs=[],status="baseline")
def save():
    tmp=out/"metrics.tmp"
    tmp.write_text(json.dumps(report,indent=2),encoding="utf8")
    tmp.replace(out/"metrics.json")
step=0
initial_total=0
first_epoch=1
offset=0
if resume:
    assert report["sha256"]==previous["sha256"]
    if (out/"resume.pt").exists():
        state=torch.load(out/"resume.pt",map_location="cpu",weights_only=True)
        report=state["report"]
        assert report["sha256"]==previous["sha256"]
        with torch.no_grad():
            for name,p in m.named_parameters():
                if p.requires_grad:p.copy_(state["weights"][name])
        opt.load_state_dict(state["optimizer"])
        torch.set_rng_state(state["cpu"])
        torch.cuda.set_rng_state(state["gpu"])
        initial_total=state["total"]
        del state
    else:
        assert previous["epoch"]==1 and previous["rows"]>=240 and not previous["epochs"]
        report.update(epoch=1,rows=240,step=60,baseline=previous["baseline"],status="training",optimizer_restart_step=60)
        initial_total=240*1.6742
    first_epoch,offset,step=report["epoch"],report["rows"],report["step"]
    log("restored epoch",first_epoch,"rows",offset,"step",step,"split hashes verified")
save()
m.eval()
with torch.no_grad():
    short=(val[0][0][:val[0][1]+110],val[0][1])
    ref=t.row_loss(m,short)[0].item()
    check=loss(short)[0]
    log("loss check",ref,check)
    assert abs(ref-check)<0.01
if not resume:report["baseline"]=evaluate(val)
best=min([report["baseline"]]+[e["validation"] for e in report["epochs"]])
log("V7 validation",best)
report["status"]="training"
save()
for epoch,lr in enumerate([3e-5,2e-5,1.2e-5,6e-6],1):
    if epoch<first_epoch:continue
    rows=train.copy()
    random.Random(711+epoch).shuffle(rows)
    if epoch==1:
        longest=sorted(rows,key=lambda r:len(r[0]),reverse=True)[:2]
        for n,row in zip([0,7],longest):
            rows.remove(row);rows.insert(n,row)
    total=initial_total if epoch==first_epoch else 0
    m.train()
    for i in range(offset if epoch==first_epoch else 0,len(rows),4):
        step+=1
        opt.param_groups[0]["lr"]=lr*min(1,step/8)
        if "optimizer_restart_step" in report:
            opt.param_groups[0]["lr"]*=min(1,(step-report["optimizer_restart_step"])/5)
        opt.zero_grad(set_to_none=True)
        for r in rows[i:i+4]:
            value,_=loss(r,True)
            assert math.isfinite(value)
            total+=value
        norm=torch.nn.utils.clip_grad_norm_(params,1.,error_if_nonfinite=True)
        opt.step()
        torch.cuda.synchronize()
        log("epoch",epoch,"rows",i+4,"/360 step",step,"loss",round(total/(i+4),4),"grad",round(norm.item(),3))
        report.update(epoch=epoch,rows=i+4,step=step,elapsed_s=round(time.monotonic()-start),peak_MiB=torch.cuda.max_memory_allocated()//2**20)
        if (i+4)%20==0 or step==61:
            tmp=out/"resume.tmp"
            torch.save(dict(report=report,total=total,weights={n:p.detach() for n,p in m.named_parameters() if p.requires_grad},
                       optimizer=opt.state_dict(),cpu=torch.get_rng_state(),gpu=torch.cuda.get_rng_state()),tmp)
            tmp.replace(out/"resume.pt")
            log("full checkpoint saved",step)
        save()
    opt.zero_grad(set_to_none=True)
    score=evaluate(val)
    log("validation",score)
    report["epochs"].append(dict(epoch=epoch,train=total/360,validation=score))
    if score<best:
        m.save_pretrained(out/f"epoch-{epoch}")
        best=score
        report["best"]=epoch
    save()
    if epoch-(report["best"] or 0)>=2:break
if not report["best"]:
    report["status"]="no improvement";save();sys.exit(1)
from peft import set_peft_model_state_dict
from safetensors.torch import load_file
state=load_file(out/f"epoch-{report['best']}"/"adapter_model.safetensors")
result=set_peft_model_state_dict(m,state)
assert not result.unexpected_keys
report["test_loss"]=evaluate(test)
report["status"]="trained"
save()
log("Training complete",report["best"],report["test_loss"])
