import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {generate,videoWindows} from '../model.mjs';
import {signature,repeats} from '../original.mjs';
import assert from 'node:assert/strict';
const tag='ad-prompt-studio:qlora-v4';
const ring=JSON.parse(readFileSync(new URL('../DABF08942-15s-v1.json',import.meta.url),'utf8')).data;
const out=new URL('run-05/check-'+Date.now()+'/',import.meta.url);
mkdirSync(out,{recursive:true});
console.log(out.href);
const original=globalThis.fetch;
let calls=[];
globalThis.fetch=async(url,options)=>{
  assert.equal(JSON.parse(options.body).model,tag);
  assert.equal(url,'http://127.0.0.1:11440/api/generate');
  const r=await original(url,options);
  const raw=await r.clone().json();
  assert.equal(raw.model,tag);
  calls.push(JSON.parse(raw.response));
  return r;
};
const cases=[
  ['ring',ring,''],
  ['repeat',ring,''],
  ['personal',ring,'Winter anniversary in an alpine cabin. Warm amber colors. No water. No flowers.'],
  ['other',{brief:'Product only. A turquoise electric guitar with a cream pickguard and six strings.',format:'Landscape video (16:9)',duration:12},'Late night recording session. No people.']
];
const history=[];
for(const [i,[name,input,style]] of cases.entries()){
  if(process.argv.length>2&&!process.argv.slice(2).includes(name))continue;
  calls=[];
  const data={...input,style,seed:927+i,recentIdeas:[...history]};
  const save=(suffix,val)=>writeFileSync(new URL(name+suffix,out),typeof val==='string'?val:JSON.stringify(val,null,2));
  try{
    const {concepts}=await generate({...data,task:'concepts'},tag);
    assert.equal(concepts.length,3);
    for(const item of concepts){
      assert(!item.set && !repeats(item,history));
      history.push(signature(item));
    }
    save('.json',{data,concepts});
    console.log(name,concepts.map(c=>c.setting));
    const {prompt}=await generate({...data,task:'expand',selected:concepts[0]},tag);
    save('.txt',prompt);
    for(const w of videoWindows(input.duration,{}))assert(prompt.includes('Shot '+w));
    if(name==='personal')assert(/cabin|alpine|winter|snow|fireplace/i.test(concepts.map(signature).join(' ')));
    console.log(name,prompt.length,calls.length);
  }catch(err){console.error(name,err.message);process.exitCode=1;}
  finally{save('-raw.json',calls);}
}
