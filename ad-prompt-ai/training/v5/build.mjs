import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {pitch,film,keys} from '../../original.mjs';
import {videoWindows} from '../../model.mjs';
const file=s=>new URL(s,import.meta.url);
const parts=readFileSync(file('films.txt'),'utf8').split('# validation');
const output=file('data/');
mkdirSync(output,{recursive:true});
const subjectSet=new Set(),seen=new Set(),manifest={};
for(const [i,section] of parts.entries()){
  const name=i?'eval':'train', rows=[], preferences=[];
  const add=(prompt,answer)=>{
    const completion=[{role:'assistant',content:JSON.stringify(answer)}];
    const line=JSON.stringify({prompt,completion});
    assert(!seen.has(line));seen.add(line);rows.push(line);
  };
  const last=new Map();
  for(const block of section.trim().split(/\r?\n\s*\r?\n/)){
    const lines=block.split(/\r?\n/).map(x=>x.trim());
    assert.equal(lines.length,8);
    const [brief,style]=lines[0].split('|');
    if(i)assert(!subjectSet.has(brief));else subjectSet.add(brief);
    const fields=lines[1].split('|');
    assert.equal(fields.length,keys.length);
    const selected=Object.fromEntries(keys.map((k,n)=>[k,fields[n]]));
    const data={brief,style,selected,avoid:last.get(brief)||[],format:'Reel (9:16)',duration:15};
    last.set(brief,[selected.setting+' / '+selected.visualEvent]);
    const shots=lines.slice(2,6),finishing=lines[6],error=lines[7];
    const plan={direction:brief+' '+selected.setting+'.',shots,finishing};
    assert(shots.every(s=>s.length>=95));
    assert(!JSON.stringify(plan).includes(error));
    const messages=film(data,videoWindows(15,data));
    add(pitch(data),selected);
    add(messages,plan);
    const repair=[{role:'system',content:'Repair a flawed commercial beat. Respect all product facts, physical constraints and the requested mood. Write one shootable replacement shot in English as JSON with a shot field.'},
      {role:'user',content:JSON.stringify({brief,style,setting:selected.setting,before:shots[0],badBeat:error,after:shots[2]})}];
    add(repair,{shot:shots[1]});
    preferences.push(JSON.stringify({prompt:messages,chosen:[{role:'assistant',content:JSON.stringify(plan)}],rejected:[{role:'assistant',content:JSON.stringify({...plan,shots:[shots[0],error,shots[2],shots[3]]})}]}));
  }
  for(const [suffix,list] of [['',rows],['-pairs',preferences]]){
    const body=list.join('\n')+'\n',filename=name+suffix+'.jsonl';
    writeFileSync(new URL(filename,output),body);
    manifest[filename]={count:list.length,sha256:createHash('sha256').update(body).digest('hex')};
  }
}
writeFileSync(new URL('manifest.json',output),JSON.stringify(manifest,null,2));
console.log(manifest);
