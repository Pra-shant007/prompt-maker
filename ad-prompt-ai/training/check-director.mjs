import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {generate, messagesFor, videoWindows} from '../model.mjs';
const file = path=>new URL(path,import.meta.url);
const ring=JSON.parse(readFileSync(file('../DABF08942-15s-v1.json'),'utf8')).data;
const history=JSON.parse(messagesFor({...ring,task:'concepts',recentIdeas:[{value:['A','B']},'C']},true)[1].content);
assert.deepEqual(history.recentIdeas,['A','B','C']);
const model=process.env.AD_PROMPT_MODEL;
assert.equal(model,'ad-prompt-studio:qlora-v2');
process.env.STUDIO_STRICT='1';
const cases = [
  ['ring',ring],
  ['tea',{brief:'Rainy-season gifting video for a clear square tea tin with a red paper label. Keep the lid closed. Product only. In English.', duration:15, format:'Reel (9:16)'}],
  ['bell',{brief:'Minimal weekend still ad for a mustard-yellow bicycle bell with a domed body and a single black thumb lever. Product only. In English.',duration:null,format:'Still image'}]
];
for(const [name,data] of cases) {
  if(process.argv.length>2 && !process.argv.slice(2).includes(name)) continue;
  const {concepts}=await generate({...data,task:'concepts',seed:224});
  console.log(name,concepts.map(c=>c.title));
  const {prompt}=await generate({...data,task:'expand',selected:concepts[0],seed:224});
  const result={model,data,concepts,prompt};
  writeFileSync(file('run-03/'+name+'.json'),JSON.stringify(result,null,2));
  writeFileSync(file('run-03/'+name+'.txt'),prompt);
  if(data.duration) for(const w of videoWindows(data.duration,data)) assert(prompt.includes('Shot '+w));
  if(name==='ring') assert(!/\b(closure|packaging|sealed|lid|opening or closing)\b/i.test(prompt));
  if(name==='tea') assert(!/\bteacup\b/i.test(prompt));
  console.log(name,prompt.length);
}
