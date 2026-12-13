import argparse,hashlib,io,json,os,pathlib,subprocess,urllib.request,urllib.error,zipfile
W=pathlib.Path(__file__).parent;R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
p=argparse.ArgumentParser();p.add_argument('--run',type=int,required=True);p.add_argument('--head',required=True);p.add_argument('--expect',choices=['success','failure'],required=True);a=p.parse_args()
out=W.parent/'science110-native-original-http-v1'/(str(a.run)+'-ubuntu-terminal-cut');out.mkdir();H=lambda b:hashlib.sha256(b).hexdigest()
q=subprocess.run(['git','credential','fill'],cwd=R,input=b'protocol=https\nhost=github.com\n\n',capture_output=True,check=True,env={**os.environ,'GIT_TERMINAL_PROMPT':'0'},timeout=30)
token=dict(line.split('=',1) for line in q.stdout.decode().splitlines() if '=' in line)['password'];assert token
headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'SWAP5-science110-original-native-custody'}
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
opener=urllib.request.build_opener(NoRedirect())
def api(endpoint):
 with opener.open(urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5'+endpoint,headers=headers),timeout=45) as response:raw=response.read()
 (out/(endpoint.strip('/').replace('/','_').replace('?','_')+'.json')).write_bytes(raw);return json.loads(raw)
run=api('/actions/runs/'+str(a.run));assert run['head_sha']==a.head and run['event']=='push' and run['head_branch']=='codex/nomacro-science110-warm-private-profiles' and run['status'] in ['in_progress','completed']
jobs=api('/actions/runs/'+str(a.run)+'/jobs?per_page=100');assert jobs['total_count']==len(jobs['jobs'])==2 and all(j['head_sha']==a.head for j in jobs['jobs'])
ubuntu=[j for j in jobs['jobs'] if 'ubuntu-latest' in j['name']];assert len(ubuntu)==1 and ubuntu[0]['status']=='completed' and ubuntu[0]['conclusion']=='failure'
artifacts=api('/actions/runs/'+str(a.run)+'/artifacts?per_page=100');assert artifacts['total_count']==len(artifacts['artifacts']);rows=[]
for v in artifacts['artifacts']:
 ar=api('/actions/artifacts/'+str(v['id']));assert ar==v and not ar['expired'] and ar['workflow_run']['head_sha']==a.head and ar['workflow_run']['id']==a.run
 try:opener.open(urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/actions/artifacts/'+str(ar['id'])+'/zip',headers=headers),timeout=45)
 except urllib.error.HTTPError as e:assert e.code==302;url=e.headers['Location'];assert url.startswith('https://')
 else:raise AssertionError('Expected signed redirect')
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SWAP5-science110-native-custody'}),timeout=60) as response:body=response.read()
 except Exception as e:raise RuntimeError('Private artifact request failed: '+type(e).__name__) from None
 assert len(body)==ar['size_in_bytes'] and 'sha256:'+H(body)==ar['digest'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 index={n:dict(bytes=len(z.read(n)),sha256=H(z.read(n))) for n in z.namelist() if not n.endswith('/')};(out/(str(ar['id'])+'.zip')).write_bytes(body);(out/(str(ar['id'])+'-MEMBERS.json')).write_text(json.dumps(index,indent=2)+'\n');rows.append(dict(artifact=ar['id'],name=ar['name'],bytes=len(body),sha256=H(body),members=len(index),original_role=a.expect))
record=dict(status='ORIGINAL_NATIVE110_ACTUAL_RUN_JOBS_ARTIFACT_CUSTODY_COMPLETE',run=a.run,actual_source=a.head,actual_conclusion=run['conclusion'],actual_run_status=run['status'],cut_role='ORIGINAL_UBUNTU_FAILURE_TERMINAL_OTHER_HOST_MAY_BE_ACTIVE',jobs=[{k:j[k] for k in ['id','name','head_sha','conclusion','runner_name','labels']} for j in jobs['jobs']],original_HTTPs=rows,all_actual_original_API_and_member_bytes_read=True,scientific_qualification_from_job_status_alone=False,model_executions=0,compiler_executions=0)
(out/'ORIGINAL_HTTP_CUSTODY110.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
