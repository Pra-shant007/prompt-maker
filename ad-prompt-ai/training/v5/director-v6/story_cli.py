from pathlib import Path
import json,secrets,time,sys
from production import compose
root=Path(__file__).resolve().parent
def generate(tok,m,brief,folder,seed=None):
    from reveal import plan
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'brief.txt').write_text(brief,encoding='utf8')
    for i in range(4):
        n=secrets.randbelow(2**31) if seed is None else seed+i
        raw=plan(tok,m,brief,n,folder)
        try:
            result=compose(raw,brief)
        except ValueError as e:
            print('Retrying scene:',e)
            continue
        file=folder/'prompt.txt'
        file.write_text(result,encoding='utf8')
        print(result,'\nSaved to',file)
        return file
    raise ValueError('Four drafts failed validation. Raw drafts saved in '+str(folder))
if __name__=='__main__':
    from reveal import open_model,torch
    torch.set_num_threads(2)
    print('V6 | Story first | 15s vertical | Slow rotation unless you request stationary')
    tok,m=open_model()
    while True:
        brief=input('Describe your product in English (Enter to exit) > ').strip()
        if not brief:break
        try:generate(tok,m,brief,root/'personal'/time.strftime('%Y%m%d-%H%M%S'))
        except ValueError as e:print(e)
