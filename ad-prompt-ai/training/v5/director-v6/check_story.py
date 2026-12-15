from story_cli import root,compose,json
folder=root/'story-first'
for path in sorted(folder.glob('*.raw')):
    brief=path.with_suffix('.brief').read_text(encoding='utf8')
    try:
        raw=path.read_text(encoding='utf8')
        text=compose(raw,brief)
        assert text.count('s  |  ')==6
        assert 'clockwise' not in compose(raw,brief+' Stationary.')
        assert 'clockwise' in text
        assert 'ring' not in text.split('ESTABLISH THE WORLD')[1].split('FIRST REVEAL')[0].lower().split()
        assert len(text.split())>300
        path.with_suffix('.txt').write_text(text,encoding='utf8')
        print(path.name,len(text.split()),'words')
    except ValueError as e:print(path.name,'Rejected',e)
