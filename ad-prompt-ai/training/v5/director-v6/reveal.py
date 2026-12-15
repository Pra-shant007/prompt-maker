from review import *
import train as t
import random,gc
work=here/'story-first'
work.mkdir(exist_ok=True)
origin=Path(json.loads((here/'candidate/evaluation.json').read_text())['model'])
dest=origin.parent/'story-first'
fields='title location opening change match reveal surface light palette sound'.split()
def prompt(brief):
    return [dict(role='system',content='Plan an original vertical luxury product film. JSON with string fields '+', '.join(fields)+'. Opening and change are a miniature story showing only a real environment before the product appears. One natural cause. Match an environmental shape to one exact product detail at reveal. Keep them physically separate. Give a dry practical surface, light, palette and synchronized sound. No people, copy or extra props.'),dict(role='user',content=brief)]
def fit():
    lines=(here/'reveal-data.txt').read_text(encoding='utf8').splitlines()
    rows=[]
    for line in lines:
        b,*v=line.split('|')
        assert len(v)==len(fields)
        rows.append(json.dumps(dict(prompt=prompt(b),completion=[dict(role='assistant',content=json.dumps(dict(zip(fields,v)),separators=(',',':')))])))
    assert len(set(rows))==20
    tok,m=load(origin,True)
    def dataset(name,part):
        file=work/(name+'.jsonl')
        file.write_text('\n'.join(part),encoding='utf8')
        data=t.dataset(file,tok,800)
        assert len(data)==len(part)
        return data
    tr=dataset('train',rows[:16])
    val=dataset('validation',rows[16:18])
    test=dataset('test',rows[18:])
    params=[p for p in m.parameters() if p.requires_grad]
    opt=torch.optim.AdamW(params,lr=4e-5,foreach=False)
    report=dict(trainable=sum(p.numel() for p in params),validation=[t.evaluate(m,val)],initial_test=t.evaluate(m,test))
    print(report)
    for e in range(1,6):
        random.Random(124+e).shuffle(tr)
        m.train()
        opt.param_groups[0]['lr']=[4e-5,4e-5,3e-5,2e-5,1e-5][e-1]
        for i in range(0,len(tr),2):
            opt.zero_grad(set_to_none=True)
            for r in tr[i:i+2]:
                (t.row_loss(m,r)[0]/2).backward()
            torch.nn.utils.clip_grad_norm_(params,1,error_if_nonfinite=True)
            opt.step()
        loss=t.evaluate(m,val)
        if loss<min(report['validation']):
            path=dest/str(e)
            m.save_pretrained(path)
            report.update(selected=str(path),epoch=e)
        report['validation'].append(loss)
        print(report)
        (work/'metrics.json').write_text(json.dumps(report,indent=2))
        if e-report.get('epoch',0)>=2:break
    from safetensors.torch import load_file
    from peft import set_peft_model_state_dict
    set_peft_model_state_dict(m,load_file(str(Path(report['selected'])/'adapter_model.safetensors')))
    report['final_test']=t.evaluate(m,test)
    (work/'metrics.json').write_text(json.dumps(report,indent=2))
    print(report)
def open_model():
    tok,m=load(Path(json.loads((work/'metrics.json').read_text())['selected']),False)
    m.eval()
    return tok,m
def plan(tok,m,brief,seed,folder):
    prefix=tok.apply_chat_template(prompt(brief),tokenize=False,add_generation_prompt=True,enable_thinking=False)
    lead='{"title":"'
    x=tok(prefix+lead,return_tensors='pt',add_special_tokens=False).to('cuda')
    torch.manual_seed(seed)
    with torch.inference_mode():
        ids=m.generate(**x,max_new_tokens=360,do_sample=True,temperature=.55,top_p=.9,top_k=20,repetition_penalty=1.05,pad_token_id=tok.eos_token_id,use_cache=True)
    raw=lead+tok.decode(ids[0,x.input_ids.shape[-1]:],skip_special_tokens=True)
    (folder/f'{seed}.raw').write_text(raw,encoding='utf8')
    print(raw)
    return raw
if __name__=='__main__':
    torch.set_num_threads(2)
    if not (work/'metrics.json').exists():fit()
    gc.collect()
    torch.cuda.empty_cache()
    tok,m=open_model()
    for seed,b in [(382,'Rose gold ring with round center diamond, six prongs, small diamonds on both shoulders and geometric cutouts inside the band'),(383,'Silver ring with an oval emerald and two split shoulders'),(384,'Rose gold diamond ring')]:
        (work/f'{seed}.brief').write_text(b,encoding='utf8')
        plan(tok,m,b,seed,work)
