"""V5 rank-64 fine-tuning with resumable optimizer state, then shot-level preference tuning."""
from pathlib import Path
import hashlib,json,sys,time,os,socket,random,math
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
batch=here/'batch-01'
root=Path(sys.argv[1])
exp=root/'training-01'
exp.mkdir(parents=True,exist_ok=True)
resume=exp/'resume.pt'
status=here/'training-01-status.json'
clock=time.monotonic()
def publish(state,**more):
    data={'state':state,'updated':time.strftime('%Y-%m-%d %H:%M:%S'),**more}
    temp=status.with_suffix('.tmp')
    temp.write_text(json.dumps(data,indent=2))
    os.replace(temp,status)
    print(json.dumps(data),flush=True)

def busy():
    if (here/'PAUSE').exists():return 'PAUSE file'
    for port in [11441,11440]:
        with socket.socket() as sock:
            sock.settimeout(.15)
            if sock.connect_ex(('127.0.0.1',port))==0:return 'V4 desktop on '+str(port)

def check():
    cause=busy()
    if cause:
        publish('paused',reason=cause,checkpoint=resume.exists())
        raise SystemExit(75)

if (exp/'results.json').exists():raise SystemExit('This experiment is already complete.')
check()
manifest=json.loads((batch/'manifest.json').read_text())
fingerprint=hashlib.sha256((batch/'manifest.json').read_bytes()).hexdigest()
for filename,meta in manifest['files'].items():
    assert hashlib.sha256((batch/filename).read_bytes()).hexdigest()==meta['sha256']
publish('loading',resume=resume.exists())
import train as t
from peft import get_peft_model_state_dict,set_peft_model_state_dict
torch=t.torch
check()
if torch.cuda.mem_get_info()[0]<5*1024**3:
    publish('paused',reason='GPU in use',checkpoint=resume.exists())
    raise SystemExit(75)
torch.manual_seed(7123)
ck=here.parent/'hf-qwen3-4b'
pilot=root/'pilot-01/best/adapter'
tok=t.AutoTokenizer.from_pretrained(ck,local_files_only=True)
def examples(split):
    name=split+'.jsonl'
    items=t.dataset(batch/name,tok,1100)
    assert len(items)==manifest['files'][name]['rows'],'Unexpected truncation'
    return items
def pairs(split):
    result=[]
    for line in (batch/(split+'-pairs.jsonl')).read_text().splitlines():
        obj=json.loads(line)
        prompt=tok.apply_chat_template(obj['prompt'],tokenize=False,add_generation_prompt=True,enable_thinking=False)
        pair=[]
        for key in ('chosen','rejected'):
            text=obj[key][0]['content']
            target=json.dumps(json.loads(text)['shots'][1],ensure_ascii=False)[1:-1]
            context=tok.encode(prompt+text[:text.index(target)],add_special_tokens=False)
            ids=tok.encode(target,add_special_tokens=False)
            assert 8<len(ids) and len(context)+len(ids)<1100
            pair.append((context+ids,len(context)))
        assert pair[0][0][:pair[0][1]]==pair[1][0][:pair[1][1]]
        result.append(pair)
    return result
rows=examples('train')
validation=examples('validation')
pref=pairs('train')
valpairs=pairs('validation')
check()
base=t.AutoModelForCausalLM.from_pretrained(ck,torch_dtype=torch.bfloat16,local_files_only=True,device_map={'':0},attn_implementation='sdpa')
assert base.is_loaded_in_4bit
base.requires_grad_(False)
base.config.use_cache=False
base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
base.enable_input_require_grads()
model=t.PeftModel.from_pretrained(base,pilot,is_trainable=True)
params=[p for p in model.parameters() if p.requires_grad]
assert sum(p.numel() for p in params)==47185920
model.print_trainable_parameters()
def optimizer(lr):
    return torch.optim.AdamW(params,lr=lr,weight_decay=0.01,foreach=False)
opt=optimizer(2e-5)
state={'fingerprint':fingerprint,'stage':0,'offset':0,'metrics':[],'best':'pilot','best_loss':math.inf,'wins':0,'running':0.0}
def save():
    temp=resume.with_suffix('.tmp')
    torch.save(dict(state=state,weights=get_peft_model_state_dict(model),optimizer=opt.state_dict(),
                    cpu=torch.get_rng_state(),gpu=torch.cuda.get_rng_state()),temp)
    os.replace(temp,resume)
def best_path():
    return pilot if state['best']=='pilot' else exp/state['best']
def load_best():
    from safetensors.torch import load_file
    set_peft_model_state_dict(model,load_file(str(best_path()/'adapter_model.safetensors')))
