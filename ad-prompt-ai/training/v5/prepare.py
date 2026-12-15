"""Widen the learned V4 delta without changing its initial prediction."""
from pathlib import Path
import sys, json, math
parent=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(parent/'deps'))
from safetensors.torch import load_file,save_file
import torch

src=parent/'run-05'/'adapter'
dest=Path(sys.argv[1])
cfg=json.loads((src/'adapter_config.json').read_text())
old=cfg['r']
rank=64
assert old==8 and cfg['lora_alpha']==16 and not cfg['use_rslora']
weights=load_file(src/'adapter_model.safetensors')
torch.manual_seed(12917)
wide={}
for k,w in weights.items():
    if '.lora_A.' in k:
        a=torch.empty((rank,w.shape[1]),dtype=w.dtype)
        torch.nn.init.kaiming_uniform_(a,a=math.sqrt(5))
        a[:old].copy_(w)
        wide[k]=a
    elif '.lora_B.' in k:
        b=torch.zeros((w.shape[0],rank),dtype=w.dtype)
        b[:,:old].copy_(w)
        wide[k]=b
    else:
        raise ValueError(k)
assert len(wide)==288 and sum(w.numel() for w in wide.values())==47185920
for k,a in wide.items():
    if '.lora_A.' in k:
        other=k.replace('.lora_A.','.lora_B.')
        assert torch.equal(a[:old],weights[k]) and torch.equal(wide[other][:,:old],weights[other])
        assert not wide[other][:,old:].count_nonzero()
cfg.update(r=rank,lora_alpha=128)
dest.mkdir(parents=True,exist_ok=False)
save_file(wide,dest/'adapter_model.safetensors',metadata={'format':'pt'})
(dest/'adapter_config.json').write_text(json.dumps(cfg,indent=2))
print('Verified all 144 LoRA pairs. Initial delta preserved. Rank 64, 47,185,920 parameters.')
