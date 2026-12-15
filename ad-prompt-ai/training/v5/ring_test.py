import json, sys, re
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import train as t

root = here.parents[1]
out = here / 'ring-compare'
out.mkdir(exist_ok=True)
systems = re.findall("role:'system',content:'([^']+)'", (root/'original.mjs').read_text(encoding='utf8'))
brief = json.loads((root/'DABF08942-15s-v1.json').read_text(encoding='utf-8-sig'))['data']
beats = ['0s–4s','4s–8s','8s–12s','12s–15s']
ck = here.parent/'hf-qwen3-4b'
torch = t.torch
tok = t.AutoTokenizer.from_pretrained(ck, local_files_only=True)
base = t.AutoModelForCausalLM.from_pretrained(ck, torch_dtype=torch.bfloat16, local_files_only=True,
    device_map={'':0}, attn_implementation='sdpa')
model = t.PeftModel.from_pretrained(base, Path('D:/Ad-Prompt-Studio-V5/training-01/sft-2'), adapter_name='v5')
model.load_adapter(here.parent/'run-05/adapter', adapter_name='v4')

@torch.inference_mode()
def generate(stage, system, data, prefix, limit, temp):
    messages = [dict(role='system',content=system),dict(role='user',content=json.dumps(data,ensure_ascii=False,separators=(',',':')))]
    prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)+prefix
    (out/f'{version}-{stage}-input.txt').write_text(prompt, encoding='utf8')
    x = tok(prompt,return_tensors='pt',add_special_tokens=False).to('cuda')
    torch.manual_seed(224)
    ids = model.generate(**x,max_new_tokens=limit,do_sample=True,temperature=temp,top_p=.9,top_k=20,
        repetition_penalty=1.06,pad_token_id=tok.eos_token_id,use_cache=True)
    raw = prefix + tok.decode(ids[0,x.input_ids.shape[-1]:],skip_special_tokens=True).strip()
    (out/f'{version}-{stage}.txt').write_text(raw, encoding='utf8')
    print(version, stage, len(raw), flush=True)
    try:
        return json.JSONDecoder().raw_decode(raw)[0]
    except ValueError:
        return raw

for version in ['V5','V4']:
    model.set_adapter(version.lower())
    model.eval()
    print(version,'ready',flush=True)
    data = dict(brief=brief['brief'],style='',format=brief['format'],duration=brief['duration'])
    idea = generate('concept', systems[-2]+' Return only JSON with string fields title, setting, opening, visualEvent, camera, ending, productReason.',dict(**data,avoid=[]),'{"title":"',550,.74)
    film = generate('film', systems[-1]+' Return only JSON in this structure {"direction":"...", "shots":["...","...","...","..."], "finishing":"..."}. Write one shot for each supplied time range. Describe the slow rotation of the whole ring, preserving the six prongs.',dict(**data,selected=idea,beats=beats),'{"direction":"',950,.46)
    if isinstance(film,dict) and isinstance(film.get('shots'),list) and len(film['shots'])==4 and all(isinstance(s,str) for s in film['shots']):
        parts = [film.get('direction','')]+[b+'  '+s for b,s in zip(beats,film['shots'])]+[film.get('finishing','')]
        (out/f'{version}.txt').write_text('\n\n'.join(parts),encoding='utf8')
