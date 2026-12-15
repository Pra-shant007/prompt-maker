from review import *
import train as t
import os,time,random,hashlib,ctypes,gc,math
from peft import set_peft_model_state_dict
from safetensors.torch import load_file
from contextlib import contextmanager
import msvcrt
root=run.parent.parent/'Ad-Prompt-Studio-V6'/'director-01'
root.mkdir(parents=True,exist_ok=True)
lock=open(root/'worker.lock','a+b')
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
torch.set_num_threads(2)
statefile=here/'status.json'
state=json.loads(statefile.read_text()) if statefile.exists() else dict(start=time.time(),results=[],next_trial=0,selected=str(base),best=0)
end=state['start']+19800
def publish(phase,**kw):
    state.update(phase=phase,updated=time.strftime('%Y-%m-%d %H:%M:%S'),deadline=time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(end)),pid=os.getpid(),progress=kw)
    tmp=statefile.with_suffix('.tmp')
    tmp.write_text(json.dumps(state,indent=2))
    os.replace(tmp,statefile)
    print(state['updated'],phase,kw,flush=True)
def stop():
    return time.time()>=end or (here/'STOP').exists()
def weights(path):
    set_peft_model_state_dict(m,load_file(str(Path(path)/'adapter_model.safetensors')))
def measure():
    return {k:round(t.evaluate(m,rows[k]),6) for k in ('validation','camera_val','prior')}
def metric(v):
    return sum(w*(v[k]/state['baseline'][k]-1) for k,w in zip(('validation','camera_val','prior'),(.55,.15,.30)))
def best_save(label,val):
    score=metric(val)
    if score<state['best'] and val['prior']<1.04*state['baseline']['prior'] and val['validation']<state['baseline']['validation']:
        path=root/label
        m.save_pretrained(path)
        state.update(best=score,selected=str(path))
    return score
def trial(i):
    weights(base)
    torch.manual_seed(420+i)
    rng=random.Random(320+i)
    lr=[1.5e-5,3e-5,1e-5,2e-5,4e-5,8e-6][i%6]
    nc=[12,24,40,8,18][(i//2)%5]
    nr=[6,12,18][i%3]
    batch=[2,4,3][(i//3)%3]
    opt=torch.optim.AdamW(params,lr=lr,foreach=False,weight_decay=.01)
    low=math.inf
    for e in range(3):
        group=rows['films']+rng.sample(rows['camera'],nc)+rng.sample(rows['replay'],nr)
        rng.shuffle(group)
        m.train()
        opt.param_groups[0]['lr']=lr*[1,.7,.4][e]
        for j in range(0,len(group),batch):
            if stop() or time.time()>end-600:return
            if j%(batch*3)==0:publish('training',trial=i,epoch=e+1,rows=j,total=len(group),lr=lr)
            chunk=group[j:j+batch]
            opt.zero_grad(set_to_none=True)
            for row in chunk:
                loss,_=t.row_loss(m,row)
                (loss/len(chunk)).backward()
            torch.nn.utils.clip_grad_norm_(params,1,error_if_nonfinite=True)
            opt.step()
        val=measure()
        label=f'trial-{i:03d}-epoch-{e+1}'
        score=best_save(label,val)
        state['results'].append(dict(label=label,lr=lr,batch=batch,camera=nc,replay=nr,loss=val,metric=score))
        publish('validated',label=label,metric=score)
        if score>=low:break
        low=score
    opt.zero_grad(set_to_none=True)
def sample(label,seed):
    weights(state['selected'])
    m.eval()
    m.gradient_checkpointing_disable()
    m.config.use_cache=True
    folder=here/label
    folder.mkdir(exist_ok=True)
    (folder/'source.json').write_text(json.dumps(dict(model=state['selected'],seed=seed)))
    for name,b in tests.items():
        if stop():break
        publish('generating',folder=label,product=name)
        raw=studio_eval.render(tok,m,b,seed)
        (folder/(name+'.raw')).write_text(raw,encoding='utf8')
        try:
            obj=json.loads(raw,object_pairs_hook=exact)
            assert set(obj)=={'direction','shots','finishing'} and isinstance(obj['shots'],list) and len(obj['shots'])==4
            assert all(isinstance(s,str) and s.strip() for s in [obj['direction'],*obj['shots'],obj['finishing']])
        except (AssertionError,TypeError,ValueError):continue
        save(folder,name,raw)
    m.config.use_cache=False
    m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
try:
    if state.get('phase')=='complete':sys.exit(0)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    publish('loading')
    for file,h in json.loads((here/'manifest.json').read_text())['files'].items():
        assert hashlib.sha256((here/file).read_bytes()).hexdigest()==h
    tok,m=load(base,True)
    params=[p for p in m.parameters() if p.requires_grad]
    state['parameters']=sum(p.numel() for p in params)
    assert state['parameters']==47185920
    rows={}
    for k in ('films','camera','validation','camera_val','test','prior','replay'):
        path=here.parent/'studio-02/refined'/('train.jsonl' if k=='replay' else 'validation.jsonl') if k in ('prior','replay') else here/(k+'.jsonl')
        rows[k]=t.dataset(path,tok,900)
        assert len(rows[k])==len(path.read_text(encoding='utf8').splitlines())
    weights(base)
    state['baseline']=measure()
    state['initial_test']=t.evaluate(m,rows['test'])
    publish('baseline',loss=state['baseline'])
    while time.time()<end-600 and not stop():
        i=state['next_trial']
        trial(i)
        state['next_trial']=i+1
        gc.collect()
        torch.cuda.empty_cache()
        publish('trial finished',trial=i)
        if (i==0 or i%4==3) and time.time()<end-1100 and not stop():
            sample(f'preview-{i:03d}',224)
    if not stop():
        weights(state['selected'])
        state['final_test']=t.evaluate(m,rows['test'])
        sample('candidate',224)
    publish('stopped' if (here/'STOP').exists() else 'complete',selected=state['selected'])
except Exception as exc:
    publish('failed',error=str(exc))
    raise
finally:
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)

