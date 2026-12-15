from studio import *
from studio_eval import cases,save
import studio,studio_eval
dest=out/'refined'
dest.mkdir(exist_ok=True)
def guided(brief):
    turn='slow rotation' in brief.lower() or 'slow turn' in brief.lower() or 'slow spin' in brief.lower()
    motion=('Move only the intact product as a rigid unit on a concealed axis. Begin in profile, turn continuously, settle at three quarters.' if turn else 'Lock the whole object and every part motionless. Only camera and distant environment move.')
    guide=system.split(' For slow rotation')[0]+' '+motion+' Use a 100mm macro at f/8 for jewelry, otherwise 50mm or 85mm. Name the real location. A single background event must remain physically separated from the product. Resolve it and hold the entire product for two seconds. Use specific visible details from this brief throughout.'
    return [dict(role='system',content=guide),dict(role='user',content=brief)]
studio_eval.messages=guided
def dataset():
    train,val=[],[]
    for fname in ('studio.txt','studio_more.txt'):
        sections=(here/fname).read_text(encoding='utf8').strip().split('\n\n')
        for i,section in enumerate(sections):
            brief,d,*shots,f=section.splitlines()
            assert len(shots)==4
            obj=dict(direction=d,shots=shots,finishing=f)
            row=dict(prompt=guided(brief),completion=[dict(role='assistant',content=json.dumps(obj,separators=(',',':')))])
            (val if i>=len(sections)-2 else train).append(json.dumps(row))
    for name,group in [('train',train),('validation',val)]:
        (dest/(name+'.jsonl')).write_text('\n'.join(group),encoding='utf8')
def fit():
    dataset()
    tok,m=load(Path(json.loads((out/'metrics.json').read_text())['best']),True)
    rows=t.dataset(dest/'train.jsonl',tok,900)
    val=t.dataset(dest/'validation.jsonl',tok,900)
    assert len(rows)==20 and len(val)==4
    opt=torch.optim.AdamW([p for p in m.parameters() if p.requires_grad],lr=2e-5,foreach=False)
    losses=[t.evaluate(m,val)]
    print('baseline',losses)
    best=run/'epoch-2'
    for epoch in range(1,4):
        random.Random(epoch+411).shuffle(rows)
        m.train()
        for i in range(0,len(rows),2):
            opt.zero_grad(set_to_none=True)
            for row in rows[i:i+2]:
                loss,n=t.row_loss(m,row)
                (loss/2).backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),1,error_if_nonfinite=True)
            opt.step()
            if (i+2)%4==0:print(epoch,i+2,loss.item())
        score=t.evaluate(m,val)
        if score<min(losses):
            best=run/f'refined-{epoch}'
            m.save_pretrained(best)
        losses.append(score)
        report=dict(validation_loss=losses,best=str(best),deployed=False)
        print(report)
        (dest/'metrics.json').write_text(json.dumps(report,indent=2))
        if losses.index(min(losses))<=epoch-2:break
if __name__=='__main__':
    if not (dest/'metrics.json').exists():fit()
    import gc
    gc.collect()
    torch.cuda.empty_cache()
    tok,m=load(Path(json.loads((dest/'metrics.json').read_text())['best']),False)
    m.eval()
    for name,b in cases.items():
        save(dest,name,studio_eval.render(tok,m,b))

