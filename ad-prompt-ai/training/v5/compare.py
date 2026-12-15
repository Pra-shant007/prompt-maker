"""Compare the same corrected and flawed second shots under V4 and the V5 pilot."""
from pathlib import Path
import json,sys,socket
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
def check():
    for port in (11440,11441):
        with socket.socket() as s:
            s.settimeout(.1)
            if s.connect_ex(('127.0.0.1',port))==0:raise SystemExit('Desktop active. Stopping evaluation.')
check()
import train as t
torch=t.torch
check()
exp=Path(sys.argv[1])
ck=here.parent/'hf-qwen3-4b'
tok=t.AutoTokenizer.from_pretrained(ck,local_files_only=True)
base=t.AutoModelForCausalLM.from_pretrained(ck,torch_dtype=torch.bfloat16,local_files_only=True,
    device_map={'':0},attn_implementation='sdpa')
model=t.PeftModel.from_pretrained(base,here.parent/'run-05/adapter',adapter_name='baseline')
model.load_adapter(exp/'best/adapter',adapter_name='pilot')
model.eval()
samples=[json.loads(line) for line in (here/'data/eval-pairs.jsonl').read_text().splitlines()]
report=[]
with torch.no_grad():
    for pair in samples:
        info=json.loads(pair['prompt'][-1]['content'])
        result={'product':info['brief']}
        # The common prefix stops immediately before shot two. Score only the variable text.
        prefix=tok.apply_chat_template(pair['prompt'],tokenize=False,add_generation_prompt=True,enable_thinking=False)
        for version in ('baseline','pilot'):
            model.set_adapter(version)
            scores={}
            for choice in ('chosen','rejected'):
                check()
                content=pair[choice][0]['content']
                shot=json.loads(content)['shots'][1]
                encoded=json.dumps(shot,ensure_ascii=False)[1:-1]
                context=tok.encode(prefix+content[:content.index(encoded)],add_special_tokens=False)
                target=tok.encode(encoded,add_special_tokens=False)
                loss,_=t.row_loss(model,(context+target,len(context)))
                scores[choice]=round(loss.item(),5)
            scores['prefers_chosen']=scores['chosen']<scores['rejected']
            result[version]=scores
        print(result,flush=True)
        report.append(result)
(here/'pilot-01-pairs.json').write_text(json.dumps(report,indent=2))
