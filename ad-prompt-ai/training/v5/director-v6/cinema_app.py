from cinema_fit import *
from reveal import prompt
from production import compose
import re,time,secrets
def start():
    torch.set_num_threads(2)
    tok,m=load(base,False)
    tok.padding_side='left'
    path=json.loads((folder/'metrics.json').read_text())['selected']
    m.load_adapter(path,adapter_name='writer')
    return tok,m
def sample(tok,m,inputs,prefixes,seed,adapter,limit,temp):
    m.set_adapter(adapter)
    m.eval()
    texts=[tok.apply_chat_template(msg,tokenize=False,add_generation_prompt=True,enable_thinking=False)+lead for msg,lead in zip(inputs,prefixes)]
    batch=tok(texts,padding=True,return_tensors='pt',add_special_tokens=False).to('cuda')
    torch.manual_seed(seed)
    with torch.inference_mode():
        ids=m.generate(**batch,max_new_tokens=limit,temperature=temp,top_p=.92,top_k=28,repetition_penalty=1.06,do_sample=True,pad_token_id=tok.pad_token_id,use_cache=True)
    return [lead+tok.decode(seq[batch.input_ids.shape[1]:],skip_special_tokens=True).strip() for lead,seq in zip(prefixes,ids)]
def draft(tok,m,b,p,seed):
    idea=f"{p['location']}. {p['opening']} {p['change']} Cut from {p['match']} to {p['reveal']} on {p['surface']}. Echo the first image at the end."
    msgs=[messages(b,idea,p['palette'],i) for i in range(3)]
    return sample(tok,m,msgs,[x+'|' for x in times[::2]],seed,'writer',200,.52)
def scene(tok,m,b,seed,style):
    msg=prompt(b+' Creative direction: '+style+'.')
    return sample(tok,m,[msg],['{"title":"'],seed,'default',330,.68)[0]
def verify(raw,b):
    compose(raw,b)
    return json.loads(raw)
def blocks(outputs):
    shots=[]
    for i,out in enumerate(outputs):
        parts=re.split(r'\s*'+re.escape(times[2*i+1])+r'\s*\|\s*',out,maxsplit=1)
        if len(parts)!=2:raise ValueError('Bad timing')
        shots.extend([parts[0].split('|',1)[1].strip(),parts[1].strip()])
    if any(len(s.split())<14 or '|' in s for s in shots):raise ValueError('Incomplete draft')
    if re.search(r'\b(ring|diamond|prongs?|jewell?ery|product|bottle|perfume|watch|shoe|pendant|necklace|bracelet|earrings?)\b',' '.join(shots[:2]),re.I):raise ValueError('Early reveal')
    return shots
if __name__=='__main__':
    tok,m=start()
    for seed,b,style in [(501,'Rose gold ring with a round center diamond, six prongs, shoulder stones and geometric cutouts. Slow rotation.','monumental architecture, a circle of light'),(502,'Rose gold ring with a round center diamond, six prongs, shoulder stones and geometric cutouts. Slow rotation.','wind moving through a landscape at dawn'),(503,'Green perfume bottle with a ribbed cap. Stationary.','rhythm of shadows in an empty theater')]:
        print('start',seed)
        raw=scene(tok,m,b,seed,style)
        path=folder/str(seed)
        path.with_suffix('.raw').write_text(raw,encoding='utf8')
        print(raw)
        try:
            p=verify(raw,b)
            outputs=draft(tok,m,b,p,seed+50)
            print(outputs)
            path.with_suffix('.json').write_text(json.dumps(dict(brief=b,shots=outputs),indent=2))
            print(len(blocks(outputs)))
        except ValueError as err:print(err)
