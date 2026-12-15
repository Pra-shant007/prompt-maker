// Recheck the assembly stage against captured local model responses.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import assert from 'node:assert/strict';
import {generate} from '../model.mjs';
import {join} from 'node:path';
const dir=process.argv[2];
mkdirSync(join(dir,'review'),{recursive:true});
for(const key of ['ring','sunglasses','pen','tea','ring-repeat']){
  const trace=JSON.parse(readFileSync(join(dir,key+'-raw.json'),'utf8'));
  const {request,prompt}=JSON.parse(readFileSync(join(dir,key+'.json'),'utf8'));
  globalThis.fetch=async()=>({ok:true,json:async()=>({response:JSON.stringify(trace.shift())})});
  const tag='ad-prompt-studio:qlora-v3';
  const {concepts}=await generate({...request,task:'concepts'},tag);
  const out=await generate({...request,task:'expand',selected:concepts[0]},tag);
  assert.equal(trace.length,0);
  assert.equal(out.prompt,prompt.replace('from the frosted sun','from the separate side key'));
  writeFileSync(join(dir,'review',key+'.txt'),out.prompt);
  console.log(key,'verified');
}
