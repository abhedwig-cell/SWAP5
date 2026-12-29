"""Read exact retained source, original HTTP ZIPs and physical receipts only."""
import hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
from read_case import inspect
from preserve import git_bodies
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def load():
 custody=json.loads((ROOT/'integration/macro-zero10/RAW_CUSTODY.json').read_text());ref=custody['commit']
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':
  q=subprocess.run(['git','cat-file','-e',ref+'^{commit}'],cwd=ROOT,env={**env,'GIT_NO_LAZY_FETCH':'1'},capture_output=True)
  if q.returncode:
   env.pop('GIT_NO_LAZY_FETCH',None);subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',ref],cwd=ROOT,env=env,capture_output=True,check=True,timeout=60)
 else:env['GIT_NO_LAZY_FETCH']='1'
 raw=subprocess.check_output(['git','cat-file','blob',ref+':'+custody['path']],cwd=ROOT,env=env);assert H(raw)==custody['sha256']
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  manifest=json.loads(z.read('manifest.json'));bodies={}
  for row in manifest['files']+manifest['source_bytes']:
   body=z.read(row['member']);assert H(body)==row['sha256']and len(body)==row['bytes'];bodies[row['sha256']]=body
 return custody,manifest,bodies
def verify(output):
 output.mkdir(parents=True,exist_ok=False);custody,m,bodies=load();paths={r['path']:r for r in m['files']};read=lambda n:bodies[paths[n]['sha256']]
 actual={(r['path'],r['sha256']):bodies[r['sha256']]for r in m['source_bytes']};names={n for n,h in actual};current=git_bodies('HEAD',names);eol=set()
 def check(rows):
  for name,h in rows.items():
   body=actual[(name,h)];assert H(body)==h and body.replace(b'\r\n',b'\n')==current[name].replace(b'\r\n',b'\n'),('Changed current production dependency',name)
   if body!=current[name]:eol.add((name,h))
 receipt=json.loads(read('evidence/CI_RECEIPT.json'));assert receipt['run']['id']==48514986882 and receipt['run']['head_sha']=='66171678fbd6e5f900a282b2180ad0d555a2f957'and receipt['run']['conclusion']=='success'
 jobs=receipt['jobs']['jobs'];assert len(jobs)==2 and all(j['conclusion']=='success'for j in jobs)
 contexts=[]
 for host in ('Windows','Ubuntu'):
  for opt in ('O0','O2'):
   if host=='Windows':
    def case_read(n):return read('evidence/local001-'+opt+'/'+n[9:])if n.startswith('evidence/')else read('builds/'+opt+'/'+n[6:])
    result=inspect(case_read,opt,output/(host+'-'+opt),check)
   else:
    raw=read('evidence/ubuntu-current-'+opt+'/artifact.zip');a=next(a for a in receipt['artifacts']['artifacts']if a['name']=='macro-zero10-'+opt);assert H(raw)==a['digest'].split(':')[1]
    with zipfile.ZipFile(io.BytesIO(raw))as z:
     case_read=lambda n:z.read(n.replace('evidence/','zero-evidence/',1)if n.startswith('evidence/')else n.replace('build/','zero-build/',1))
     result=inspect(case_read,opt,output/(host+'-'+opt),check)
    assert result['producer']==receipt['run']['head_sha']
   contexts.append(dict(host=host,**result))
 assert all([c['native_sha256']for c in r['contexts']]==[c['native_sha256']for c in contexts[0]['contexts']]for r in contexts)
 # Exact retained failure has its original precompile role, never a successful science result.
 failed=json.loads(read('evidence/failed-ubuntu001/API.json'));assert all(j['conclusion']=='failure'for j in failed['jobs']['jobs'])
 for a in json.loads(read('evidence/failed-ubuntu001/ARTIFACTS.json')):
  body=read('evidence/failed-ubuntu001/'+a['name']+'.zip');assert H(body)==a['digest'].split(':')[1]
 return dict(data_commit=custody['commit'],archive_sha256=custody['sha256'],raw_roles=len(m['files']),actual_source_roles=len(m['source_bytes']),unique_bodies=len(bodies),explicit_source_EOL_images=len(eol),contexts=contexts,four_host_optimization_native_images_exact=True,all_own_restarts_exact=True,maximum_native_seconds=max(t['seconds']for r in contexts for t in r['routes']),maximum_component_residual_cm=max(c['maximum_component_residual_cm']for r in contexts for c in r['contexts']),physics_changes=False,budget_changes=False,field_qualified=False,seasonal_qualified=False,native_calls=0,compiler_calls=0,complete=True)
