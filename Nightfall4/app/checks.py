from studio import people,timing,screen,similarity,direction
def test():
 assert people('Christmas couple') and people('ek ladka aur ladki')
 assert not people('no people') and not people('no couple')
 assert not people('ring only')
 assert timing(15)==['0-4s','4-7s','7-11s','11-13s','13-15s']
 for s in range(10,61):
  assert all(int(t.split('-')[0])<int(t.split('-')[1][:-1]) for t in timing(s))
 ctx,goal=direction('Christmas ring',False)
 assert 'Christmas' in ctx['events'] and not ctx['missing']
 assert 'adult cast' in direction('Christmas couple',True)[1]
 assert direction('plain wedding band',False)[0]['mode']=='studio'
 assert similarity('Wreath on an old bicycle','wreath on an old bicycle')==1
 draft=dict.fromkeys(['opening','turn','reveal','finish'],'50mm. Repeated background light moves across the table.')
 draft['setting']='Charcoal studio.'
 draft['line']='Test'
 issues=' '.join(screen(draft,ctx,False,'six prongs'))
 assert 'Repeated' in issues and 'Christmas' in issues and 'six' in issues
 print('Routing, timing and quality checks passed.')
if __name__=='__main__':test()

