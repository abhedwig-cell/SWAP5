"""Actual immutable Windows/Ubuntu project proof and exact source byte custody."""
import hashlib,io,json,os,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'));sys.path.insert(0,str(ROOT/'tests/macro_project08'))
from qualify import original
from read_case import inspect
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='2f702539363265bb1dc9d69b82de3c75c3edda79';ARCHIVE='integration/macro-project08/RAW_001.zip';DIGEST='f28533508e51a2c76f1c6e792c72f18feba6db629e7e2018e15437ea25b61d71';SCI='6a18a372a76116c16d9675372d75d9cc9e15cd20'


def load():
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':
  env.pop('GIT_NO_LAZY_FETCH',None);q=subprocess.run(['git','cat-file','-e',DATA+'^{commit}'],cwd=ROOT,env={**env,'GIT_NO_LAZY_FETCH':'1'},capture_output=True)
  if q.returncode:subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',DATA],cwd=ROOT,env=env,check=True,capture_output=True,timeout=60)
 else:env['GIT_NO_LAZY_FETCH']='1'
 body=subprocess.check_output(['git','cat-file','blob',DATA+':'+ARCHIVE],cwd=ROOT,env=env);assert H(body)==DIGEST
 bodies={};paths={};sources={}
 with zipfile.ZipFile(io.BytesIO(body))as z:
  manifest=json.loads(z.read('manifest.json'));assert manifest['CI_source']==SCI and manifest['CI_run']==48311028995
  for row in manifest['files']+manifest['source_bytes']:
   digest=row['sha256']
   if digest not in bodies:
    raw=z.read(row['member']);assert H(raw)==digest and len(raw)==row['bytes'];bodies[digest]=raw
  for row in manifest['files']:paths[row['path']]=row
  for row in manifest['source_bytes']:sources[(row['path'],row['sha256'])]=bodies[row['sha256']]
 return manifest,bodies,paths,sources


def Git_bodies(ref,names):
 names=list(names);env={**os.environ,'GIT_NO_LAZY_FETCH':'1'};batch=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(ref+':'+n for n in names)+'\n').encode(),cwd=ROOT,env=env);cursor=0;result={}
 for name in names:
  end=batch.index(b'\n',cursor);head=batch[cursor:end].decode().split();assert len(head)==3 and head[1]=='blob';size=int(head[2]);result[name]=batch[end+1:end+1+size];cursor=end+2+size
 assert cursor==len(batch);return result


def verify(output):
 output.mkdir(parents=True,exist_ok=False);manifest,bodies,paths,sources=load();read=lambda name:bodies[paths[name]['sha256']];results=[];prior=original()
 run=json.loads(read('evidence/CI_FINAL_RUN.json'));assert run['id']==48311028995 and run['head_sha']==SCI and run['conclusion']=='success'
 jobs=json.loads(read('evidence/CI_FINAL_JOBS.json'));assert len(jobs['jobs'])==2 and all(j['conclusion']=='success'for j in jobs['jobs'])
 artifacts=json.loads(read('evidence/CI_FINAL_ARTIFACTS.json'));assert{a['id']for a in artifacts}=={16289450571,16290935016}
 for host in('Windows','Ubuntu'):
  for opt in('O0','O2'):
   if host=='Windows':
    aliases={'project-evidence/':'evidence/qualification006-'+opt+'/','project-build/':'builds/'+opt+'/build006/','default-evidence/':'evidence/default001-'+opt+'/','default-build/':'builds/'+opt+'/default001/'}
    def case_read(name):
     for prefix,target in aliases.items():
      if name.startswith(prefix):return read(target+name[len(prefix):])
     raise KeyError(name)
    def check(hashes):
     current=Git_bodies('HEAD',hashes);eol=0
     for name,digest in hashes.items():
      actual=sources[(name,digest)];assert H(actual)==digest;assert actual.replace(b'\r\n',b'\n')==current[name].replace(b'\r\n',b'\n'),('Changed actual compiled/host dependency',name);eol+=actual!=current[name]
     return dict(actual_original_compiler_host_hashes_exact=True,source_files_verified=len(hashes),explicit_CRLF_LF_differences_from_current_Git=eol,actual_byte_images_retained_in=DATA)
   else:
    raw=read('evidence/ubuntu-'+opt+'/artifact.zip');expected=next(a for a in artifacts if a['name'].endswith(opt));assert H(raw)==expected['digest'].split(':',1)[1]
    with zipfile.ZipFile(io.BytesIO(raw))as z:members={n:z.read(n)for n in z.namelist()if not n.endswith('/')}
    case_read=members.__getitem__
    def check(hashes):
     actual=Git_bodies(SCI,hashes);current=Git_bodies('HEAD',hashes)
     for name,digest in hashes.items():assert H(actual[name])==digest and actual[name]==current[name],('Changed actual original portable source',name)
     return dict(actual_source=SCI,source_files_verified=len(hashes),all_original_and_current_Git_source_hashes_exact=True,all_original_HTTP_members_read=len(members),artifact_sha256=H(raw))
   result=inspect(case_read,output/(host+'-'+opt),host,opt,prior,check)
   if host=='Ubuntu':assert result['project_producer']==result['default_producer']==SCI
   results.append(result)
 for host in('Windows','Ubuntu'):
  pair=[r for r in results if r['host']==host];assert pair[0]['states']==pair[1]['states']
 return dict(scope='Source-bound normalized prescribed-water project only, explicit inactive roots and hydrostatic initial state. No arbitrary legacy converter or field qualification. Actual original source/compiler/executable/native/history and negative proof reread without replay.',data_commit=DATA,archive=ARCHIVE,archive_sha256=DIGEST,original_raw_roles=len(manifest['files']),actual_source_byte_roles=len(manifest['source_bytes']),unique_retained_bodies=len(bodies),actual_HTTP_artifacts=[16289450571,16290935016],Windows_O0_O2_complete_native_exact=True,Ubuntu_O0_O2_complete_native_exact=True,own_cold_complete_native_and_cumulative_history_exact=True,existing_default_original_day_exact=True,contexts=[{k:v for k,v in r.items()if k!='states'}for r in results],complete=True,native_calls=0,compiler_calls=0,field_qualified=False,automatic_legacy_project_converter=False)
