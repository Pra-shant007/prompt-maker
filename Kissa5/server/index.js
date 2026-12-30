'use strict';
// Claude Desktop provides Node. Do not invoke a shell or search PATH for Python.
const path = require('path'), fs = require('fs'), os = require('os');
const { spawn } = require('child_process');
let home = process.env.KISSA_FOLDER;
if (!home || !path.isAbsolute(home)) throw Error('Choose the extracted Kissa folder in extension settings.');
if (path.basename(home).toLowerCase() === 'nightfall4') home = path.dirname(home);
const runtime = path.join(home,'Nightfall4','.nightfall');
const python = path.join(runtime,'python','python.exe');
if (![python,path.join(runtime,'ready.json'),path.join(home,'Nightfall4','app','studio.py')].every(p=>fs.existsSync(p)))
  throw Error('Select the trusted folder containing the installed Nightfall4 and Nightfall41 directories.');
const data = path.join(process.env.LOCALAPPDATA || path.join(os.homedir(),'AppData','Local'),'Nightfall5');
const child = spawn(python,['-I','-B','-X','utf8','-u',path.join(__dirname,'kissa.py')],{
 windowsHide:true,stdio:['pipe','pipe','inherit'],env:{...process.env,NF_HOME:home,NF_DATA:data}
});
process.stdin.pipe(child.stdin);
child.stdout.pipe(process.stdout);
child.stdin.on('error',e=>{if(e.code!=='EPIPE') console.error(e.message)});
child.on('error',e=>{console.error(e.message);process.exitCode=1});
child.on('close',code=>{process.stdin.destroy(); process.exitCode=code || 0});
