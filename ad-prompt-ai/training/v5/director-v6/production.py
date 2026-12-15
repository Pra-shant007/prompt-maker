import json,re
def unique(items):
    if len(dict(items))!=len(items):raise ValueError('Repeated field')
    return dict(items)
def compose(raw,brief,rotate=True):
    p=json.loads(raw,object_pairs_hook=unique)
    required='title location opening change match reveal surface light palette sound'.split()
    if not isinstance(p,dict) or not all(isinstance(p.get(k),str) and p[k].strip() for k in required):raise ValueError('Missing scene field')
    p={k:p[k].strip().rstrip('. ') for k in required}
    brief_lower=brief.lower()
    variant=sum(map(ord,p['title']+p['location']))%3
    establish=['35mm at f/4, drifting past a soft foreground edge','28mm at f/5.6, descending from a high view','50mm at f/4, tracking parallel to the foreground'][variant]
    side_move=['Slide left at surface height','Track right at the height of the lower rim','Push closer on a shallow diagonal'][variant]
    arc=[40,55,65][variant]
    ring=bool(re.search(r'\brings?\b',brief,re.I))
    early=' '.join(p[k] for k in ['location','opening','change','match','sound'])
    banned=r'\b(rings?|prongs?|diamonds?|gemstone|jewel(?:ry|lery)?|turntable|spindle|product|band|earrings?|pendant|necklace|bracelet|perfume|watch|bottle|people|woman|man|hands?)\b'
    if re.search(banned,early,re.I):raise ValueError('Premature reveal')
    if re.search(r'\b(rose|flower|blossom)\b',early,re.I) and re.search('petal',early,re.I) and re.search(r'opens|turns toward|fall away|blooms',early,re.I):
        flower=re.search(r'\b(rose|flower|blossom)\b',early,re.I)[0].lower()
        p.update(opening=f'A single open {flower} catches a thin rim of sunlight. One loose petal trembles against the darker leaves',
                 change='A light breeze frees that petal. Track its slow descent until it rests on the stone',
                 match='the bright curved edge of the fallen petal',light='low daylight diffused through the leaves, with a thin white edge on the metal')
    if p['title'].lower()=='the last light':
        p['title']=' '.join(p['match'].split()[-2:])+' / '+p['location']
    if ring:
        for stone in ('ruby','sapphire','emerald','opal','pearl','diamond','amethyst','onyx','garnet'):
            if stone not in brief_lower and stone in p['reveal'].lower():raise ValueError('Invented stone')
    if re.search(r'\b(stationary|motionless|no rotation|do not rotate|no spin|fixed position)\b',brief,re.I):rotate=False
    if ring:
        detail='the geometric cutouts along the inner band' if re.search('cutout|pierced',brief,re.I) else 'the inner curve and thickness of the band'
        side='the small diamonds along the near shoulder' if re.search(r'shoulders?',brief,re.I) and re.search('small diamonds|pav[eé]',brief,re.I) else 'the near shoulder and polished edge'
        crown='the center diamond and all six fixed prongs' if re.search(r'(six|6) prongs',brief,re.I) and 'diamond' in brief.lower() else 'the top face and its exact reference details'
        high='the opposite shoulder and '+crown
        back='both shoulders, the full band and the top face'
        lens='100mm macro at f/8'
    else:
        detail='the lower edge and its material finish'
        side='the closest defining detail'
        high='the opposite contour and upper surface'
        back='the complete silhouette and all signature details'
        lens='85mm close focus at f/5.6'
    motion=['Begin a slow clockwise turn of the entire rigid piece on a concealed flush support, 0 to 15 degrees.','Continue the same turn from 15 to 30 degrees.','Carry the turn from 30 to 45 degrees.','Ease from 45 to 50 degrees and stop by 13s.'] if rotate else ['Lock the product firmly in position.','Keep the product stationary.','Move only the camera.','Maintain the original orientation.']
    return f"""{p['title'].upper()}  /  15 SECONDS  /  9:16  /  24 FPS
Luxury product film. Reference lock — {brief.strip().rstrip('.')}. Preserve proportions, colors, materials, stone count and construction. No people, text, logos, exposed rigs or invented components.

0–3s  |  ESTABLISH THE WORLD
Environment only. Keep the product and its reflection completely out of frame. Location — {p['location']}. {p['opening']}. Start on {establish} into a clear view of the setting. Let the natural location sound arrive before the first movement.

3–5s  |  THE VISUAL CLUE
Still no product. {p['change']}. Cut closer on a 70mm lens. Follow the environmental change and settle on {p['match']}. Place that shape just above center. Hold its outline for the last six frames. Sound cue — {p['sound']}.

5–8s  |  FIRST REVEAL
Match cut from {p['match']} to {p['reveal']} at the same screen position. Use a direct edit without a morph. The product is already seated on {p['surface']}. With a {lens}, drift back from the matched detail to reveal the complete silhouette by 7.5s. {motion[0]} Keep the background soft and physically separate.

8–10s  |  LOW SIDE PROFILE
Cut to a low right profile, matching screen position across the edit. {motion[1]} {side_move}. Pull focus from {side} to {detail}. Use a black flag outside the frame to separate fine edges from the background. Bring up a quiet brushed string note.

10–12.5s  |  HIGH OBLIQUE VIEW
Cut to a {arc}-degree elevated angle. Arc gently toward the far side without crossing the axis. {motion[2]} Transfer focus to {high}. Let a narrow white bounce travel in reflection as the viewing angle changes. One restrained harmonic coincides with the brightest reflection.

12.5–15s  |  HERO PORTRAIT
Return to a wider three-quarter view. {motion[3]} Finish the camera move by 13s. Keep {back} clearly visible. Hold a completely steady portrait for the final two seconds. Let the distant ambience return. End on the product.

LIGHT AND FINISH
Use {p['light']}. Feather a large diffused key across the subject, keeping specular detail below clipping. Grade for {p['palette']}. Preserve true material colors, realistic reflections and consistent shadow direction. No artificial sparkles, sudden scale changes or moving background architecture."""

