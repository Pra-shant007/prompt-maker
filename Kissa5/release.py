from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import subprocess,sys
base=Path(__file__).resolve().parent
root=base.parent
subprocess.run([sys.executable,str(base/'build.py')],check=True)
files=['INSTALL.cmd','START.cmd','README.md','Kissa5/README.txt','Kissa5/setup.ps1','Kissa5/Kissa-Studio-5.1.mcpb','Kissa5/OPEN-REFERENCES.cmd','Nightfall4/INSTALL.cmd','Nightfall4/INSTALL-CPU.cmd','Nightfall4/READ-ME.txt','Nightfall4/app/install.py','Nightfall4/app/bootstrap.ps1','Nightfall41/launch.py','Nightfall41/app/emotion.py']
for v in ('Nightfall4','Nightfall41'):
 files.append(v+'/START.cmd')
 files.extend(v+'/app/'+n+'.py' for n in 'checks main media models routing studio'.split())
out=root/'Kissa-Studio-5.1-Windows.zip'
with ZipFile(out,'w',ZIP_DEFLATED) as z:
 for f in files:z.write(root/f,'Kissa-Studio/'+f)
with ZipFile(out) as z:
 assert not z.testzip() and len(z.namelist())==28
 print(out.name,out.stat().st_size)
