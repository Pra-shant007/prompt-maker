import re,unicodedata
def norm(s):
    return unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
events={
 'Christmas':(r'christmas|x[ -]?mas|noel','lit Christmas tree, festive stocking, bauble, mistletoe or Christmas wreath'),
 'Valentine':(r"valentine(?:s|'s)?|v.day",'heart motif, paired roses, love letter or romantic table for two'),
 'Diwali':('diwali|deepavali|deepawali','diya lamps, rangoli or marigold toran'),
 'birthday':('birthday|bday|janamdin','birthday candles or wrapped birthday presents'),
 'anniversary':('anniversary|saalgirah','a specific shared tradition or anniversary keepsake'),
 'Eid':('eid(?: al fitr)?','crescent, lanterns or festive sweets'),
 'New Year':('new year(?:s)?','midnight celebration'),
 'wedding':('wedding (?:day|morning|ceremony|reception)|shaadi|bridal shower','wedding ceremony or preparation'),
 'graduation':('graduation|convocation','tassel or diploma'),
 'Holi':('holi','festival colours'),
 'proposal':('proposal|propose','an unmistakable commitment gesture'),
 'Mother':(r"mother(?:s|'s)? day",'a family keepsake'),
}
def classify(brief,gen=None):
    s=norm(brief).strip()
    force=re.match(r'^(studio|occasion|plot)\s*:',s)
    positive=re.sub(r"\b(?:not|no|without|avoid|skip)\s+(?:a |the )?(?:christmas|xmas|valentine'?s?|diwali|birthday|story|missing(?: item)?|something is missing|question mark)\b",' ',s)
    days=[day for day,(pat,_) in events.items() if re.search(r'\b(?:'+pat+r')\b',positive)]
    lost=bool(re.search(r'\b(missing|lost gift|forgot|forgotten|question mark|gayab|gayaab|bhool)\b',positive))
    explicit=lost or re.search(r'\b(then|followed by|storyline:|phir|fir us|ki kahani yeh|dikhane se pehle|scene yeh|follow this action|follow the movement|match cut to|(?<!studio )reveals?|uncovers?|drifts?|travels across|sweeps? across|curtain opens|leads? to)\b',positive)
    occasion=bool(days) or re.search(r'\b(occasion|theme (?:is|last)|solstice|equinox|story|kahani|festival|celebration|celebrate|first (?:date|snow(?:fall)?|day|frost|dance|concert|recital|morning|flight|harvest|train|monsoon|edition|city|light)|premiere|homecoming|housewarming|moving day|new home|raksha bandhan|wedding (?:vows|breakfast)|(?:summer|spring) wedding|(?:summer|winter|autumn|spring|rainy) (?:holiday|recital|morning|afternoon|window|noon|vows|walk)|gallery opening|sunrise at the coast|special moment|farewell|reunion|date night|opening night|rakhi|navratri|republic day|independence day)\b',positive)
    if force:mode=force[1]
    elif re.search(r'\b(kahani nahi|no story|no occasion|no theme|sirf product|plain studio|studio only|normal product only)\b',s):mode='studio'
    elif explicit:mode='plot'
    elif occasion:mode='occasion'
    elif gen and not re.search(r'\b(normal|studio|product only|no people|macro|packshot)\b',s):
        ans=gen('Classify this brief as studio for a plain item or style, occasion for a meaningful moment or celebration, plot for a described sequence of events. A wedding band or engagement ring alone is studio. Return only one word.',brief,['mode'],17,.01)['mode'].strip().lower()
        mode=ans if ans in ['studio','occasion','plot'] else 'studio'
    else:mode='studio'
    return dict(mode=mode,events=days if mode!='studio' else [],missing=lost and mode=='plot')

def constraints(ctx):
    m=ctx['mode']
    goal={'studio':'Start on the complete actual piece. No festive scene or narrative. Develop an optical idea grounded in the design.',
          'occasion':'Establish the occasion visibly without lettering. Use one small event that leads naturally to a specific jewellery feature.',
          'plot':'Follow the requested sequence in order. Keep the cause and its payoff clear without dialogue.'}[m]
    for day in ctx['events']:goal+=' '+day+' must be unmistakable in the first shot. Possible visual evidence: '+events[day][1]+'.'
    if not ctx['missing']:goal+=' No missing object, empty spot, puzzle, search or question.'
    return goal+' Product only. One physical set. No people, body parts, violence, broken glass, fantasy, text or product changes. Jewellery stays on one support. Motion comes from the camera, light or a plausible external force.'

def problems(text,ctx):
    s=norm(text)
    s=re.sub(r'\b(?:no|without|exclude) (?:any )?(?:text or )?(?:people|hands|human presence)\b','',s)
    checks=[(r'\b(thumbs?|fingers?|fingertips?|hands?|people|couple|man|woman|child|eyes|wrist|human|silhouette of a person)\b','Remove people and body parts.'),
            (r'\b(shards?|shatter\w*|crack(?:ed|ing)? glass|broken|explod\w*|splinter\w*)\b','Use intact props and safe, plausible motion.'),
            (r'\b(morph\w*|levitat\w*|self.luminous|melting metal|transforms? into|metal ripples|floating ring)\b','Preserve rigid geometry. Use a camera move or edit.'),
            (r'[{}]|\b(copy|action|slogan|tagline|caption|text overlay)\s*:|\b\d+\s*fps\b','Remove labels, braces, generated copy and frame rates.')]
    if not ctx['missing']:checks.append((r'\?|\b(missing|forgotten|lost gift|question mark|empty (space|spot|place))\b','Avoid a missing-item plot.'))
    return [msg for pattern,msg in checks if re.search(pattern,s)]

