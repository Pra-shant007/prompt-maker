from director import *
import tempfile
import library
def test():
 brief='Silver band'
 for n in [4,5,6]:
  cut=1 if n==4 else 2
  x=dict.fromkeys(['title','grade','rig','sound'],'test')
  for i in range(1,n+1):x['shot'+str(i)]='85 mm | '+'Plain line. '*i
  a=assemble(x,brief,n,cut)
  assert not validate(a,brief)
  assert all((s['end']*24).is_integer() or s['end']==15 for s in a['shots'])
  a['shots'][0]['action']='The ring is visible.'
  assert 'possible early product' in validate(a,brief)
  a['shots'][0]['end']=4.5
  assert 'continuity' in validate(a,brief)
 with tempfile.TemporaryDirectory(dir=here) as tmp:
  tmp=Path(tmp)
  clip=tmp/'sample.avi'
  writer=cv.VideoWriter(str(clip),cv.VideoWriter_fourcc(*'MJPG'),12,(96,64))
  try:
   for i in range(36):writer.write(np.full((64,96,3),i*6,dtype=np.uint8))
  finally:writer.release()
  m=sample(clip,tmp/'library')
  assert sample(clip,tmp/'library')==m and len(read(m)['timestamps'])==12
  save(m.parent/'analysis.json',dict(technique='Backlight the openwork',emotion='warmth'))
  save(tmp/'catalog.json',dict(items=[dict(id=m.parent.name)]))
  previous=library.here
  try:
   library.here=tmp
   assert retrieve('silver openwork') and not retrieve('unrelated')
  finally:library.here=previous
 print('PASS 4/5/6-shot continuity, 24 fps alignment, early reveal, deduplication and retrieval')
if __name__=='__main__':test()
