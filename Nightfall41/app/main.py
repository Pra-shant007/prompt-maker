import sys,os,traceback,json
from pathlib import Path
import models
from studio import make,results,people,here
def ask(label,options,default):
 while True:
  v=input(label+' ['+default+']  ').strip().lower() or default
  if v in options:return v
  print('Choose one of',', '.join(options))
def main():
 print('\n  NIGHTFALL   /   4.1 Preview                                       LOCAL STUDIO')
 print('  Jewellery film prompts  |  English or Hinglish briefs  |  English output\n')
 ready=models.store/'ready.json'
 if not ready.exists():raise RuntimeError('Run INSTALL.cmd first.')
 cfg=json.loads(ready.read_text(encoding='utf8'))
 for k in ['writer','review','projector','engine']:
  if not (models.store/cfg[k]).exists():raise RuntimeError('Missing '+k+'. Run INSTALL.cmd to repair.')
 print('  Engine:',cfg['engine'],' |  9B writer + 4B review and vision')
 while True:
  op=ask('\n  1  New prompt     2  Open results     3  Quit',list('123'),'1')
  if op=='3':return
  if op=='2':
   results.mkdir(exist_ok=True)
   os.startfile(str(results))
   continue
  try:
   raw=input('\n  Drag a product photo here, or Enter for text only\n  > ').strip().strip('"')
   photo=Path(raw) if raw else None
   if photo and (not photo.is_file() or photo.suffix.lower() not in ['.jpg','.jpeg','.png','.webp']):raise ValueError('Use a local JPG, PNG or WebP file.')
   brief=input('  Product and idea, e.g. Rose gold solitaire, Christmas, couple\n  > ').strip()
   if not brief:raise ValueError('Add the product and key details.')
   cast=ask('  1  Product only     2  Adult story',list('12'),'2' if people(brief) else '1')=='2'
   seconds=int(input('  Duration in seconds, 10 to 60 [15]  ').strip() or '15')
   aspect={'1':'9:16','2':'16:9','3':'1:1'}[ask('  1  Reel     2  Landscape     3  Square',list('123'),'1')]
   print('\n ',seconds,'seconds |',aspect,'|','Adult story' if cast else 'Product only')
   if ask('  Generate? y/n',['y','n'],'y')=='n':continue
   path=make(brief,photo,cast,seconds,aspect)
   print('\n  '+('Draft flagged for review.' if path.name.startswith('Needs') else 'Prompt ready.'))
   os.startfile(str(path))
  except (ValueError,OSError,RuntimeError,KeyError) as e:
   print('\n  Could not finish:',e)
   print('  Check input or run INSTALL.cmd for repair. GPU memory error? Use INSTALL-CPU.cmd.')
   with (here/'errors.log').open('a',encoding='utf8') as f:traceback.print_exc(file=f)
if __name__=='__main__':
 try:main()
 except (EOFError,KeyboardInterrupt):print('\nClosed.')
 except Exception as e:print(e);sys.exit(1)
