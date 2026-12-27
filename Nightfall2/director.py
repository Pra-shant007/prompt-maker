from library import *
import ctypes,random,sys
from datetime import datetime
def filming_only(text):
 if re.search(r'weld|reinforc|drill|redesign|lattice|structural|solder|adhesive|tensile|modify the|replac(e|ing) the (?:band|stone|gem)|bend the|glue',text,re.I):
  return 'Leave every part untouched. Use external light and a supported camera to show the exact design.'
 return text
def validate(a,brief):
 flags=[]; shots=a['shots']
 if not 3<=len(shots)<=7:flags.append('shot count')
 if not any(5<=s['start']<=7 and brief in s['action'] for s in shots):flags.append('missing reveal')
 if shots[-1]['end']!=15 or shots[0]['start']!=0 or shots[-1]['start']>13.5:flags.append('duration or hold')
 if any(s['start']>=s['end'] or not s['action'].strip() or (not s['camera'].strip() and not re.search(r'camera|lens|pan |track|macro|portrait|dolly|tilt|push|focus|close.up|wide|static|crane|angle|slider|mm',s['action'],re.I)) for s in shots):flags.append('bad shot')
 if any(s['end']!=t['start'] for s,t in zip(shots,shots[1:])):flags.append('continuity')
 opening=' '.join(s['action'] for s in shots if s['start']<5)
 if re.search(r'\b(ring|diamond|prongs?|jewellery|gemstone)\b',opening,re.I):flags.append('possible early product')
 raw=json.dumps(a,ensure_ascii=False)
 if filming_only(raw)!=raw:flags.append('possible design alteration')
 if re.search('glow ignites|emits its own|levitat|defies gravity|stops dead|instantaneously|invisible force|melts into|carves a perfect|shatter|self-luminous',raw,re.I):flags.append('physical risk')
 if re.search(r'\b(dancers?|woman|man|hands?|fingers?|jeweller)\b',raw,re.I):flags.append('possible person')
 if re.search(r'\b(kanji|letters|billboard|signage|text overlay|logo|subtitle|inscription|caption|signs)\b',raw,re.I):flags.append('check lettering')
 for n in re.findall(r'(\d+) frames',raw):
  if int(n)>360:flags.append('impossible frame count')
 return flags
