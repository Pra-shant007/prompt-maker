from cinema_app import *
from cut import duplicate,save_final
from continuity import normalize,finish
def generate(tok,m,b):
    if not re.search(r'\b(stationary|motionless|no rotation|do not rotate|no spin|fixed position)\b',b,re.I):
        if 'slow rotation' not in b.lower():b=b.rstrip('. ')+'. Slow rotation.'
    elif 'stationary' not in b.lower():b=b.rstrip('. ')+'. Stationary.'
    root=here/'personal'
    h=[]
    for f in sorted(root.glob('*/scene.json'))[-15:]:
        try:h.append(json.loads(f.read_text(encoding='utf8')))
        except (ValueError,OSError):continue
    path=root/time.strftime('%Y%m%d-%H%M%S')
    path.mkdir(exist_ok=True,parents=True)
    (path/'brief.txt').write_text(b,encoding='utf8')
    styles=['architecture','natural rhythm','weather','optical alignment','mechanical rhythm','negative space','reflected color','reverse motion in the opening only']
    random.SystemRandom().shuffle(styles)
    for i in range(4):
        n=secrets.randbelow(2**31)
        style=styles[i]+', use a physical echo of a specific product detail'
        if h:style+='. Avoid '+', '.join(x['location'] for x in h[-3:])
        print('Directing scene',i+1,flush=True)
        raw=scene(tok,m,b,n,style)
        (path/f'{n}.raw').write_text(raw,encoding='utf8')
        try:
            p=normalize(raw,b)
            if duplicate(p,h):raise ValueError('Similar to a recent opening')
            print('Writing six shots...',flush=True)
            outputs=draft(tok,m,b,p,n+1)
            (path/f'{n}-shots.json').write_text(json.dumps(outputs,indent=2),encoding='utf8')
            shots=finish(b,p,outputs)
            print(save_final(path,b,p,shots),'\nSaved to',path/'prompt.txt')
            return
        except ValueError as e:print('Draft rejected:',e)
    print('No draft passed. Check raw outputs in',path)
if __name__=='__main__':
    tok,m=start()
    while True:
        b=input('15s cinematic ad | English product brief, add stationary for no rotation | Enter to exit > ').strip()
        if not b:break
        generate(tok,m,b)

