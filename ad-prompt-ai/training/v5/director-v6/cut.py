import re,json
from pathlib import Path
from production import compose
def distance(a,b):
    def terms(t):
        return {w for w in re.findall('[a-z]{4,}',t.lower()) if w not in {'with','when','into','from','over','through','then','that','above','behind','across','below'}}
    x,y=terms(a),terms(b)
    return len(x&y)/max(1,len(x|y))
def duplicate(p,history):
    for old in history:
        if distance(p['location'],old['location'])>=.6 or distance(p['opening']+' '+p['change'],old['opening']+' '+old['change'])>.42:return True
    return False
def render(b,p,shots):
    labels=['WORLD','INCITING EVENT','REVEAL','SIDE DETAIL','OVERHEAD ARC','RETURN']
    times=['0–3','3–5','5–8','8–10','10–12.5','12.5–15']
    fixed='stationary' in b.lower()
    ring=bool(re.search(r'\bring\b',b,re.I))
    lock='Keep the object planted and all components fixed. Use the moving camera for parallax.' if fixed else 'Mount the intact product on a flush, invisible rotary rig. Turn clockwise through one continuous 50-degree arc from 5s to 13s. Preserve the angle across edits.'
    feature=''
    if ring:
        feature='Show the interior of the band and the near shoulder in profile, then the setting and opposite shoulder from above. Keep every stone seated and every prong rigid.'
    name=p['title']
    if name.lower().startswith('the last '):name=' '.join(p['match'].split()[-2:])+' / '+p['location']
    lines=[name.upper(),'15 seconds | 9:16 | 24 fps | 4K master | product only',
           'REFERENCE\n'+b+' Preserve geometry, finish, exact color and scale throughout. '+lock+' '+feature,
           'ART DIRECTION\n'+p['location'].capitalize().rstrip('.')+'. Keep the product, its shadow and reflection completely off screen before the five-second cut. Stage it on '+p['surface'].rstrip('.')+'. Foreground detail should separate cleanly from the distant environment.']
    for i,s in enumerate(shots):lines.append(times[i]+'s | '+labels[i]+'\n'+s)
    lines.extend(['LIGHT AND COLOR\nMotivate the key with '+p['light'].rstrip('.')+'. Use a soft return from the opposite side and a black flag to sculpt the edges. Protect bright reflections from clipping. Grade for '+p['palette'].rstrip('.')+' while preserving the reference colors.',
    'SOUND AND EDIT\nUse '+p['sound'].rstrip('.')+' as the recurring motif. Let it lead the reveal by two frames, then thin the mix before the final hold. Use an original score without vocals. Keep the camera and product still from 13s to 15s.',
    'EXCLUSIONS\nNo people, human hands, added text, new logos, extra products, exposed supports, geometry changes, artificial glitter or morphing between the location and product.'])
    return '\n\n'.join(lines)
def save_final(path,b,p,shots):
    text=render(b,p,shots)
    path.mkdir(exist_ok=True,parents=True)
    (path/'scene.json').write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf8')
    (path/'prompt.txt').write_text(text,encoding='utf8')
    return text

