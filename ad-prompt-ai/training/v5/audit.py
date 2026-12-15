"""Offline validation of the pilot split and next-batch camera references."""
import csv, json, hashlib, re
from pathlib import Path

root=Path(__file__).resolve().parent
data=root/'data'
manifest=json.loads((data/'manifest.json').read_text())
def read(name):
    path=data/(name+'.jsonl')
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==manifest[path.name]['sha256']
    rows=[json.loads(line) for line in raw.decode().splitlines()]
    assert len(rows)==manifest[path.name]['count']
    return rows

subjects={}
report={}
for part in ('train','eval'):
    rows=read(part)
    pairs=read(part+'-pairs')
    subjects[part]=set()
    for pair in pairs:
        req=json.loads(pair['prompt'][-1]['content'])
        subjects[part].add(req['brief'].lower().strip())
        winner,loser=[json.loads(pair[x][0]['content']) for x in ('chosen','rejected')]
        assert len(winner['shots'])==len(loser['shots'])==len(req['beats'])==4
        assert [i for i in range(4) if winner['shots'][i]!=loser['shots'][i]]==[1]
        assert winner['finishing']==loser['finishing']
        bounds=[tuple(map(int,re.findall(r'(\d+)s',beat))) for beat in req['beats']]
        assert bounds[0][0]==0 and bounds[-1][-1]==req['duration']
        assert all(a<b for a,b in bounds)
        assert all(a[1]==b[0] for a,b in zip(bounds,bounds[1:]))
        assert any(row['prompt']==pair['prompt'] and row['completion']==pair['chosen'] for row in rows)
        assert not any(loser['shots'][1] in row['completion'][0]['content'] for row in rows)
    report[part]={'examples':len(rows),'pairs':len(pairs),'distinct_product_briefs':len(subjects[part])}
assert not subjects['train'] & subjects['eval']

with (root/'camera-source.csv').open(encoding='utf-8-sig',newline='') as stream:
    moves=list(csv.DictReader(stream))
assert len({m['id'] for m in moves})==len(moves)
keep={'static-shot','pan-right','pan-left','tilt-up','tilt-down','slow-zoom-in',
      'slow-zoom-out','dolly-in','dolly-out','tracking-shot','side-tracking','low-tracking',
      'truck-left','truck-right','pedestal-up','pedestal-down','arc-left','arc-right',
      'orbit-clockwise','orbit-counterclockwise','push-past','crane-up','crane-down'}
shortlist=[]
for move in moves:
    if move['id'] not in keep:continue
    lo,hi=[int(move['recommended_duration_'+x+'_s']) for x in ('min','max')]
    assert 0<lo<=hi and move['description'] and move['negatives']
    shortlist.append({'id':move['id'],'description':move['description'],'seconds':[lo,hi],
                      'avoid':[x.strip() for x in move['negatives'].split('|')]})
assert len(shortlist)==len(keep)
credit={'author':'FueledByImagination','title':'AI Video Camera Movements',
        'source':(root/'camera-revision.txt').read_text().strip(),
        'license':'https://creativecommons.org/licenses/by/4.0/',
        'changes':'Selected product-friendly moves, removed media links and converted timings and exclusions into lists.'}
(root/'camera-review.json').write_text(json.dumps({'credit':credit,'moves':shortlist},indent=2))
report['reference_only']={'downloaded':len(moves),'shortlisted':len(shortlist)}
(root/'audit.json').write_text(json.dumps(report,indent=2))
print(report)
