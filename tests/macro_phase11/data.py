"""Read exact retained first-phase scientific source and original raw bytes."""
import hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
from read_case import inspect
from preserve import git_bodies
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def load():
 custody=json.loads((ROOT/'integration/macro-phase11/RAW_CUSTODY.json').read_text());ref=custody['commit'];env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':
  q=subprocess.run(['git','cat-file','-e',ref+'^{commit}'],cwd=ROOT,env={**env,'GIT_NO_LAZY_FETCH':'1'},capture_output=True)
  if q.returncode:
   env.pop('GIT_NO_LAZY_FETCH',None);subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',ref],cwd=ROOT,env=env,capture_output=True,check=True,timeout=60)
 else:env['GIT_NO_LAZY_FETCH']='1'
 raw=subprocess.check_output(['git','cat-file','blob',ref+':'+custody['path']],cwd=ROOT,env=env);assert H(raw)==custody['sha256']
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  m=json.loads(z.read('manifest.json'));bodies={}
  for row in m['files']+m['source_bytes']:
   b=z.read(row['member']);assert H(b)==row['sha256']and len(b)==row['bytes'];bodies[row['sha256']]=b
 return custody,m,bodies
def verify(output):
 output.mkdir(parents=True,exist_ok=False);custody,m,bodies=load();paths={r['path']:r for r in m['files']};read=lambda n:bodies[paths[n]['sha256']];actual={(r['path'],r['sha256']):bodies[r['sha256']]for r in m['source_bytes']};current=git_bodies('HEAD',{n for n,h in actual});eol=set()
 def check(rows):
  for n,h in rows.items():
   b=actual[(n,h)];assert H(b)==h and b.replace(b'\r\n',b'\n')==current[n].replace(b'\r\n',b'\n'),('Changed original compiled/host dependency',n)
   if b!=current[n]:eol.add((n,h))
 receipt=json.loads(read('evidence/CI_RECEIPT.json'));assert receipt['run']['id']==48536699739 and receipt['run']['head_sha']=='40bba7010ca7f539feb88a8764d1e4546cb335f4'and receipt['run']['conclusion']=='success';assert len(receipt['jobs']['jobs'])==2 and all(j['conclusion']=='success'for j in receipt['jobs']['jobs'])
 contexts=[]
 for host in('Windows','Ubuntu'):
  for opt in('O0','O2'):
   if host=='Windows':
    def case_read(n):return read('evidence/'+m['windows_cases'][opt]+'/'+n[9:])if n.startswith('evidence/')else read('builds/'+opt+'/'+m['windows_bundles'][opt]+'/'+n[6:])if n.startswith('build/')else read('evidence/source-project/reference/native-input/'+n[10:])
    r=inspect(case_read,opt,output/(host+'-'+opt),check)
   else:
    raw=read('evidence/ubuntu-'+opt+'/artifact.zip');a=next(a for a in receipt['artifacts']['artifacts']if a['name']=='macro-phase11-'+opt);assert H(raw)==a['digest'].split(':')[1]
    with zipfile.ZipFile(io.BytesIO(raw))as z:
     case_read=lambda n:z.read(n.replace('evidence/','phase-evidence/',1)if n.startswith('evidence/')else n.replace('build/','phase-build/bundle/',1)if n.startswith('build/')else n.replace('reference/','phase-evidence/source-project/reference/native-input/',1))
     r=inspect(case_read,opt,output/(host+'-'+opt),check)
    assert r['producer']==receipt['run']['head_sha']
   contexts.append(dict(host=host,**r))
 assert len({r['native_sha256']for r in contexts})==len({r['boundary_sha256']for r in contexts})==1
 return dict(data_commit=custody['commit'],archive_sha256=custody['sha256'],raw_roles=len(m['files']),actual_source_roles=len(m['source_bytes']),unique_bodies=len(bodies),explicit_source_EOL_images=len(eol),contexts=contexts,four_host_optimization_native_images_exact=True,all_own_restarts_exact=True,maximum_native_seconds=max(t['seconds']for r in contexts for t in r['routes']),maximum_component_residual_cm=max(r['maximum_component_residual_cm']for r in contexts),physics_changes=False,budget_changes=False,field_qualified=False,seasonal_qualified=False,native_calls=0,compiler_calls=0,complete=True)