def assemble(fields,brief,n,cut):
 shots=[]
 for i in range(n):
  text=fields['shot'+str(i+1)]
  parts=text.split('|',1)
  camera,action=parts if len(parts)==2 else ('',text)
  shots.append(dict(camera=camera.strip(),action=action.strip()))
 # Convert proposed relative shot weights into a frame-exact editorial clock.
 for group,start,end in [(shots[:cut],0,144),(shots[cut:-1],144,288),(shots[-1:],288,360)]:
  weights=[max(2,min(8,len(s['action'].split())//6)) for s in group]
  prev=start
  for i,s in enumerate(group):
   stop=start+12*round((end-start)*sum(weights[:i+1])/(12*sum(weights)))
   s.update(start=round(prev/24,4),end=round(stop/24,4))
   prev=stop
 shots[cut]['action']=brief+'. '+shots[cut]['action']
 shots[-1]['action']+=' Keep the entire product clearly lit and motionless for the last 36 frames.'
 return dict(title=fields['title'],direction='15s vertical 9:16, 24 fps. No people or lettering. Reveal at 6s.',shots=shots,production=fields['rig'],grade=fields['grade'],sound=fields['sound'])
def show(a):
 return '\n\n'.join([a['title'],a['direction']]+[f"{s['start']:g}–{s['end']:g}s{('   /   '+s['camera']) if s['camera'] and s['camera']!='Check camera' else ''}\n{s['action']}" for s in a['shots']]+[k.upper()+'\n'+a[k] for k in ['production','grade','sound']])
def make(brief,photo=None,folder=None,seed=None):
 ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
 seed=seed or int(time.time())
 folder=folder or here/'runs'/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
 def stage(name,op):
  path=folder/(name+'.json')
  if not path.exists():save(path,op())
  return read(path)
 print('1. Product and reference lookup',flush=True)
 def look():
  if not photo:return {}
  with reviewer(True,True) as gen:return product(gen,photo)
 vision=stage('vision',look)
 refs=stage('references',lambda:retrieve(brief+' '+str(vision)))
 info=dict(brief=brief,observations=vision,inspiration=refs)
 save(folder/'input.json',dict(info,seed=seed))
 print('2. Eight story concepts',flush=True)
 def pitch():
  out=[]
  with reviewer() as gen:
   for i,focus in enumerate(['joy, mutual commitment, trust and celebration expressed without human figures','physical properties, craftsmanship, light and negative space']):
    k=['idea1','idea2','idea3','idea4']
    v=gen('Pitch four genuinely different 30-word visual stories for a premium product-only ring ad. Every option must name a distinct real place, physical cause, consequence and visual match to a specific product feature. Start away from the ring. Focus on '+focus+'. Avoid generic spheres, splashes, gears, studio plinths, falling objects, magic, people and text. Written brief overrides uncertain visual observations. Draw principles only from references. English strings.',json.dumps(info),k,seed+i,.85)
    out.extend(v[j] for j in k)
  return out
 concepts=stage('ideas',pitch)
 print('3. Separate 4B concept review',flush=True)
 def rank():
  with reviewer(True) as gen:
   return gen('Choose three different shootable stories. Reject impossible physics and altered product. Return three distinct numeric IDs from 1 to 8 in priority order as strings and explain why the best connects an emotion to an exact design feature. Identify a filming risk and a camera or light adjustment only. Never advise on jewellery engineering, modification or repairs. Do not infer bereavement. Max 30 words per explanation.',json.dumps([brief,dict(enumerate(concepts,1))]),['first','second','third','reason','fix'],seed,.1)
 choice=stage('ranking',rank)
 ids=[]
 for k in ['first','second','third']:
  m=re.search('[1-8]',choice[k])
  if m and int(m[0]) not in ids:ids.append(int(m[0]))
 ids=(ids+[j for j in range(1,9) if j not in ids])[:3]
 print('4. Three storyboard outlines and detailed cut',flush=True)
 def write(gen,feedback=''):
  def boards():
   out={}
   for j,name in enumerate(['first','second','third']):
    parts=['environment','consequence','match','angle','payoff']
    for retry in range(3):
     v=gen('Create one coherent storyboard. Output five English strings of 10 to 20 words each. Environment establishes the location without product. Consequence gives a physically caused change in that place. Match cuts to the existing product. Angle describes a new view of a specific detail. Payoff resolves the initial event. No people or lettering. Never modify the design.',json.dumps([brief,concepts[ids[j]-1]]),parts,seed+j+retry*10,.38)
     if all(len(v[k].split())>=4 and v[k]==filming_only(v[k]) for k in parts):break
    else:raise ValueError('Incomplete storyboard, please retry')
    out[name]=v
    if j==0:
     wordcount=sum(len(v[k].split()) for k in parts)
     out['shots']=str(4 if wordcount<48 else 6 if wordcount>76 else 5)
   return out
  b=stage('boards',boards)
  m=re.search('[456]',b['shots']);n=int(m[0]) if m else 5
  cut=1 if n==4 else 2
  prompt=f'Write an English 15s premium commercial in {n} shots based on the chosen board. Each shot must name a focal length in mm, camera motion, and 30-45 words of visible action. Use a vertical bar to separate camera and action. No location jumps. Shots 1 to {cut} show only the location, no product or its reflection. Shot {cut+1} is the first ring reveal on a hard match cut at 6s. Then show actual details from changing angles. Finish with a still whole-product portrait and the background consequence. Supported motion, gravity, real reflections. Never change features. Never add a support inside the ring or redesign it. No people or text. Do not write times or frame numbers. Include practical rig instructions, specific grade and sound cue at reveal. Written brief overrides visual guesses. JSON strings.'
  return assemble(gen(prompt,json.dumps([info,b['first'],filming_only(choice['fix']),feedback]),['title']+['shot'+str(j+1) for j in range(n)]+['rig','grade','sound'],seed+int(bool(feedback)),.45),brief,n,cut)
 def draft():
  with reviewer() as gen:return write(gen)
 a=stage('first-cut',draft)

 print('5. Continuity review and correction',flush=True)
 def audit(a):
  with reviewer(True) as gen:
   return gen('Judge filming only. Any repair must be a change to the camera, lighting or staging, never the product. Review the actual shots against the exact product brief. Fail physically impossible gestures, inconsistent angles, early reveal, lost product details or unexplained transformation. Return verdict PASS or FAIL, evidence, and a specific repair. Max 35 words each.',json.dumps([brief,a],ensure_ascii=False),['verdict','evidence','repair'],seed,.1)
 review=stage('review',lambda:audit(a))
 flags=validate(a,brief)
 if flags or review['verdict'].strip().upper()!='PASS':
  def repair():
   with reviewer() as gen:return write(gen,json.dumps([flags,filming_only(review['repair']),a]))
  a=stage('revision',repair)
  review=stage('recheck',lambda:audit(a))
 flags=validate(a,brief)
 if review['verdict'].strip().upper()!='PASS':flags.append('review requested')
 save(folder/'result.json',dict(ad=a,flags=flags,review=review))
 result=folder/'Prompt.txt'
 result.write_text(show(a)+'\n\nREVIEW\n'+str(flags or ['No automated flags'])+'\n'+review['evidence']+'\n'+review['repair'],encoding='utf8')
 print(result,flush=True)
 return result
if __name__=='__main__':
 if '--pilot' in sys.argv:
  make('Rose gold ring with a round diamond, six prongs, pavé shoulders and a pierced inner band',root/'Product/DABF08942.webp',here/'pilot3',992)
 else:
  brief=input('Ring description in English > ').strip()
  if not brief:raise SystemExit('Please enter the design.')
  p=input('Optional image path, or Enter to skip > ').strip().strip('"')
  os.startfile(make(brief,Path(p) if p else None))
