import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {generate,videoWindows} from '../model.mjs';
import assert from 'node:assert/strict';
const f=s=>new URL(s,import.meta.url);
const tag='ad-prompt-studio:qlora-v3';
process.env.STUDIO_STRICT='1';
const cases=[
  ['ring',JSON.parse(readFileSync(f('../DABF08942-15s-v1.json'),'utf8')).data],
  ['sunglasses',{brief:'Product-only summer campaign for amber sunglasses with oval lenses and thin brown arms.',format:'Landscape video (16:9)',duration:15}],
  ['pen',{brief:'Graduation gift. A navy fountain pen with a silver clip and a fluted cap. Keep it capped. No people.',format:'Reel (9:16)',duration:12}],
  ['tea',{brief:'Rainy-season gifting video for a clear square tea tin with a red paper label. Keep the lid closed. Product only. In English.',format:'Reel (9:16)',duration:15}]
];
let trace=[];
const fetchOrig=globalThis.fetch;
globalThis.fetch=async(url,options)=>{
  const r=await fetchOrig(url,options), raw=await r.clone().json();
  assert.equal(raw.model,tag);
  trace.push(JSON.parse(raw.response));
  return r;
};
const folder=f('run-04/check-'+Date.now()+'/');
mkdirSync(folder,{recursive:true});
console.log(folder.href);
let history=[];
for(const [name,data] of [...cases,['ring-repeat',cases[0][1]]]){
  trace=[];
  const save=(s,x)=>writeFileSync(new URL(name+s,folder),x);
  try{
    const request={...data,seed:224,recentIdeas:name==='ring-repeat'?history:[]};
    const {concepts}=await generate({...request,task:'concepts'},tag);
    assert.equal(new Set(concepts.map(c=>c.set)).size,3);
    if(name==='ring')history=concepts.map(c=>c.title+' - '+c.visualEvent);
    if(name==='ring-repeat')assert(concepts.every(c=>!history.join(' ').includes(c.visualEvent)));
    const {prompt}=await generate({...request,task:'expand',selected:concepts[0]},tag);
    assert(prompt.includes(data.brief));
    for(const w of videoWindows(data.duration,data))assert(prompt.includes('Shot '+w));
    if(name.startsWith('ring'))assert(prompt.includes('60 degrees')&&!/turns per second|evaporat|closure/i.test(prompt));
    save('.txt',prompt);
    save('.json',JSON.stringify({request,concepts,prompt},null,2));
    console.log(name,concepts.map(c=>c.set),trace.length);
  }catch(e){console.error(name,e.message);process.exitCode=1;}
  finally{save('-raw.json',JSON.stringify(trace,null,2));}
}
