import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from refine import guided,studio_eval,load,torch,run,cases,save
base=run/'refined-3'
tests={'ring':cases['ring'],'fanlight':'A smoked glass desk clock with brass hour markers and a red second hand. Stationary, running normally.',
       'cufflinks':'Two square silver cufflinks with a diagonal stripe of green malachite. Slow rotation as a pair.',
       'shaker':'A brushed copper cocktail shaker with a stepped cap. Stationary. Keep sealed and dry.'}
def exact(pairs):
    if len(dict(pairs))!=len(pairs):raise ValueError('duplicate')
    return dict(pairs)
def evaluate(path,label):
    folder=here/label
    folder.mkdir(exist_ok=True)
    tok,m=load(path,False)
    m.eval()
    (folder/'cases.json').write_text(json.dumps(tests,indent=2))
    for key,brief in tests.items():
        raw=studio_eval.render(tok,m,brief,224)
        (folder/(key+'.raw')).write_text(raw,encoding='utf8')
        try:
            o=json.loads(raw,object_pairs_hook=exact)
            assert set(o)=={'direction','shots','finishing'} and isinstance(o['shots'],list) and len(o['shots'])==4
            assert all(isinstance(s,str) and s.strip() for s in [o['direction'],*o['shots'],o['finishing']])
        except (AssertionError,TypeError,ValueError):
            print('invalid',key)
            continue
        save(folder,key,raw)
if __name__=='__main__':
    torch.set_num_threads(2)
    evaluate(Path(sys.argv[1]) if len(sys.argv)>1 else base,'candidate' if len(sys.argv)>1 else 'baseline')