def measure(samples,cases):
    model.eval()
    loss,count,wins,gaps=0,0,0,[]
    with torch.no_grad():
        for row in samples:
            check()
            value,n=t.row_loss(model,row)
            loss+=value.item()*n
            count+=n
        for a,b in cases:
            check()
            gap=t.row_loss(model,b)[0].item()-t.row_loss(model,a)[0].item()
            gaps.append(round(gap,6))
            wins+=int(gap>0)
    return {'loss':loss/count,'correct_pairs':wins,'pairs':len(cases),'margins':gaps}
def evaluate(label):
    m=measure(validation,valpairs)
    state['metrics'].append(dict(stage=label,**m))
    if m['loss']<state['best_loss'] and m['correct_pairs']>=state['wins']:
        if label!='pilot':
            model.save_pretrained(exp/label,safe_serialization=True)
        state.update(best=label,best_loss=m['loss'],wins=m['correct_pairs'])
    publish('validation',phase=label,best=state['best'],**m)
def progress(name,n):
    publish('training',phase=name,completed=state['offset'],total=n,mean_loss=state['running']/max(1,state['offset']),
            peak_GiB=round(torch.cuda.max_memory_allocated()/2**30,3),best=state['best'])
def step():
    torch.nn.utils.clip_grad_norm_(params,1.0,error_if_nonfinite=True)
    opt.step()
    opt.zero_grad(set_to_none=True)
if resume.exists():
    blob=torch.load(resume,map_location='cpu',weights_only=True)
    state=blob['state']
    assert state['fingerprint']==fingerprint
    set_peft_model_state_dict(model,blob['weights'])
    opt.load_state_dict(blob['optimizer'])
    torch.set_rng_state(blob['cpu'])
    torch.cuda.set_rng_state(blob['gpu'])
    del blob
    publish('resuming',stage=state['stage'],completed=state['offset'])
else:
    evaluate('pilot')
    save()
while state['stage']<2:
    epoch=state['stage']
    name='sft-'+str(epoch+1)
    order=list(range(len(rows)))
    random.Random(310+epoch).shuffle(order)
    model.train()
    for pos in range(state['offset'],len(order),4):
        step_ids=order[pos:pos+4]
        fraction=(epoch*len(order)+pos)/(2*len(order))
        opt.param_groups[0]['lr']=3e-5*(.25+.75*(1+math.cos(math.pi*fraction))/2)
        for idx in step_ids:
            check()
            loss,_=t.row_loss(model,rows[idx])
            if not torch.isfinite(loss):raise ValueError('Nonfinite training loss')
            (loss/len(step_ids)).backward()
            state['running']+=loss.detach().item()
        step()
        state['offset']=pos+len(step_ids)
        if state['offset']%12==0 or state['offset']==len(order):
            progress(name,len(order))
        if state['offset']%24==0 or state['offset']==len(order):save()
    evaluate(name)
    state.update(stage=epoch+1,offset=0,running=0.0)
    save()
if state['stage']==2:
    # Compare only the conflicting shot. Freeze the SFT reference through cached scores.
    # Normalize token log probabilities to reduce bias toward short negative answers.
    if 'reference' not in state:
        load_best()
        opt=optimizer(5e-6)
        model.eval()
        ref=[]
        with torch.no_grad():
            for a,b in pref:
                check()
                ref.append(t.row_loss(model,b)[0].item()-t.row_loss(model,a)[0].item())
        state['reference']=ref
        save()
    model.eval() # disable dropout while retaining autograd for the pair comparison
    beta=2.0
    for pos in range(state['offset'],len(pref),2):
        group=pref[pos:pos+2]
        for j,(a,b) in enumerate(group):
            check()
            with torch.no_grad():
                relative=t.row_loss(model,b)[0]-t.row_loss(model,a)[0]-state['reference'][pos+j]
                weight=beta*torch.sigmoid(-beta*relative)
                state['running']+=torch.nn.functional.softplus(-beta*relative).item()
            # Exact first derivative of the normalized preference objective, with a small chosen-text anchor.
            for item,factor in ((a,weight+.15),(b,-weight)):
                check()
                loss,_=t.row_loss(model,item)
                (loss*factor/len(group)).backward()
        step()
        state['offset']=pos+len(group)
        progress('preference',len(pref))
        if state['offset']%6==0:save()
    evaluate('preference')
    state.update(stage=3,offset=0)
    save()
load_best()
test=measure(examples('test'),pairs('test'))
report={'validation':state['metrics'],'selected':state['best'],'selected_path':str(best_path()),
        'test':test,'trainable':47185920,'manifest_sha256':fingerprint,'deployed':False}
(exp/'results.json').write_text(json.dumps(report,indent=2))
(here/'training-01-results.json').write_text(json.dumps(report,indent=2))
publish('complete',selected=state['best'],test=test,deployed=False)
