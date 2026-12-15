import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {pitch,film,keys} from '../original.mjs';
import {videoWindows} from '../model.mjs';
const path=s=>new URL(s,import.meta.url);
const read=s=>readFileSync(path(s),'utf8').trim();
const output={train:[],eval:[]};
function idea(parts){
  if(parts.length!==7)throw Error(parts.join('|'));
  return Object.fromEntries(keys.map((k,i)=>[k,parts[i]]));
}
function add(split,prompt,value){
  output[split].push(JSON.stringify({prompt,completion:[{role:'assistant',content:JSON.stringify(value)}]}));
}
const base={duration:15,format:'Reel (9:16)'};
let lastBrief='',avoid=[];
for(const line of read('personal.txt').split(/\r?\n/)){
  const [brief,style,...parts]=line.split('|'),item=idea(parts);
  if(lastBrief!==brief)avoid=[];
  add('train',pitch({...base,brief,style,avoid}),item);
  avoid.push(item.setting+' / '+item.visualEvent);lastBrief=brief;
}
for(const [idx,section] of read('director.txt').split('# validation').entries()){
  const split=idx?'eval':'train';
  for(const b of section.trim().split(/\r?\n\s*\r?\n/)){
    const [brief,...lines]=b.split(/\r?\n/);
    const options=lines.slice(0,3).map(s=>idea(s.split('|')));
    const recent=[];
    for(const item of options){
      add(split,pitch({...base,brief,avoid:recent}),item);
      recent.push(item.setting+' / '+item.visualEvent);
    }
    const selected=options[({'Gold':1,'Pair':2,'Black':1,'White':1})[brief.split(' ')[0]]??0];
    add(split,film({...base,brief,selected},videoWindows(15,{})),{direction:lines[3],shots:lines.slice(4,8),finishing:lines[8]});
  }
}
for(const [idx,section] of read('creative-examples.txt').split('# HOLDOUT').entries()){
  const blocks=section.trim().split(/\r?\n\s*\r?\n/).filter(s=>!s.startsWith('#'));
  for(const [j,b] of blocks.entries()){
    const [first,...options]=b.split(/\r?\n/);
    if(!idx&&j%2===0)continue;
    const [brief,style]=first.split('|');
    add(idx?'eval':'train',pitch({...base,brief,style}),idea(options[j%3].split('|')));
  }
}
mkdirSync(path('original-data/'),{recursive:true});
for(const [name,rows] of Object.entries(output)){
  writeFileSync(path('original-data/'+name+'.jsonl'),rows.join('\n')+'\n');
  console.log(name,rows.length);
}
