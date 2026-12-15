from refine import *
folder=out/'contrast'
folder.mkdir(exist_ok=True)
def pairs(tok):
    items=[]
    bad=(here/'negative.txt').read_text(encoding='utf8').splitlines()
    rows=[json.loads(line) for split in ['train','validation'] for line in (dest/(split+'.jsonl')).read_text().splitlines()]
    assert len(rows)==len(bad)==24
    for r,neg in zip(rows,bad[:20]+bad[22:]+bad[20:22]):
        shot,wrong=neg.split('|')
        chat=tok.apply_chat_template(r['prompt'],tokenize=False,add_generation_prompt=True,enable_thinking=False)
        answer=r['completion'][0]['content']
        yes=json.loads(answer)['shots'][int(shot)-1]
        context=tok.encode(chat+answer[:answer.index(yes)],add_special_tokens=False)
        items.append([(context+tok.encode(x,add_special_tokens=False),len(context)) for x in [yes,wrong]])
    return items
def train_pairs():
    tok,m=load(run/'refined-3',True)
    items=pairs(tok)
    opt=torch.optim.AdamW([p for p in m.parameters() if p.requires_grad],lr=1.1e-5,foreach=False)
    m.eval()
    @torch.no_grad()
    def gap(pair):
        a,b=pair
        return (t.row_loss(m,b)[0]-t.row_loss(m,a)[0]).item()
    val=t.dataset(dest/'validation.jsonl',tok,900)
    scores=[gap(p) for p in items]
    report=dict(before=scores[20:],loss_before=t.evaluate(m,val))
    print(report)
    order=list(range(20))
    random.Random(323).shuffle(order)
    for pos in range(0,20,2):
        opt.zero_grad(set_to_none=True)
        for idx in order[pos:pos+2]:
            pair=items[idx]
            weight=2/(1+__import__('math').exp(2*(gap(pair)-scores[idx])))
            for row,coef in zip(pair,[weight+.35,-weight]):
                loss,_=t.row_loss(m,row)
                (loss*coef/2).backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1,error_if_nonfinite=True)
        opt.step()
        print('pairs',pos+2)
    report.update(after=[gap(p) for p in items[20:]],loss_after=t.evaluate(m,val),deployed=False)
    m.save_pretrained(run/'contrast')
    print(report)
    (folder/'metrics.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    if not (folder/'metrics.json').exists():train_pairs()
    import gc
    gc.collect()
    torch.cuda.empty_cache()
    tok,m=load(run/'contrast',False)
    m.eval()
    for name,b in cases.items():
        save(folder,name,studio_eval.render(tok,m,b))

