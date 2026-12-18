"""Run once after training. Keep raw failures visible for review."""
from pathlib import Path
import json,sys,time,subprocess,os
here=Path(__file__).resolve().parent
out=Path('D:/Ad-Prompt-Studio-V7')/sys.argv[1]
metrics=out/'metrics.json'
deadline=time.monotonic()+24*3600
while time.monotonic()<deadline:
    if metrics.exists():
        m=json.loads(metrics.read_text('utf8'))
        if m['status']=='trained':break
        if m['status']=='no improvement':sys.exit('No improved checkpoint')
    err=here/(out.name+'.err')
    if err.exists() and 'Traceback (most recent call last)' in err.read_text('utf8',errors='replace'):
        sys.exit('Check training error log')
    time.sleep(20)
else: sys.exit('Training not finished within 24 hours')
time.sleep(8)
os.environ['HF_HUB_OFFLINE']='1'
folder=out/'review'
folder.mkdir(exist_ok=True)
ring='Rose gold ring, round diamond, six prongs, pavé shoulders and pierced inner band'
tests=[ring,'White ceramic band with platinum diagonal seam.','Brushed palladium ring with an off-centre hexagonal amber cabochon and two tiny circular cutouts.']
results=[]
for i,brief in enumerate(tests,1):
    cmd=[sys.executable,'-B','-u','-X','utf8',str(here/'generate_v7.py'),brief,'--run',str(out),'--seed',str(706+i)]
    print('Generating',brief,flush=True)
    run=subprocess.run(cmd,capture_output=True,encoding='utf8',timeout=2400)
    raw=run.stdout.strip()
    (folder/f'{i}-raw.txt').write_text(raw,encoding='utf8')
    (folder/f'{i}-log.txt').write_text(run.stderr,encoding='utf8')
    result=dict(brief=brief,exit=run.returncode)
    try:
        f=json.loads(raw)
        shots=f['shots']
        words=len(' '.join([f['direction'],*[s['action'] for s in shots],f['production'],f['grade'],f['sound']]).split())
        timing=shots[0]['start']==0 and shots[-1]['end']==15 and all(b['start']==a['end'] for a,b in zip(shots,shots[1:])) and all(0<=s['start']<s['end']<=15 for s in shots)
        result.update(words=words,shots=len(shots),continuous_15s=timing,at_least_600_words=words>=600)
        text='\n\n'.join([f['title'],brief,f['direction'],*[f"{s['start']}–{s['end']}s | {s['camera']}\n{s['action']}" for s in shots],f['production'],f['grade'],f['sound']])
        (folder/f'{i}-prompt.txt').write_text(text,encoding='utf8')
    except Exception as e:result['error']=str(e)
    results.append(result)
    print(result,flush=True)
    (folder/'results.json').write_text(json.dumps(results,indent=2),encoding='utf8')
