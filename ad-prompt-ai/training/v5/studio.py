from pathlib import Path
import json,sys,random
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import train as t
torch=t.torch
root=Path('D:/Ad-Prompt-Studio-V5')
start=root/'training-01/sft-2'
run=root/'studio-02'
out=here/'studio-02'
out.mkdir(exist_ok=True)
run.mkdir(exist_ok=True)
system="""Direct one 15s vertical product-only luxury film in English. Invent a specific lived-in location whose geometry echoes one named feature. Tell a visual story through one physically caused change in that place. Protect exact details, keep every component attached. No people, copy, extra hero props or generic studio. JSON only: direction (short original title | product, practical mount, place and connection), shots (four paragraphs for 0-4,4-8,8-12,12-15s), finishing (palette and synchronized sound). Specify a real full-frame lens, motivated camera paths, focus and light. For slow rotation show the whole object turning on its support through every shot, easing into a complete portrait held two seconds. Preserve screen direction. Resolve the event once, with no vanished objects returning."""
def messages(brief):
    return [dict(role='system',content=system),dict(role='user',content=brief)]
def data():
    rows=[]
    for section in (here/'studio.txt').read_text(encoding='utf8').strip().split('\n\n'):
        brief,d,*shots,f=section.splitlines()
        assert len(shots)==4
        answer=json.dumps(dict(direction=d,shots=shots,finishing=f),separators=(',',':'))
        rows.append(json.dumps(dict(prompt=messages(brief),completion=[dict(role='assistant',content=answer)])))
    assert len(rows)==14
    for name,group in [('train',rows[:-2]),('validation',rows[-2:])]:
        (out/(name+'.jsonl')).write_text('\n'.join(group),encoding='utf8')
def load(path,training):
    torch.manual_seed(397)
    ck=here.parent/'hf-qwen3-4b'
    tok=t.AutoTokenizer.from_pretrained(ck,local_files_only=True)
    base=t.AutoModelForCausalLM.from_pretrained(ck,torch_dtype=torch.bfloat16,local_files_only=True,device_map={'':0},attn_implementation='sdpa')
    if training:
        base.requires_grad_(False)
        base.config.use_cache=False
        base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
        base.enable_input_require_grads()
    model=t.PeftModel.from_pretrained(base,path,is_trainable=training)
    return tok,model
if __name__=='__main__':
    data()
    assert not (out/'metrics.json').exists()
    tok,m=load(start,True)
    rows=t.dataset(out/'train.jsonl',tok,900)
    val=t.dataset(out/'validation.jsonl',tok,900)
    assert len(rows)==12 and len(val)==2
    params=[p for p in m.parameters() if p.requires_grad]
    m.print_trainable_parameters()
    opt=torch.optim.AdamW(params,lr=5e-5,foreach=False)
    losses=[t.evaluate(m,val)]
    print('baseline',losses,flush=True)
    best=start
    for epoch in range(1,6):
        m.train()
        random.Random(epoch).shuffle(rows)
        opt.param_groups[0]['lr']=[5e-5,5e-5,4e-5,3e-5,2e-5][epoch-1]
        for i in range(0,len(rows),2):
            opt.zero_grad(set_to_none=True)
            for row in rows[i:i+2]:
                loss,n=t.row_loss(m,row)
                (loss/2).backward()
            torch.nn.utils.clip_grad_norm_(params,1,error_if_nonfinite=True)
            opt.step()
            print(epoch,i+2,loss.item(),flush=True)
        score=t.evaluate(m,val)
        if score<min(losses):
            best=run/f'epoch-{epoch}'
            m.save_pretrained(best)
        losses.append(score)
        report=dict(validation_loss=losses,best=str(best),deployed=False)
        print(report,flush=True)
        (out/'metrics.json').write_text(json.dumps(report,indent=2))
        if losses.index(min(losses))<=epoch-2:break

