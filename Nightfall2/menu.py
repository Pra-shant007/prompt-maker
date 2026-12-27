import sys,os
from pathlib import Path
home=Path(__file__).resolve().parent
def menu():
 print('\n  NIGHTFALL 2.0   /   LOCAL PILOT\n\n  1   Scan reference videos\n  2   Create a new prompt\n  3   Open reference library\n  4   Open results\n  0   Exit\n')
 x=input('Select 0-4 > ').strip()
 if x=='0':return
 if x=='1':
  from library import scan
  scan()
 if x=='3' and not (home/'Library.html').exists():
  from library import scan
  scan()
 if x in ('1','3'):os.startfile(home/'Library.html')
 if x=='2':
  from director import make
  b=input('Describe the ring in English > ').strip()
  if not b:return
  p=input('Optional image path, or Enter to skip > ').strip().strip('"')
  os.startfile(make(b,Path(p) if p else None))
 if x=='4':
  (home/'runs').mkdir(exist_ok=True)
  os.startfile(home/'runs')
if __name__=='__main__':menu()
