from cinema_cli import *
tok,m=start()
b='Rose gold ring with a round center diamond, six prongs, small diamonds on both shoulders and geometric cutouts inside the band. Slow rotation.'
for seed,style in [(712,'the optical alignment of a mountain arch at dusk'),(816,'a luminous reflection in a flooded palace at night')]:
    path=folder/str(seed)
    path.mkdir(exist_ok=True)
    for n in range(seed,seed+3):
        raw=scene(tok,m,b,n,style)
        print(raw)
        (path/f'{n}.raw').write_text(raw,encoding='utf8')
        try:p=normalize(raw,b)
        except ValueError as e:
            print(e)
            continue
        outputs=draft(tok,m,b,p,n+50)
        (path/'shots.json').write_text(json.dumps(outputs),encoding='utf8')
        print(outputs)
        print(len(save_final(path,b,p,finish(b,p,outputs)).split()))
        break
