import {readFileSync as read,writeFileSync as write,mkdirSync} from 'node:fs';
import {messagesFor} from '../model.mjs';
const fields=['title','setting','opening','visualEvent','camera','ending','productReason'];
const file=p=>new URL(p,import.meta.url);
const row=(data,answer)=>JSON.stringify({prompt:messagesFor(data,true),completion:[{role:'assistant',content:JSON.stringify(answer)}]});
const [fresh,validation]=read(file('director.txt'),'utf8').split('# validation');
mkdirSync(file('director-data/'),{recursive:true});
for(const [name,text] of [['train',fresh],['eval',validation]]){
 const rows=[];
 for(const block of text.trim().split(/\r?\n\s*\r?\n/)){
   const [brief,...rest]=block.split(/\r?\n/);
   if(rest.length!==9) throw Error(brief);
   const concepts=rest.slice(0,3).map(line=>{
     const parts=line.split('|');
     if(parts.length!==7) throw Error(line);
     return Object.fromEntries(fields.map((k,i)=>[k,parts[i]]));
   });
   const base={brief:brief+' Product only. In English.',duration:15,format:'Reel (9:16)'};
   rows.push(row({...base,task:'concepts'},{concepts}));
   const pick=({'Gold':1,'Pair':2,'Black':1,'White':1})[brief.split(' ')[0]]??0;
   rows.push(row({...base,task:'expand',selected:concepts[pick]},{direction:rest[3],shots:rest.slice(4,8),finishing:rest[8]}));
 }
 const prior=read(file(name+'.jsonl'),'utf8').trim().split(/\r?\n/).map(s=>JSON.parse(s));
 for(const [i,old] of prior.entries()){
   const request=JSON.parse(old.prompt[1].content), answer=JSON.parse(old.completion[0].content);
   if(name==='train' && i>=125) continue;
   if(answer.concepts && request.duration && !/closure|sealed|opening the bottle/i.test(JSON.stringify(answer))) rows.push(row({...request,task:'concepts'},answer));
   if(answer.shots && i<30 && name==='train') rows.push(row({...request,task:request.feedback?'revise':'expand'},answer));
   if(answer.prompt && i<30) rows.push(row({...request,task:'expand'},answer));
 }
 write(file('director-data/'+name+'.jsonl'),rows.join('\n')+'\n');
 console.log(name,rows.length);
}
