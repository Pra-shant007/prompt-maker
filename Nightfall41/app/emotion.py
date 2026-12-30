"""Adult-story direction for Nightfall 4.1. No weight or runtime changes."""
import json,random,re
from media import read,save,reviewer
angles=['a small repair that shows somebody remembered','a repeated household ritual with one deliberate change','a distance that has just ended','a first in a new shared life','a private joke visible in two everyday objects','an unexpected reversal of who gives and who receives','a sacrifice recognised through wear on an ordinary object','a pattern passed between generations','an old ambition finally realised','two different habits that make a pair','a reunion told through what someone unpacked','something once borrowed now deliberately returned']
def history(root):
 past=[]
 for p in sorted(root.glob('*/story.json'),reverse=True):
  try:
   item=read(p)
   past.append((item['angle'],item['clue'],item['selected']))
  except (ValueError,KeyError,OSError):continue
  if len(past)>=30:break
 return past
def signature(s):
 return {w.rstrip('s') for w in re.findall(r'[a-z]{4,}',s.lower())}-set('small old worn their they golden christmas gold light from near beside under with into that this ring diamond reveal couple rose velvet silver tree gift show hand look other open same'.split())
def similar(x,y):
 a,b=signature(x),signature(y)
 return len(a&b)/max(1,len(a|b))
def risks(text):
 errors=[]
 if re.search(r'\blid\b.{0,80}\b(?:over|onto|covers?)\b|\b(?:covers?|conceals?)\b.{0,25}\b(?:ring|stone|jewell?ry)\b',text,re.I):
  errors.append('Do not cover the product. Resolve the emotion with the keepsake instead of the lid.')
 if re.search(r'\b(private joke|inside joke|shared secret|unspoken promise|shared history|shared memory|meaningful symbol|shared memories|their special|secret message)\b',text,re.I):
  errors.append('Show what connects them with a concrete visual detail. No abstract private references or messages to read.')
 if re.search(r'\b(?:clos(?:e|ing|es)|shut(?:s|ting)?)\s+(?:the |an? |their |its )?(?:velvet |jewell?ry |ring )?(?:case|box|lid)\b',text,re.I):
  errors.append('Case stays open even in the reaction. End with a gesture involving the original clue.')
 return errors
def plan(folder,inp,seed,base,explicit=False):
 from studio import invented
 past=history(folder.parent)
 recent=[a for a,_,_ in past[:6]]
 choices=[a for a in angles if a not in recent]
 random.Random(seed).shuffle(choices)
 prior=[c for _,c,_ in past[:8]]
 payload=dict(brief=inp['brief'],seconds=inp['seconds'],avoid_reusing=[] if explicit else prior)
 pool={}
 print('2/5   Exploring relationship histories',flush=True)
 with reviewer() as g:
  for j in range(2):
   keys=list('abc')
   axes=dict(zip(keys,choices[j*3:j*3+3]))
   prompt=base+""" Create three different silent micro-stories. Use the creative question for each key as a springboard, always respecting the user's story. Every pitch must be 40 to 60 words. Begin with a concrete clue of 1-4 words followed by | then tell the action. A viewer must SEE the history before the product appears. Make the occasion drive the action. Show a surprising but logical change in the clue. A shared outline or gesture must motivate a cut to the jewellery already resting inside an open box. End by doing something with the clue that proves recognition. No vague memories, legible writing, magical movement, extra jewellery or smiles as the only payoff. No flashbacks. Use a different clue in each idea."""
   prompt+=' Each idea must make a silent viewer able to say WHY today matters. Show two states such as new and worn, apart and together. Let a person complete an action begun by the other. Never close the box or touch the jewellery. No written jokes or vague secrets.'
   batch=g(prompt,json.dumps(dict(**payload,questions=axes)),keys,seed+j,.85)
   for k in keys:
    pitch=batch[k].strip()
    clue,sep,text=pitch.partition('|')
    if not sep or not signature(clue) or len(clue.split())>7 or len(text.split())<18 or invented(pitch,inp['brief']) or risks(text):continue
    if not explicit and not signature(clue).intersection(signature(text)) and len(pool)>1:continue
    if not explicit and re.search(r'\b(solitaire|ring)\b',inp['brief'],re.I) and re.search(r'\b(separate|another|second|additional|borrowed) (?:silver |gold )?(?:ring|band)\b|\bsilver band\b',text,re.I) and 'silver' not in inp['brief'].lower():continue
    if not explicit and any(similar(clue,c)>=.49 or similar(text,s)>.39 for _,c,s in past):continue
    if any(similar(clue,d['clue'])>=.49 or similar(text,d['selected'])>.44 for d in pool.values()):continue
    pool[str(len(pool)+1)]=dict(angle=axes[k],clue=clue.strip(),selected=text.strip())
   payload['avoid_reusing']=payload['avoid_reusing']+[v['clue'] for v in pool.values()]
 if not pool:raise ValueError('No new story passed the originality checks. Try a more specific brief.')
 save(folder/'ideas.json',pool)
 print('3/5   Testing silent readability and emotional payoff',flush=True)
 with reviewer(True) as g:
  pick=g(base+' Choose the strongest pitch by numeric id. Reject any story whose history requires narration. Prefer a real change in the meaning of an object, a readable reason for this gift today, and a specific final gesture. State the evidence, and one risk to fix.',json.dumps([inp['brief'],pool]),['id','evidence','risk'],seed,.08,choices={'id':list(pool)})
 pick.update(pool[pick['id']])
 save(folder/'concept.json',pick)
 save(folder/'story.json',pick)
 return pick
def issues(d,brief):
 early=d['opening']+' '+d['turn']
 bad=risks(' '.join(d[k] for k in ('opening','turn','reveal','finish')))
 if not re.search(r'\b(first shot|immediately|from the start|opening shot|starts? on|start with the ring)\b',brief,re.I):
  if re.search(r'\b(ring|diamond|solitaire|pendant|necklace|bracelet|earrings?|jewellery)\b',early,re.I):bad.append('Keep jewellery out of opening and turn. Reveal it only in the macro.')
 if re.search(r'\b(remembering|symbolizing|realizes|reminisces|recalls|remembers)\b',early,re.I):bad.append('Replace internal thoughts with a visible action.')
 if re.search(r'\b(tracks?|pans?|dollies|glides?)\b[^.]{0,140}\b(locked|stationary camera|camera remains fixed)\b',str(d),re.I):bad.append('One camera action per shot.')
 return bad
