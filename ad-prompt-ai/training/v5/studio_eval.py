from studio import *
ring=json.loads((here.parents[1]/'DABF08942-15s-v1.json').read_text(encoding='utf-8-sig'))['data']['brief']
cases={'ring':ring,'comb':'A honey amber hair comb with a scalloped spine and long translucent teeth. Slow rotation.',
       'teapot':'A matte white ceramic teapot with a bamboo arch handle and cobalt spout. Stationary, closed lid. No steam.',
       'opera':'Brass opera glasses with two mother-of-pearl barrels and a central focus wheel. Slow rotation.'}
def render(tok,m,brief,seed=224):
    prefix=tok.apply_chat_template(messages(brief),tokenize=False,add_generation_prompt=True,enable_thinking=False)
    lead='{"direction":"'
    x=tok(prefix+lead,return_tensors='pt',add_special_tokens=False).to('cuda')
    torch.manual_seed(seed)
    with torch.inference_mode():
        ids=m.generate(**x,max_new_tokens=480,do_sample=True,temperature=.46,top_p=.9,top_k=20,repetition_penalty=1.06,pad_token_id=tok.eos_token_id,use_cache=True)
    return lead+tok.decode(ids[0,x.input_ids.shape[-1]:],skip_special_tokens=True)
def save(folder,name,raw):
    (folder/(name+'.raw')).write_text(raw,encoding='utf8')
    try:
        obj=json.loads(raw)
        assert len(obj['shots'])==4
        parts=[obj['direction']]+[t+'  '+s for t,s in zip(['0-4s','4-8s','8-12s','12-15s'],obj['shots'])]+[obj['finishing']]
        (folder/(name+'.txt')).write_text('\n\n'.join(parts),encoding='utf8')
        print('OK',name,len(raw))
    except (ValueError,KeyError,TypeError,AssertionError):
        print('Invalid',name,len(raw))
if __name__=='__main__':
    loc=Path(sys.argv[1]) if len(sys.argv)>1 else Path(json.loads((out/'metrics.json').read_text())['best'])
    folder=out/loc.name
    folder.mkdir(exist_ok=True)
    (folder/'briefs.json').write_text(json.dumps(cases,indent=2))
    tok,m=load(loc,False)
    m.eval()
    for name,b in cases.items():
        save(folder,name,render(tok,m,b))

