from media import *
import re,math
def sample(p,store):
 stat=p.stat()
 with p.open('rb') as stream:key=hashlib.file_digest(stream,'sha256').hexdigest()
 folder=store/key
 meta=folder/'index.json'
 if meta.exists() and (folder/'sheet.jpg').exists():return meta
 cap=cv.VideoCapture(str(p))
 try:
  fps=cap.get(cv.CAP_PROP_FPS)
  if not cap.isOpened() or not 0<fps<500:raise ValueError('Unreadable video or invalid frame rate')
  n=0; prior=None; cuts=[]; frames=[]; scores=[]
  stride=max(1,round(fps/6),int(cap.get(cv.CAP_PROP_FRAME_COUNT)/900))
  while cap.grab():
   n+=1
   if (n-1)%stride:continue
   ok,img=cap.retrieve()
   if not ok:continue
   h,w=img.shape[:2]
   thumb=cv.resize(img,(96,96),interpolation=cv.INTER_AREA)
   if prior is not None:
    diff=float(cv.absdiff(thumb,prior).mean())
    if diff>36 and (not cuts or (n-1)/fps-cuts[-1]>.45):cuts.append(round((n-1)/fps,2))
    scores.append(round(diff,2))
   prior=thumb
   ratio=min(240/w,300/h)
   im=cv.resize(img,None,fx=ratio,fy=ratio,interpolation=cv.INTER_AREA)
   frames.append((round((n-1)/fps,3),im))
  if not frames:raise ValueError('No decodable frames')
 finally:cap.release()
 if stat.st_size!=p.stat().st_size or stat.st_mtime_ns!=p.stat().st_mtime_ns:raise ValueError('File changed during scan')
 sheet=np.zeros((900,960,3),np.uint8)
 moments=[]
 for k,index in enumerate(np.linspace(0,len(frames)-1,12).round().astype(int)):
  ts,frame=frames[index];moments.append(ts)
  fh,fw=frame.shape[:2]
  x=(k%4)*240+(240-fw)//2;y=(k//4)*300+(300-fh)//2
  sheet[y:y+fh,x:x+fw]=frame
 folder.mkdir(parents=True,exist_ok=True)
 cv.imencode('.jpg',sheet)[1].tofile(folder/'sheet.jpg')
 save(meta,dict(source=str(p),sha=key,width=w,height=h,fps=round(fps,3),seconds=round(n/fps,2),samples=len(frames),timestamps=moments,candidate_cuts=cuts,mean_change=round(float(np.mean(scores)),2) if scores else 0))
 return meta
def analyze(gen,meta):
 return vision_call(gen,meta.parent/'sheet.jpg','Twelve video stills, in chronological order across each row. Identify only visual evidence. Describe the opening, sustained product reveal, final composition, emotional idea, and a transferable filmmaking principle without reproducing a scene. Do not infer audio, exact camera travel or timing. State limitations.', ['opening','reveal','ending','emotion','technique','limitations'])
def scan():
 inbox=here/'References'
 inbox.mkdir(exist_ok=True)
 files=[p for p in [*root.iterdir(),*inbox.rglob('*')] if p.is_file() and p.suffix.lower() in ('.mp4','.mov','.webm','.avi','.mkv','.m4v') and not p.is_symlink()]
 unique={};errors=[]
 for p in sorted(files):
  try:
   m=sample(p,here/'library')
   unique.setdefault(m,[]).append(str(p))
  except Exception as ex:errors.append([p.name,str(ex)])
 save(here/'catalog.json',dict(items=[dict(id=m.parent.name,files=paths) for m,paths in unique.items()],errors=errors))
 if any(not (m.parent/'analysis.json').exists() for m in unique):
  with reviewer(True,True) as gen:
   for m in unique:
    target=m.parent/'analysis.json'
    if not target.exists():
     try:save(target,analyze(gen,m))
     except Exception as ex:errors.append([str(m),str(ex)])
 report=['<!doctype html><meta charset=utf-8><title>Nightfall 2.0</title><style>body{max-width:960px;margin:48px auto;background:#111b20;color:#eff5ed;font:17px/1.55 system-ui}img{width:52%;float:left;margin:0 30px 20px 0}article{display:flow-root;border-top:1px solid #789;padding:25px 0}b{color:#edc595}</style><h1>Nightfall 2.0 / Reference library</h1>',f'<p>{len(files)} files · {len(unique)} unique videos. Cut times are estimates. Visual notes use 12 samples per video. No audio analysis.</p>']
 for m,paths in unique.items():
  d=read(m);key=m.parent.name;notes=m.parent/'analysis.json'
  report.append(f'<article><h2>{html.escape(Path(paths[0]).name)}</h2><img src="library/{key}/sheet.jpg"><b>{d["seconds"]} s · {d["width"]} × {d["height"]} · {d["fps"]} fps</b><p>Possible cuts in seconds: {d["candidate_cuts"][:25]}</p>')
  if notes.exists():
   for k,v in read(notes).items():report.append(f'<p><b>{html.escape(k.title())}</b> {html.escape(v)}</p>')
  report.append('</article>')
 for err in errors:report.append('<p>'+html.escape(str(err))+'</p>')
 (here/'Library.html').write_text(''.join(report),encoding='utf8')
 print(len(unique),'unique clips',len(errors),'errors')
 if errors:print(errors)
def retrieve(brief):
 if not (here/'catalog.json').exists():return []
 def terms(t):return set(re.findall(r'[a-z]{4,}',t.lower()))-{'with','from','this','that','into','ring','product'}
 ranked=[]
 for item in read(here/'catalog.json')['items']:
  f=here/'library'/item['id']/'analysis.json'
  if not f.exists():continue
  a=read(f); words=terms(' '.join(a.values()))
  overlap=terms(brief)&words
  if overlap:ranked.append(dict(id=item['id'],score=len(overlap)/math.sqrt(len(words)),technique=a['technique'],emotion=a['emotion']))
 return sorted(ranked,key=lambda x:-x['score'])[:3]
if __name__=='__main__':scan()
