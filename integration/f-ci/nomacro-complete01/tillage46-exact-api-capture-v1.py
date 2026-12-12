from pathlib import Path
import argparse,json,os,subprocess,urllib.request
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
p=argparse.ArgumentParser();p.add_argument('--endpoint',required=True);p.add_argument('--output',required=True);a=p.parse_args()
assert not (E/a.output).exists() and Path(a.output).name==a.output
c=subprocess.run(['git','credential','fill'],input=b'protocol=https\nhost=github.com\n\n',cwd=R,capture_output=True,check=True,env=dict(os.environ,GIT_TERMINAL_PROMPT='0'));token=dict(v.split('=',1) for v in c.stdout.decode().splitlines() if '=' in v)['password']
req=urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/'+a.endpoint,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','Accept-Encoding':'identity','User-Agent':'SWAP5-custody'})
with urllib.request.urlopen(req,timeout=60) as response:raw=response.read()
(E/a.output).write_bytes(raw);q=json.loads(raw)
if 'jobs' in q:
 for job in q['jobs']:print(job['id'],job['name'],job['status'],job['conclusion'],[(s['name'],s['status'],s['conclusion']) for s in job.get('steps',[]) if s['status']!='completed'],flush=True)
else:print({k:q.get(k) for k in ('id','head_sha','status','conclusion','run_attempt')},flush=True)
