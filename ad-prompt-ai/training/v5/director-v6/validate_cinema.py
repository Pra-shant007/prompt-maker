from continuity import *
from cut import save_final,duplicate
root=Path(__file__).resolve().parent/'cinema'
ring='Rose gold ring with a round center diamond, six prongs, small diamonds on both shoulders and geometric cutouts inside the band. Slow rotation.'
history=[]
for seed in ['712','816','503']:
    path=root/seed
    if seed=='503':
        data=json.loads(path.with_suffix('.json').read_text())
        b,outputs=data['brief'],data['shots']
        raw=path.with_suffix('.raw').read_text()
    else:
        raw=next(path.glob('*.raw')).read_text()
        outputs=json.loads((path/'shots.json').read_text())
        b=ring
    p=normalize(raw,b)
    assert not duplicate(p,history)
    assert duplicate(p,[p])
    history.append(p)
    shots=finish(b,p,outputs)
    text=save_final(path,b,p,shots)
    assert len(shots)==6 and '13s' in shots[-1] and 'two seconds' in shots[-1]
    assert not re.search(r'\b(rings?|diamonds?|perfume|bottles?|prongs?)\b',' '.join(shots[:2]),re.I)
    assert ('clockwise' in text)==(b==ring)
    assert not any(s in text for s in ['turning dial','beneath the pool','45-degree arc','two diamonds'])
    print(seed,len(text.split()),text.splitlines()[0])
try:normalize((root/'501.raw').read_text(),ring)
except ValueError:print('early reveal rejected')
else:raise AssertionError()
