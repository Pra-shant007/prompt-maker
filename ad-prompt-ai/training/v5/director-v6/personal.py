import json,sys,time,secrets
from pathlib import Path
here=Path(__file__).resolve().parent
state=json.loads((here/'status.json').read_text())
print('Selected model',state['selected'])
print('Training',state['phase'],'| Last update',state['updated'],'| Target',state['deadline'])
if state['phase'] not in ['complete','failed','stopped']:
    raise SystemExit('GPU reserved for training. Open this launcher after completion.')
from review import load,studio_eval,torch,save,exact
torch.set_num_threads(2)
tok,m=load(Path(state['selected']),False)
m.eval()
while True:
    brief=input('15-second vertical product ad. Describe product and details (Enter to exit) > ').strip()
    if not brief:break
    rotate=input('Slow rotation? [y/N] > ').strip().lower()=='y'
    brief+= ' Slow rotation.' if rotate else ' Stationary.'
    folder=here/'personal'/time.strftime('%Y%m%d-%H%M%S')
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'brief.txt').write_text(brief,encoding='utf8')
    for attempt in range(3):
        seed=secrets.randbelow(2**31)
        raw=studio_eval.render(tok,m,brief,seed)
        (folder/f'{seed}.raw').write_text(raw,encoding='utf8')
        try:
            d=json.loads(raw,object_pairs_hook=exact)
            assert set(d)=={'direction','shots','finishing'} and isinstance(d['shots'],list) and len(d['shots'])==4
            assert all(isinstance(s,str) and s.strip() for s in [d['direction'],*d['shots'],d['finishing']])
        except (TypeError,ValueError,AssertionError):continue
        save(folder,'prompt',raw)
        print((folder/'prompt.txt').read_text(encoding='utf8'))
        break
    else:print('No valid four-shot prompt. Raw drafts saved for review.')
    print(folder)
