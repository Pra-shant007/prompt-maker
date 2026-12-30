import json,os,time
from pathlib import Path
here=Path(__file__).resolve().parent
data=here
import subprocess,socket,urllib.request,urllib.error,contextlib,secrets
store=here.parent/'.nightfall'
setup=None
@contextlib.contextmanager
def reviewer(independent=False,vision=False,*,features=False,adapter=None):
 cfg=setup or json.loads((store/'ready.json').read_text(encoding='utf8'))
 lib=store/cfg['engine']
 model=store/cfg['review' if independent else 'writer']
 if not model.is_file():raise RuntimeError('Missing model. Run INSTALL.cmd again.')
 env=os.environ.copy()
 env['PATH']=str(lib)+';'+env['PATH']
 with socket.socket() as s:
  s.bind(('127.0.0.1',0))
  port=s.getsockname()[1]
 key=secrets.token_hex(24)
 cmd=[str(lib/'llama-server.exe'),'-m',str(model),'--host','127.0.0.1','--port',str(port),'--api-key',key,'-c','4096','-np','1','-ngl',str(cfg['layers'][int(independent)]),'-ub','256','-t','8']
 if features:
  cmd+=['--embedding','--pooling','none','--embd-normalize','-1','-ub','1024']
 if adapter:
  cmd+=['--lora',str(Path(adapter).resolve())]
 if vision:
  assert independent
  cmd+=['--mmproj',str(store/cfg['projector']),'--no-mmproj-offload']
 addr=f'http://127.0.0.1:{port}'
 client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
 def request(endpoint,obj=None):
  req=urllib.request.Request(addr+endpoint,data=None if obj is None else json.dumps(obj).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
  with client.open(req,timeout=1200) as result:return json.load(result)
 with (here/'engine.log').open('a',encoding='utf8') as log:
  p=subprocess.Popen(cmd,cwd=lib,env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
  try:
   for _ in range(600):
    time.sleep(1)
    if p.poll()!=None:raise RuntimeError('Local server stopped, inspect engine.log')
    try:
     if request('/health')['status']=='ok':break
    except OSError:continue
   else:raise TimeoutError()
   def generate(system,user,keys,seed,temp=.25,*,choices=None):
    schema=dict(type='object',properties={k:dict(type='string') for k in keys},required=keys,additionalProperties=False)
    for k,values in (choices or {}).items():
     schema['properties'][k]['enum']=list(values)
    body=dict(messages=[dict(role='system',content=system),dict(role='user',content=user)],chat_template_kwargs=dict(enable_thinking=False),response_format=dict(type='json_schema',json_schema=dict(name='reply',strict=True,schema=schema)),temperature=temp,seed=seed,max_tokens=1500)
    for attempt in range(3):
     try:
      answer=request('/v1/chat/completions',body)['choices'][0]['message']['content']
      x=json.loads(answer)
      if all(isinstance(x[k],str) and x[k].strip() for k in keys) and all(x[k] in values for k,values in (choices or {}).items()):return x
     except urllib.error.HTTPError as e:raise RuntimeError(e.read()[:360]) from e
     except (ValueError,TypeError,KeyError):pass
     body['seed']+=13
     body['temperature']=.15
    raise ValueError('Model failed schema')
   generate.request=request
   yield generate
  finally:
   if p.poll()==None:
    p.terminate()
    p.wait(timeout=30)
