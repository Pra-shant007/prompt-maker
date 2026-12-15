import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {pitch,film,keys} from '../../original.mjs';
import {videoWindows} from '../../model.mjs';
const path=s=>new URL(s,import.meta.url), read=s=>readFileSync(path(s),'utf8').trim();
const parse=s=>read(s).split(/\r?\n/).map(x=>JSON.parse(x));
const digest=s=>createHash('sha256').update(s).digest('hex');
const parts=read('collection.txt').split(/# (?:test|validation)/);
assert.equal(parts.length,3);
const sets=['train','validation','test'],seen=new Map(),out={},types={};
const obj=(prompt,answer)=>({prompt,completion:[{role:'assistant',content:JSON.stringify(answer)}]});
const products=new Map();
function add(name,item,type){
  const response=item.completion||item.chosen;
  const hash=digest(response[0].content);
  const group=name.split('-')[0];
  if(seen.has(hash))assert.equal(seen.get(hash),group);
  seen.set(hash,group);
  const request=JSON.parse(item.prompt.at(-1).content);
  if(request.brief){
    const id=request.brief.trim().toLowerCase().replace(/[^a-z0-9]+/g,' ');
    if(products.has(id))assert.equal(products.get(id),group);
    products.set(id,group);
  }
  (out[name]??=[]).push(JSON.stringify(item));
  const tally=types[name]??={};
  tally[type]=(tally[type]||0)+1;
}
for(const [index,part] of parts.entries()){
  const split=sets[index],history=new Map();
  for(const section of part.trim().split(/\r?\n\s*\r?\n/)){
    const lines=section.split(/\r?\n/);
    assert.equal(lines.length,8);
    const [seconds,axis,brief,style]=lines[0].split('|');
    const cols=lines[1].split('|');
    assert.equal(cols.length,7);
    const selected=Object.fromEntries(keys.map((k,i)=>[k,cols[i]]));
    const duration=Number(seconds),format=axis==='vertical'?'Reel (9:16)':'Landscape video (16:9)';
    const info={brief,style,duration,format,selected,avoid:history.get(brief)||[]};
    history.set(brief,[selected.setting+' / '+selected.visualEvent]);
    const shots=lines.slice(2,6),bad=lines[7];
    assert(shots.every(s=>s.length>90)&&bad.length>85);
    const answer={direction:brief+' '+selected.setting+'.',shots,finishing:lines[6]};
    const req=film(info,videoWindows(duration,info));
    const example=obj(req,answer);
    add(split,obj(pitch(info),selected),'original story');
    add(split,example,'shot plan');
    add(split+'-pairs',{prompt:req,chosen:example.completion,rejected:obj(req,{...answer,shots:[shots[0],bad,...shots.slice(2)]}).completion},'continuity');
    const repair=[{role:'system',content:'Repair a flawed commercial beat. Respect all product facts, physical constraints and the requested mood. Write one shootable replacement shot in English as JSON with a shot field.'},{role:'user',content:JSON.stringify({brief,style,setting:selected.setting,before:shots[0],badBeat:bad,after:shots[2]})}];
    add(split,obj(repair,{shot:shots[1]}),'repair');
  }
}
for(const row of parse('data/train.jsonl'))add('train',row,'pilot rehearsal');
for(const row of parse('data/train-pairs.jsonl'))add('train-pairs',row,'pilot continuity');
for(const row of parse('../original-data/train.jsonl'))add('train',row,'V4 rehearsal');
const camera=JSON.parse(read('camera-review.json'));
const shots=new Map(read('camera-beats.txt').split(/\r?\n/).map(line=>{const [id,brief,shot]=line.split('|');return [id,{brief,shot}]}));
for(const m of camera.moves){
  const {brief,shot}=shots.get(m.id);
  assert(brief&&shot.length>95);
  const req=[{role:'system',content:'Give one precise, filmable camera instruction for a commercial as JSON with a shot field. Preserve the subject. Respect the movement and exclusions.'},{role:'user',content:JSON.stringify({brief,camera:m.id,definition:m.description,seconds:m.seconds[0],avoid:m.avoid})}];
  add('train',obj(req,{shot}),'camera');
}
const dir=path('batch-01/');
mkdirSync(dir,{recursive:true});
const files={};
for(const [name,rows] of Object.entries(out)){
  assert.equal(new Set(rows).size,rows.length);
  const body=rows.join('\n')+'\n',file=name+'.jsonl';
  const url=new URL(file,dir);
  if(existsSync(url))assert.equal(readFileSync(url,'utf8'),body,'Create a new batch for changes.');
  else writeFileSync(url,body);
  files[file]={rows:rows.length,sha256:digest(body)};
}
writeFileSync(new URL('manifest.json',dir),JSON.stringify({files,types,cameraSource:camera.credit},null,2));
console.log(types);
