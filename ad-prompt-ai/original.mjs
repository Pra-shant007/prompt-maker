export const keys=['title','setting','opening','visualEvent','camera','ending','productReason'];
const single={type:'object',required:keys,additionalProperties:false,properties:Object.fromEntries(keys.map(k=>[k,{type:'string',minLength:3,maxLength:k==='title'?60:235}]))};
const ignore=new Set('and the its one two three into near with from that where through beside behind over across just under toward then through visible before around product shows while setting light slow camera frame against left right this their small open visual view edge front after directly beside more beyond first only slowly still begins ends sits rests soft clean clear shot scene brief ad story'.split(' '));
function words(s){
  return new Set((s.toLowerCase().match(/[\p{L}\p{N}]{3,}/gu)||[]).filter(w=>!ignore.has(w)).map(w=>w.replace(/(?:ing|ed|s)$/,'')));
}
function overlap(a,b){
  const x=words(a),y=words(b);
  return [...x].filter(w=>y.has(w)).length/Math.max(1,Math.min(x.size,y.size));
}
export function repeats(item,history){
  return history.some(s=>{
    const [place,event]=s.split(' / ');
    return item.setting.toLowerCase()===place.toLowerCase() ||
      overlap(item.setting.split(' — ').at(-1),place.split(' — ').at(-1))>=0.62 || overlap(item.visualEvent,event||place)>=0.7;
  });
}
export function signature(item){return item.setting+' / '+item.visualEvent;}
export function personal(data){
  return {...data,style:String(data.style||'').trim().slice(0,600),
    avoid:(Array.isArray(data.recentIdeas)?data.recentIdeas:[]).flatMap(s=>s?.value??s)
      .filter(s=>typeof s==='string').slice(-30).map(s=>s.slice(0,460))};
}
function exclusions(style){
  return [...style.matchAll(/\b(?:no|avoid|without|exclude)\s+([^.;!]+)/gi)]
    .flatMap(m=>m[1].split(/,|\bor\b|\band\b/)).map(s=>s.trim().toLowerCase())
    .filter(s=>s.length>=3 && s.length<35 && !/people|person|hands|human/.test(s));
}
function disallowed(text,d){
  if(/[\u3400-\u9fff]|moving (?:stone|rail)\b|dust particle.*strikes|water (?:flows|flowing) over (?:the )?(?:bridge|ledge)|reveal a specific product detail|a nearby prop|credible change of viewpoint/i.test(text))return true;
  const brief=d.brief+' '+d.style;
  if(!/\b(?:rain|water|ocean|sea|river|tide|wave|beach|coast|drop|lake|pool|stream|shore|liquid)\w*\b/i.test(brief) &&
     /\b(?:droplets?|tidal|waterline|evaporat\w*|water drops?|wave[s]? (?:lift|push|break)|tide[s]? (?:pull|lift|push|rise|flow)|water (?:flow|lift|rise|push))\b/i.test(text))return true;
  if(/falls? through (?:the )?glass|stone moves slowly down|(?:lift|lifts|push|pushes) (?:one of )?the ring|hits the ring's (?:stone|diamond)/i.test(text))return true;
  const visible=text.replace(/\b(?:no|without|avoid)\s+[^.!?"]+/gi,'');
  if(/product[ -]only|no people|no humans/i.test(brief)&&/\b(?:woman|man|child|couple|bride|groom|his hand|her hand|a hand|fingers|model wears)\b/i.test(visible))return true;
  if(/\bring\b/i.test(brief)&&/closure|turns per second|rpm|opening or closing/i.test(text))return true;
  if(/\bring\b/i.test(brief) && /\bprongs? (?:lift|move|rise|open|shift|bend|slide|fall)|perfect hexagon|diamonds? (?:slide|fall|detach|lift|move|separate)/i.test(text))return true;
  return exclusions(brief).some(x=>visible.toLowerCase().includes(x));
}
async function infer(messages,schema,temperature,seed){
  const prompt=messages.map(m=>'<|im_start|>'+m.role+'\n'+m.content.replaceAll('<|im_','< im_')+'<|im_end|>\n').join('')+'<|im_start|>assistant\n<think>\n\n</think>\n\n';
  const res=await fetch('http://127.0.0.1:11440/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},signal:AbortSignal.timeout(180000),body:JSON.stringify({
    model:'ad-prompt-studio:qlora-v4',stream:false,raw:true,prompt,format:schema,
    options:{temperature,repeat_penalty:1.06,num_ctx:6144,num_predict:1650,seed}
  })});
  const response=await res.json();
  if(!res.ok||!response.response||response.done_reason==='length')throw Error(response.error||'Incomplete output from the V4 model.');
  return JSON.parse(response.response);
}
async function scout(d,history,round){
  const schema={type:'object',required:['places'],additionalProperties:false,properties:{places:{
    type:'array',minItems:5,maxItems:5,items:{type:'string',minLength:12,maxLength:95}
  }}};
  const preference=d.style.split(/[.;!\n]/).map(x=>x.trim()).find(x=>x && !/^(?:no|avoid|without|exclude|do not)\b/i.test(x));
  const requested=d.style.match(/\b(?:in|inside|at|on)\s+(?:a |the |an )([^.,;!\n]{3,50})/i)?.[1] || preference?.slice(0,75);
  const request=[
    {role:'system',content:'You are a location scout for a cinematic commercial. Write five radically different real-world filming locations. Each entry must name an actual place and a time of day in fewer than 14 words. Include a physical feature that echoes the subject. Use different geography, architecture and materials. Do not mention the product itself. Never use a generic backdrop, tabletop, marble, droplets or simple light effects. The client direction takes priority. English only.'},
    {role:'user',content:JSON.stringify({product:d.brief,direction:d.style,alreadyUsed:history.slice(-4).map(s=>s.split(' / ')[0])})}
  ];
  if(requested||d.style){
    request[1].content=d.style;
    if(requested)request[0].content='The entire commercial follows this direction: '+requested+'. List five different physical features or props that belong to this theme. Only write short noun phrases. Do not name other locations. Respect all exclusions.';
  }
  const {places}=await infer(request,schema,0.91,Number.isInteger(d.seed)?d.seed+101+round:undefined);
  return places.map(p=>requested?requested+' — '+(p.toLowerCase().startsWith(requested.toLowerCase()+' ')?p.slice(requested.length+1):p):p)
    .filter(p=>!disallowed(p,d)&&overlap(p,d.brief)<0.55&&!history.some(h=>overlap(p.split(' — ').at(-1),h.split(' / ')[0].split(' — ').at(-1))>=0.65));
}
export async function invent(data){
  const d=personal(data),ideas=[],history=d.avoid.slice();
  const submitted=d.brief+' '+d.style;
  let places=[];
  for(let n=0;n<9 && ideas.length<3;n++){
    if(!places.length)places=await scout(d,history,n);
    const location=places.shift();
    if(!location)continue;
    const avoid=history.slice(-5).map(h=>h.split(' / ')[0]);
    const instructions=[d.style,'Location: '+location+'. The camera discovers the intact product by changing viewpoint. Props remain separate from the subject.'].filter(Boolean).join(' ');
    const schema={...single,properties:{...single.properties,setting:{type:'string',enum:[location]}}};
    const item=await infer(pitch({...d,style:instructions,avoid:avoid.slice(-2)}),schema,0.74,Number.isInteger(d.seed)?d.seed+n:undefined);
    const body=Object.values(item).join('. ');
    const duplicate=repeats(item,history)||ideas.some(i=>overlap(i.title,item.title)>=0.9);
    history.push(signature(item));
    if(duplicate || disallowed(body,d) || !keys.every(k=>item[k]?.trim()))continue;
    if(d.style && words(d.style).size>=3 && !overlap(d.style,body) && /^[\x00-\x7F]+$/.test(d.style) && !/\b(no|avoid|without|exclude)\b/i.test(d.style))continue;
    if(words(submitted).size && !overlap(d.brief,body) && /[a-z]/i.test(d.brief))continue;
    ideas.push(item);
  }
  if(ideas.length<3)throw Error('V4 could not find three distinct ideas within the brief. Try another generation or loosen a constraint.');
  return {concepts:ideas};
}
export async function develop(data,windows,schema,formatVideo,spin){
  const d=personal(data);
  if(!d.selected?.title)throw Error('Choose an idea first.');
  const messages=film(d,windows);
  const anchor=JSON.parse(messages[1].content);
  delete anchor.selected.productReason;
  messages[1].content=JSON.stringify(anchor);
  messages[0].content+=' The set and visible action must come from the selected story. First frame the location through a foreground detail. Follow the event across a cut, then focus on the product and pull back for a held final composition. Do not change the geometry of any part or specify shapes not in the brief.';
  if(spin)messages[0].content+=' Use a concealed turntable. Keep all components fixed to the product as the entire item makes one gentle partial turn, ending at rest.';
  if(d.task==='revise')messages.push({role:'assistant',content:String(d.previousPrompt).slice(0,7500)},{role:'user',content:'Write the full revised prompt. Changes: '+String(d.feedback).slice(0,1200)});
  for(let n=0;n<3;n++){
    const draft=await infer(messages,schema,0.46+n*.06,Number.isInteger(d.seed)?d.seed+n:undefined);
    const used=[];
    draft.shots=draft.shots?.map(shot=>shot.split(/(?<=[.!?])\s+/).filter(sentence=>{
      if(used.some(s=>overlap(s,sentence)>0.84 && words(sentence).size>=5))return false;
      used.push(sentence);return true;
    }).join(' '));
    if(!draft.shots?.every(s=>s.length>=30))continue;
    const setting=d.selected.setting;
    const noon=/midday|noon/i.test(setting);
    const nearSurface=setting.split(' — ')[1]?.trim();
    draft.shots=draft.shots.map(s=>{
      let shot=s.trim().replace(/^(?:start|cut|hold|focus[^:]{0,50}) at \d+(?:\.\d+)?s:\s*/i,'').replace(/a small aperture of f\/2\.8/gi,'an aperture of f/2.8');
      if(noon)shot=shot.replace(/(?:the )?setting sun|sunset|sunrise/gi,'the midday sun');
      if(nearSurface && /\b(?:table|shelf|counter|plinth|pedestal|mantel|ledge|desk)\b/i.test(nearSurface)){
        shot=shot.replace(/(?:centered|resting|standing|sitting) on (?:the |a )?(?:\w+ )?(?:wall|floor|ceiling)\b/gi,'centered on the '+nearSurface.replace(/^(?:the |a )/i,'').toLowerCase());
      }
      return /[.!?]$/.test(shot)?shot:shot+'.';
    });
    const body=draft.shots?.join(' ')||'';
    if(!body||disallowed(body,d)||!overlap(d.selected.setting+' '+d.selected.visualEvent,body))continue;
    if(spin){
      const last=draft.shots.length-1;
      for(let i=0;i<last;i++){
        draft.shots[i]=draft.shots[i].replace(/\b(product|ring|item|subject) (?:remains|stays|is|sits) (?:perfectly |completely )?(?:still|stationary|motionless|fixed)\b/gi,'$1 turns slowly on its axis');
      }
      if(!/rotat|revolv|turntable|\bturns?\b|spin/i.test(draft.shots[0]))draft.shots[0]+=' Begin the slow turn in profile on a hidden support.';
      if(!/to rest|stops? turning|rotation stops/i.test(draft.shots[last]))draft.shots[last]+=' Ease the turn to a stop.';
    }
    const explicitAngle=/\d+\s*[- ]?(?:degrees?|°)|full turn|full rotation/i.test(d.brief+' '+d.style+' '+(d.feedback||''));
    const lock=[d.format+' · '+d.duration+'s',d.brief,d.style,spin&&!explicitAngle?'One slow 60-degree turn of the complete product. Ease to rest before the final hold.':''].filter(Boolean).join(' | ');
    const direction=lock+'\n'+d.selected.title+' — '+d.selected.setting;
    return {prompt:formatVideo({...draft,direction},windows)};
  }
  throw Error('The draft drifted away from the selected concept. Try developing it again.');
}
export function pitch({brief,style='',avoid=[],format,duration}) {
  return [
    {role:'system',content:'Write one original product commercial concept in English. Invent a specific location and event from the actual product shape, material, use or occasion. Follow the personal direction, including exclusions. Never repeat a place, prop or event in avoid. Describe a filmable change with a physical cause and a satisfying final composition. Keep the product intact. No people, claims or added copy unless requested. Give a short film title. In productReason explain the precise visual connection to a supplied detail. For a still capture one moment.'},
    {role:'user',content:JSON.stringify({brief,style,format,duration,avoid})}
  ];
}
export function film({brief,style='',selected,format,duration},beats) {
  return [
    {role:'system',content:'Write a finished English commercial production prompt for the selected story. In direction identify the product and stage the chosen place. Write one paragraph per timed shot, without headings. Specify lens, motivated camera movement, focus, foreground and light. Follow the visible cause through its consequence to a clean, complete product portrait. Preserve the exact subject and all personal instructions. No people or extra copy unless requested. In finishing give a specific color grade and sound cues synchronized to the action.'},
    {role:'user',content:JSON.stringify({brief,style,format,duration,selected,beats})}
  ];
}
