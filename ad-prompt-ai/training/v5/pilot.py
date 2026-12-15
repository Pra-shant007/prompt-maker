"""Run a V5 experiment with the shared frozen base, yielding to the local desktop."""
from pathlib import Path
from argparse import Namespace
import sys, socket, time
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
def check():
    if (root/'PAUSE').exists():
        raise SystemExit('Paused by PAUSE file.')
    for port in (11441,11440):
        with socket.socket() as s:
            s.settimeout(.1)
            if s.connect_ex(('127.0.0.1',port))==0:
                raise SystemExit('Stopped for a desktop session. No change to the installed model.')
check()
import train
check()
data=root/'data'
exp=Path(sys.argv[1])
saved=exp/'best'
if saved.exists():
    raise SystemExit('Choose a new experiment directory.')
def guarded(fn):
    def run(*args,**kwargs):
        check()
        return fn(*args,**kwargs)
    return run
train.row_loss=guarded(train.row_loss)
if train.torch.cuda.mem_get_info()[0] < 5*1024**3:
    raise SystemExit('GPU in use. Leaving memory for the desktop.')
train.train(Namespace(data=data,output=saved,resume=exp/'initial',max_tokens=1100,
                      focus_long=None,limit=None,rank=64,lr=3e-5,epochs=2,accumulate=4))
print('Pilot complete. Not deployed.')
