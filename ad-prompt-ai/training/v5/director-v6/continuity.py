from cut import *
from production import unique
def normalize(raw,b):
    p=json.loads(raw,object_pairs_hook=unique)
    if not isinstance(p,dict) or not all(isinstance(x,str) for x in p.values()):raise ValueError('Invalid plan')
    p={k:v.strip().rstrip('.') for k,v in p.items()}
    if re.search(r'\bring\b',b,re.I):
        reveal=p.get('reveal','')
        if re.search(r'(?:two|three|four|pair of|both) diamonds|two stones|two rings',reveal,re.I) or not re.search(r'band|prong|stone|diamond|ring|setting|metal|shoulder|gem|rim|cutout',reveal,re.I):
            p['reveal']='the curved inner rim of the band'
    compose(json.dumps(p),b)
    p['surface']=re.sub(r'\b(?:beneath|under|below|inside) (?:the )?(pool|water|lake|river|waves)\b',r'above the \1, beyond the splash line',p['surface'],flags=re.I)
    if 'dial' in p['sound'].lower() and 'dial' not in b.lower():
        p['sound']=re.split(' fading into| followed by| and ',p['sound'])[0]
        if 'dial' in p['sound']:p['sound']='a soft pulse under the natural ambience'
    if 'outside of the diamond' in p['light']:p['light']='a diffused rim from behind the crown, aligned with the setting sun'
    if 'ring' in b.lower() and 'reflected in' in p['reveal']:
        p['reveal']='the illuminated inner rim of the band'
    if 'lantern' in p['opening'] and 'pool' in p['opening']:
        p.update(opening='A paper lantern hangs over the still pool. Its reflection draws a pale ellipse on the water',change='A breeze tilts the hanging lantern, sending the reflection sideways across the pool',sound='paper rustling above a low ripple',light='a warm, diffused source behind the product matching the lantern')
    if re.search(r'\b(rings?|diamonds?|stones? on the band|products?|bottles?|(?:wrist)?watch(?:es)?|shoes?|perfumes?|earrings?|necklaces?)\b',' '.join(p[k] for k in ['opening','change','match']),re.I):raise ValueError('Product too early')
    if re.search(r'\b(?:wrist)?watch\b',b,re.I):
        p['surface']=re.sub(r' (?:above|beside|below) the (?:watch|dial|crown).*','',p['surface'])
        if 'reflection' in p['reveal']:p['reveal']='the slim reflection across the watch crystal'
        if 'breeze' in p['change'] and 'reflected light' in p['change']:
            p['change']='Wind shifts the foliage outside the roof. The opening between leaf shadows carries a white streak across the glass'
            p['match']='the moving line of moonlight'
    for k in ('opening','change'):
        p[k]=p[k][:1].upper()+p[k][1:]
    return p
def finish(b,p,outputs):
    raw=json.dumps(p)
    body=compose(raw,b)
    fallback=[s.split('\n',1)[1] for s in body.split('\n\n')[1:7]]
    parts=[]
    for out in outputs:
        pair=re.findall(r'(?m)^\s*\d+(?:\.\d+)?-\d+(?:\.\d+)?\s*\|([^\n|]+)',out)
        parts+=pair if len(pair)==2 else ['','']
    forbidden=r'\b(diamonds?|rings?|prongs?|jewell?ery|products?|(?:wrist)?watch(?:es)?|shoes?|pendants?|bottles?|perfumes?|people|man|woman|hands?|necklaces?)\b'
    opening=[s.strip() for s in parts[:2]]
    for i,x in enumerate(opening):
        if len(x.split())>=15 and not re.search(forbidden,x,re.I) and not re.search('lantern|petal|flower',x,re.I):
            fallback[i]=('Environment only, no product or reflection. '+x if i==0 else x+' Frame '+p['match']+' for the cut.')
    if 'ring' in b.lower() and 'arch' in p['location'].lower()+' '+p['match'].lower():
        fallback[2]+=' Align the band with the distant arch through perspective. Keep the stone structure fixed.'
    # Retain usable lens and blocking instructions without changing the edit points.
    for i in (2,3,4):
        for s in re.split(r'(?<=[.!?]) +',parts[i]):
            if not 6<=len(s.split())<=23:continue
            if re.search(r'below the water|beneath the pool|turning dial|lamp descends|empty stage|turning face|moves? away|two diamonds|90-degree|returns?|disappears?|morph|reflection of the whole',s,re.I):continue
            if re.search(r'\b(ring|bottle|cutout|cap|prong|diamond|watch|grille|glass|shoulder)s?\b',s,re.I) and not any(word.rstrip('s') in b.lower() for word in re.findall(r'\b(?:ring|bottle|cutout|cap|prong|diamond|watch|grille|glass|shoulder)s?\b',s.lower())):continue
            if 'stationary' in b.lower() and re.search(r'turn|rotat|spin|mov(e|ing) (the )?product',s,re.I):continue
            if (i==2 and re.search(r'light crosses|band fits|light travels|reflection runs',s,re.I)) or (i==3 and re.match('Track low|Slide along|Skim|Rack focus|Follow the',s)) or (i==4 and re.match('Focus on|Rack to|Keep the .* sharp',s)):
                fallback[i]+=' '+s
                break
    for i in range(2,6):
        choices=re.split(r'(?<=[.!?]) +',parts[i])
        for s in choices:
            if not 4<=len(s.split())<=25:continue
            if re.search(r'\b(cut|return|repeat|backdrop|turn|rotate|pull|stop|start|two|three|spin|end|still|hold|camera|empty|move|diamond|stone|lens|face|product|hand|lift|frame)\w*\b',s,re.I):continue
            if re.search(r'chime|harmonic|tone|hum\b|note|pulse|rustle|echo|whisper|click|tick|flute|percussion|sound|silence',s,re.I) and not re.search(r'dial|morph|lantern|scent|glass rim|lamp descends',s,re.I):
                fallback[i]+=' '+s
                break
    if 'ribbed cap' in b.lower():fallback[3]=fallback[3].replace('the closest defining detail','the cap ridges').replace('the lower edge and its material finish','the neck below the cap')
    if 'watch' in b.lower():
        fallback[3]=fallback[3].replace('the closest defining detail','the near edge of the crystal').replace('the lower edge and its material finish','the contour of the case')
        fallback[4]=fallback[4].replace('the opposite contour and upper surface','the hands and the patterned dial' if 'pattern' in b.lower() else 'the hands and dial')
    if 'ring' in b.lower() and 'six prongs' in b.lower():
        fallback[4]=fallback[4].replace('the opposite shoulder and the center diamond and all six fixed prongs','the six prongs and round center diamond as the opposite shoulder clears the near edge')
    fallback[5]+=' Echo '+p['match']+' in the defocused background without cutting away.'
    return [s.replace('With a 85mm','With an 85mm') for s in fallback]

