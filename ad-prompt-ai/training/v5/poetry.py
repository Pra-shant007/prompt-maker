from balanced import *
import gc
poet=out/'poetry'
poet.mkdir(exist_ok=True)
def poetry_prompt(brief):
    msg=guided(brief)
    msg[0]['content']+=' Visual poetry by forced perspective. Choose a real distant shape that matches a specific product detail. Camera parallax briefly aligns these shapes, then reveals the complete product. Only an optical connection. Keep all distant objects far away and physically separate. Describe the alignment precisely. Preserve the product material, colors, geometry and count. Never start the title with The Last.'
    return msg
def train_poetry():
    rows=[]
    for line in (here/'poetry.txt').read_text(encoding='utf8').splitlines():
        b,title,setting,*shots,f=line.split('|')
        assert len(shots)==4
        obj=dict(direction=title+' | '+setting,shots=shots,finishing=f)
        rows.append(json.dumps(dict(prompt=poetry_prompt(b),completion=[dict(role='assistant',content=json.dumps(obj,separators=(',',':')))])))
    assert len(rows)==10
    tok,m=load(run/'refined-3',True)
    def get(name,data):
        fn=poet/(name+'.jsonl')
        fn.write_text('\n'.join(data),encoding='utf8')
        return t.dataset(fn,tok,1000)
    train=get('train',rows[:8])
    val=get('validation',rows[8:])
    prior=t.dataset(dest/'validation.jsonl',tok,900)
    opt=torch.optim.AdamW([p for p in m.parameters() if p.requires_grad],lr=2e-5,foreach=False)
    def evaluate():
        return dict(poetry=t.evaluate(m,val),general=t.evaluate(m,prior))
    results=[evaluate()]
    print(results)
    best=run/'refined-3'
    for e in range(1,5):
        m.train()
        random.Random(78+e).shuffle(train)
        for i in range(0,len(train),2):
            opt.zero_grad(set_to_none=True)
            for row in train[i:i+2]:
                (t.row_loss(m,row)[0]/2).backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),1,error_if_nonfinite=True)
            opt.step()
        scores=evaluate()
        improve=scores['poetry']<min(r['poetry'] for r in results) and scores['general']<results[0]['general']+.08
        if improve:
            best=run/f'poetry-{e}'
            m.save_pretrained(best)
        results.append(scores)
        report=dict(metrics=results,selected=str(best),deployed=False)
        print(report)
        (poet/'metrics.json').write_text(json.dumps(report,indent=2))
        if not improve:break
    return best
if __name__=='__main__':
    torch.set_num_threads(2)
    path=poet/'metrics.json'
    best=Path(json.loads(path.read_text())['selected']) if path.exists() else train_poetry()
    gc.collect()
    torch.cuda.empty_cache()
    tok,m=load(best,False)
    m.eval()
    studio_eval.messages=poetry_prompt
    for name,brief in cases.items():
        raw=studio_eval.render(tok,m,brief)
        if strict(raw):save(poet,name,raw)
        else:
            (poet/(name+'.raw')).write_text(raw,encoding='utf8')
            print('Rejected',name)

