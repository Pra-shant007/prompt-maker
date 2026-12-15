import {design, closeup, worlds} from './briefs.mjs';
import {sets} from './sets.mjs';
const tag='ad-prompt-studio:qlora-v3';
const str=maxLength=>({type:'string',minLength:3,maxLength});
const object=properties=>({type:'object',additionalProperties:false,required:Object.keys(properties),properties});
async function infer(messages,format,seed,temperature) {
  const prompt=messages.map(m=>'<|im_start|>'+m.role+'\n'+m.content.replaceAll('<|im_','< im_')+'<|im_end|>\n').join('')+'<|im_start|>assistant\n<think>\n\n</think>\n\n';
  const res=await fetch('http://127.0.0.1:11439/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},signal:AbortSignal.timeout(180000),
    body:JSON.stringify({model:tag,prompt,format,stream:false,raw:true,options:{num_ctx:4096,num_predict:800,temperature,repeat_penalty:1.05,seed}})});
  const r=await res.json();
  if(!res.ok||!r.response||r.done_reason==='length')throw Error(r.error||'The local director returned an incomplete draft.');
  return JSON.parse(r.response);
}
export function supports(data){
  return data.format!=='Still image' && data.task!=='revise' &&
    (data.task==='concepts' ? !/\b(?:voiceover|on-screen copy|actors?|lifestyle model|with people|human model|hands holding|in Hindi|in Hinglish|wearing|person holding|waterfall|riverbank|underwater|studio only|360[ °]|single take)\b/i.test(data.brief) : Object.hasOwn(sets,data.selected?.set));
}
function available(data){
  const recent=(data.recentIdeas||[]).flatMap(i=>i?.value??i).join(' ');
  const keys=Object.keys(worlds).filter(k=>!(/no (?:water|rain)|avoid (?:water|rain)/i.test(data.brief)&&['rain','sail'].includes(k)));
  const preferred=keys.filter(k=>!recent.includes(sets[k][2]));
  return preferred.length>=3?preferred:keys;
}
function finish(s){return s.trim().replace(/[.!?]+$/,'')+'.';}
function details(brief) {
  const parts=brief.split(/[,.;!?|\n]|\s+(?:with|and|featuring|including|has)\s+/i)
    .map(x=>x.trim().replace(/^.*\b(?:for|of a|of an|showcasing|highlighting)\s+/i,'').replace(/^(?:a|an|the)\s+/i,''))
    .filter(x=>x.length>2 && x.length<80 && !/^(?:keep|no |product[ -]only|in english|slow|turn|rotate|show |use |avoid |include |make |create |do not |without )|\b(?:campaign|film|reel|gift|advert|seconds|ad|video|people|rotation|visual poetry)\b/i.test(x));
  return [...new Set(parts)].slice(0,12);
}
const focus = detail=>'the '+detail.trim().replace(/^(?:the|a|an)\s+/i,'');
function connection(idea) {
  const target=focus(idea.detail);
  if(idea.set==='orbit')return 'Frame '+target+' against the opening of the dome. Show the night sky only in the background and as a reflection. Keep every component attached.';
  if(idea.set==='rain')return 'Compose '+target+' below the station clock, with both on the same vertical axis but on opposite sides of the window.';
  if(idea.set==='eclipse')return 'Use the moving shadow as a visual countdown. At maximum eclipse, isolate '+target+' against the dark disc with the independent key.';
  return finish(idea.link);
}
function names(brief,detail){
  return detail.trim().length>2 && brief.toLowerCase().includes(detail.trim().toLowerCase()) &&
    !/^(?:product only|in english|slow rotation|visual poetry|luxury ad)$/i.test(detail.trim());
}
export async function craft(data,spin,windows,formatVideo){
  const {brief,format,duration,seed}=data;
  if(data.task==='concepts'){
    const keys=available(data);
    const options=details(brief);
    const schema=object({ideas:{type:'array',minItems:3,maxItems:3,items:object({set:{type:'string',enum:keys},title:str(44),detail:options.length?{type:'string',enum:options}:str(90),link:str(200)})}});
    const found=new Map();
    for(let n=0;n<3 && found.size<3;n++){
      const {ideas}=await infer(design(brief,keys),schema,Number.isInteger(seed)?seed+n:undefined,0.65);
      for(const idea of ideas){
        if(!keys.includes(idea.set)||found.has(idea.set)||!names(brief,idea.detail))continue;
        const [setting,opening,visualEvent,camera,ending]=sets[idea.set];
        found.set(idea.set,{...idea,setting,opening,visualEvent,camera:camera+' '+focus(idea.detail)+'.',ending,productReason:connection(idea)});
      }
    }
    if(found.size<3){
      if(process.env.STUDIO_STRICT==='1')throw Error('Insufficient distinct grounded concepts: '+JSON.stringify([...found.keys()]));
      return null;
    }
    return {concepts:[...found.values()].slice(0,3)};
  }
  const {set,detail,title}=data.selected;
  const [location,opening,event,move,ending,grade]=sets[set];
  const {lighting}=await infer(closeup(brief,set,detail),object({lighting:str(260)}),seed,0.35);
  const motion=spin?['Begin with the product in profile. Rotate it clockwise as one rigid piece on a hidden turntable.',
    'Carry the same slow turn across the cut.','Let the front come into three-quarter view.',
    'Ease to rest after a total turn of 60 degrees.']:['','','',''];
  const light=set==='eclipse'?lighting.replace(/from the (?:frosted sun|frosted window|window)/gi,'from the separate side key'):lighting;
  const shots=[opening,event,move+' '+focus(detail)+'. '+finish(light),ending].map((s,i)=>[s,motion[i]].filter(Boolean).join(' '));
  const gift=/\b(?:gift|gifting|graduation|anniversary)\b/i.test(brief);
  if(gift) shots[3]+=/graduation/i.test(brief)?
    ' At the bottom of the wider frame, reveal the edge of a rolled diploma tied with navy cord.':
    ' The wider angle reveals a small envelope beside the product, its tucked flap facing the lens. Leave it unmarked.';
  const hold=Math.min(2,Math.max(.5,Math.round(duration*.2)-1));
  shots[2]+=' Begin the final reframing here and match its motion across the cut.';
  shots[3]+=' Lock camera and subject for the last '+hold+(hold===1?' second.':' seconds.');
  const framing=format.includes('9:16')?'Keep essential detail inside the central two thirds of the vertical frame.':'Place the hero on a third and use the width to show the cause of the reveal.';
  const direction=[title+' | '+duration+'s '+format+'.',finish(brief),location,connection(data.selected),framing,'Match the reference throughout. No people, added copy or invented markings.'].join(' ');
  return {prompt:formatVideo({direction,shots,finishing:grade},windows),lighting};
}
