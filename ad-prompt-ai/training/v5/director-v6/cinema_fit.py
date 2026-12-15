from reveal import here,torch,load,t,json,Path,random
folder=here/'cinema'
folder.mkdir(exist_ok=True)
base=Path(json.loads((here/'story-first/metrics.json').read_text())['selected'])
dest=base.parents[1]/'cinema-01'
times=['0-3','3-5','5-8','8-10','10-12.5','12.5-15']
instructions=['Environment only. Show a cause, then its visible consequence. Do not show or mention the product, jewelry, mount or its reflection before the cut.','Match cut to a real product feature. Reveal the complete product on dry support by 7.5s. Then track low along a second detail.','Elevated macro orbit to a third detail. Resolve the opening motif in the background. Stop by 13s. Hold a complete three-quarter portrait for two seconds.']
def messages(b,idea,palette,j):
    return [dict(role='system',content='Write exactly two consecutive timed paragraphs of a 15s vertical luxury film. Use 35-50 words each. Start each with its time range and |. Precise lens, path, focus, lighting, physical change and synchronized sound. No humans or copy. '+instructions[j]),dict(role='user',content='Product: '+b+'\nStory: '+idea+'\nGrade: '+palette+'\nShots: '+', '.join(times[2*j:2*j+2]))]
def build():
    films=[]
    for block in (here/'cinema.txt').read_text(encoding='utf8').strip().split('\n\n'):
        head,*shots=block.splitlines()
        b,title,idea,palette=head.split('|')
        assert [s.split('|')[0] for s in shots]==times
        if 'stationary' not in b.lower():b+=' Slow rotation.'
        films.append([dict(prompt=messages(b,idea,palette,j),target='\n'.join(shots[2*j:2*j+2]),film=title) for j in range(3)])
    assert len(films)==12
    for key,group in [('train',films[:10]),('validation',films[10:11]),('test',films[11:])]:
        (folder/(key+'.jsonl')).write_text(''.join(json.dumps(x)+'\n' for film in group for x in film))
def fit():
    build()
    tok,m=load(base,True)
    def data(split):
        rows=[]
        for line in (folder/(split+'.jsonl')).read_text().splitlines():
            d=json.loads(line)
            h=tok.apply_chat_template(d['prompt'],tokenize=True,add_generation_prompt=True,enable_thinking=False)
            ids=h+tok.encode(d['target'],add_special_tokens=False)+[tok.eos_token_id]
            assert len(ids)<700
            rows.append((ids,len(h)))
        return rows
    tr,val,test=map(data,['train','validation','test'])
    params=[p for p in m.parameters() if p.requires_grad]
    opt=torch.optim.AdamW(params,lr=3e-5,foreach=False)
    report=dict(trainable=sum(p.numel() for p in params),validation=[t.evaluate(m,val)],initial_test=t.evaluate(m,test),selected=str(base),epoch=0)
    print(report)
    for e in range(1,5):
        random.Random(501+e).shuffle(tr)
        opt.param_groups[0]['lr']=[3e-5,2e-5,1.4e-5,7e-6][e-1]
        m.train()
        for i in range(0,len(tr),3):
            opt.zero_grad(set_to_none=True)
            for row in tr[i:i+3]:
                (t.row_loss(m,row)[0]/3).backward()
            torch.nn.utils.clip_grad_norm_(params,1,error_if_nonfinite=True)
            opt.step()
            if (i+3)%15==0:print(e,i+3,flush=True)
        loss=t.evaluate(m,val)
        if loss<min(report['validation']):
            path=dest/str(e)
            m.save_pretrained(path)
            report.update(epoch=e,selected=str(path))
        report['validation'].append(loss)
        print(report)
        (folder/'metrics.json').write_text(json.dumps(report,indent=2))
        if e-report['epoch']>=1:break
    from safetensors.torch import load_file
    from peft import set_peft_model_state_dict
    set_peft_model_state_dict(m,load_file(str(Path(report['selected'])/'adapter_model.safetensors')))
    report['final_test']=t.evaluate(m,test)
    (folder/'metrics.json').write_text(json.dumps(report,indent=2))
    print(report)
if __name__=='__main__':
    torch.set_num_threads(2)
    fit()
