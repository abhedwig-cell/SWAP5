"""Preserve coefficient57 official success/censor APIs and original HTTP job logs."""
from pathlib import Path
import concurrent.futures,hashlib,json,os,re,subprocess,urllib.request,urllib.error
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');SOURCE='97cdbddb4b02ee0c11f51ac7aca8ea4cd87cd70f';RUN=47335841793;H=lambda b:hashlib.sha256(b).hexdigest()
credential=subprocess.run(['git','credential','fill'],input=b'protocol=https\nhost=github.com\n\n',cwd=R,capture_output=True,check=True,env=dict(os.environ,GIT_TERMINAL_PROMPT='0'));token=dict(v.split('=',1) for v in credential.stdout.decode().splitlines() if '=' in v)['password']
headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','Accept-Encoding':'identity','User-Agent':'SWAP5-custody'}
def get(endpoint,role):
 with urllib.request.urlopen(urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/'+endpoint,headers=headers),timeout=90) as response:raw=response.read()
 p=E/('COEFFICIENT57_NEAREST_RECOVERY_PORTABLE_TERMINAL_'+role+'_ORIGINAL_API_V1.json');assert not p.exists();p.write_bytes(raw);return json.loads(raw)
run=get('actions/runs/'+str(RUN),'RUN');assert run['head_sha']==SOURCE and run['status']=='completed'
jobs=get('actions/runs/'+str(RUN)+'/jobs?filter=all&per_page=100','JOBS');assert jobs['total_count']==len(jobs['jobs'])==2
artifacts=get('actions/runs/'+str(RUN)+'/artifacts?per_page=100','ARTIFACTS');assert artifacts['total_count']==2
assert {j['name'] for j in jobs['jobs']}=={'recover (O2)','recover (O0)'} and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs['jobs'])
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def capture(job):
 req=urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/actions/jobs/'+str(job['id'])+'/logs',headers=headers)
 try:response=urllib.request.build_opener(NoRedirect()).open(req,timeout=90)
 except urllib.error.HTTPError as error:
  assert error.code in (301,302,303,307,308);location=error.headers['Location'];assert location.startswith('https://')
  response=urllib.request.urlopen(urllib.request.Request(location,headers={'Accept-Encoding':'identity','User-Agent':'SWAP5-custody'}),timeout=120)
 with response:raw=response.read();assert response.status==200
 assert SOURCE.encode() in raw
 p=E/('COEFFICIENT57_NEAREST_RECOVERY_PORTABLE_JOB_'+str(job['id'])+'_ORIGINAL_HTTP_V1.log')
 with p.open('xb') as f:f.write(raw)
 if job['conclusion']=='cancelled':assert b'The operation was canceled' in raw
 meta=dict(file=p.name,job_id=job['id'],run_id=RUN,actual_workflow_source=SOURCE,job_name=job['name'],conclusion=job['conclusion'],bytes=len(raw),sha256=H(raw),original_HTTP_log_bytes_claimed=True,authorization_not_forwarded_to_signed_blob=True,decoded_text_normalized=False)
 p.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n');print('ORIGINAL_SUCCESS_OR_CENSOR_HTTP_LOG_PRESERVED',job['name'],job['conclusion'],len(raw),H(raw),flush=True);return meta
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:records=list(pool.map(capture,jobs['jobs']))
proof=dict(status='ORIGINAL_NEAREST57_OBSERVER_RECOVERY_TERMINAL_APIS_AND_HTTP_LOGS_PRESERVED',actual_workflow_source=SOURCE,original_run=RUN,original_run_conclusion=run['conclusion'],jobs=records,success_and_censor_roles_not_reclassified=True,source_BUILD_and_original_log_bytes_rewritten=False)
(E/'COEFFICIENT57_NEAREST_RECOVERY_PORTABLE_TERMINAL_ORIGINAL_HTTP_CUSTODY_V1.json').write_text(json.dumps(proof,indent=2)+'\n')
