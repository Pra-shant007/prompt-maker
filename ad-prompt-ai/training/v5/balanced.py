from contrast import *
target=out/'balanced'
target.mkdir(exist_ok=True)
def fit_joint():
    tok,m=load(run/'refined-3',True)
    items=pairs(tok)
    rows=t.dataset(dest/'train.jsonl',tok,900)
    val=t.dataset(dest/'validation.jsonl',tok,900)
    opt=torch.optim.AdamW([p for p in m.parameters() if p.requires_grad],lr=8e-6,foreach=False)
    @torch.no_grad()
    def check():
        m.eval()
        gaps=[(t.row_loss(m,b)[0]-t.row_loss(m,a)[0]).item() for a,b in items[20:]]
        return dict(loss=t.evaluate(m,val),gaps=gaps,correct=sum(g>0 for g in gaps))
    baseline=check()
    report=dict(baseline=baseline,deployed=False,epochs=[])
    print(baseline)
    best=run/'refined-3'
    value=baseline['loss']-.04*baseline['correct']
    order=list(range(20))
    for epoch in range(2):
        random.Random(700+epoch).shuffle(order)
        for pos in range(0,20,2):
            opt.zero_grad(set_to_none=True)
            for idx in order[pos:pos+2]:
                m.train()
                (t.row_loss(m,rows[idx])[0]*.5).backward()
                m.eval()
                a,b=items[idx]
                with torch.no_grad():
                    margin=t.row_loss(m,b)[0]-t.row_loss(m,a)[0]
                    w=.25*torch.sigmoid(2*(.4-margin))
                for row,coef in [(a,w),(b,-w)]:
                    (t.row_loss(m,row)[0]*coef).backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),1,error_if_nonfinite=True)
            opt.step()
            print(epoch+1,pos+2)
        info=check()
        report['epochs'].append(info)
        metric=info['loss']-.04*info['correct']
        if metric<value and info['loss']<=baseline['loss']+.04:
            best=run/f'balanced-{epoch+1}'
            m.save_pretrained(best)
            value=metric
        report['selected']=str(best)
        print(report)
        (target/'metrics.json').write_text(json.dumps(report,indent=2))
        if best.name!=f'balanced-{epoch+1}':break
    return best
def strict(raw):
    def unique(seq):
        if len(dict(seq))!=len(seq):raise ValueError('duplicate key')
        return dict(seq)
    try:
        parsed=json.loads(raw,object_pairs_hook=unique)
        return isinstance(parsed,dict) and set(parsed)=={'direction','shots','finishing'} and isinstance(parsed['shots'],list) and len(parsed['shots'])==4 and all(isinstance(s,str) and s.strip() for s in [parsed['direction'],*parsed['shots'],parsed['finishing']])
    except ValueError:return False
if __name__=='__main__':
    import gc
    torch.set_num_threads(2)
    path=target/'metrics.json'
    best=Path(json.loads(path.read_text())['selected']) if path.exists() else fit_joint()
    gc.collect()
    torch.cuda.empty_cache()
    tok,m=load(best,False)
    m.eval()
    for name,brief in cases.items():
        raw=studio_eval.render(tok,m,brief)
        if strict(raw):save(target,name,raw)
        else:
            (target/(name+'.raw')).write_text(raw,encoding='utf8')
            print('Rejected',name)

