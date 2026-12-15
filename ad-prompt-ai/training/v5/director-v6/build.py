from review import *
import zipfile,hashlib
source=here.parents[3]/'director_65_mindset_synthetic_factory-v3.zip'
with zipfile.ZipFile(source) as z:
    profiles={p['id']:p for p in json.loads(z.read('director_65_dna_mindsets-v3.json'))}
    seeds=[json.loads(x)['messages'] for x in z.read('director_65_mindset_seed_sft-v3.jsonl').splitlines()]
assert len(profiles)==65 and len(seeds)==475
def emit(name,records):
    (here/(name+'.jsonl')).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in records),encoding='utf8')
def pack(msg,obj):
    return dict(prompt=msg,completion=[dict(role='assistant',content=json.dumps(obj,separators=(',',':')))])
used=set()
index=[]
data={'films':[],'camera':[],'validation':[],'test':[],'camera_val':[]}
for file in ['films','shots']:
    for line in (here/(file+'.txt')).read_text(encoding='utf8').splitlines():
        n,b,*rest=line.split('|')
        i=int(n)
        assert i not in used
        used.add(i)
        p=profiles[i]
        cue=p['movement']
        if file=='films':
            title,setting,*shots,finish=rest
            assert len(shots)==4 and len(set(shots))==4
            split={28:'validation',40:'validation',55:'test'}.get(i,'films')
            row=pack(guided(b),dict(direction=title+' | '+setting,shots=shots,finishing=finish))
        else:
            split='camera_val' if i in (36,47,54,64) else 'camera'
            row=pack([dict(role='system',content='Adapt the supplied movement reference to one practical product-only shot. Preserve physical continuity. Return JSON with one shot field.'),dict(role='user',content=b+'\nMovement reference: '+cue)],dict(shot=rest[0]))
        index.append(dict(id=i,source=p['name'],technique=cue,brief=b,split=split,row=len(data[split])))
        data[split].append(row)
assert used==set(range(1,66))
allrows=sum(data.values(),[])
assert len(set(r['completion'][0]['content'] for r in allrows))==65
assert not set(tests.values()).intersection(r['brief'] for r in index)
for k,v in data.items():emit(k,v)
emit('source_map',index)
emit('train',data['films']+data['camera'])
print({k:len(v) for k,v in data.items()})
(here/'manifest.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),counts={k:len(v) for k,v in data.items()},seed_rows_inspected=len(seeds),seed_rows_copied=0,files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in here.glob('*.jsonl')}),indent=2))

