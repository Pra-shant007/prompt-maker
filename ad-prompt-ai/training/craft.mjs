import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {worlds,design,closeup} from '../briefs.mjs';
const path=s=>new URL(s,import.meta.url);
mkdirSync(path('craft-data/'),{recursive:true});
const groups=readFileSync(path('craft.txt'),'utf8').split('# validation');
for(const [index,group] of groups.entries()){
  const rows=[];
  function add(prompt,target){rows.push(JSON.stringify({prompt,completion:[{role:'assistant',content:JSON.stringify(target)}]}));}
  for(const block of group.trim().split(/\r?\n\s*\r?\n/)){
    const [brief,...lines]=block.split(/\r?\n/);
    const ideas=lines.map(line=>{
      const [set,title,detail,link,lighting]=line.split('|');
      if(!worlds[set]||!lighting||!brief.toLowerCase().includes(detail.toLowerCase()))throw Error(line);
      add(closeup(brief,set,detail),{lighting});
      return {set,title,detail,link};
    });
    add(design(brief,Object.keys(worlds)),{ideas});
  }
  const suffix=index?'eval':'train';
  writeFileSync(path('craft-data/'+suffix+'.jsonl'),rows.join('\n')+'\n');
  console.log(suffix,rows.length);
}
