"""Read exact retained Windows/Ubuntu input, executable, source and water proof."""
import hashlib,io,json,os,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'));sys.path.insert(0,str(ROOT/'tests/macro_crop09'))
from read_case import inspect
from macro_project import prepare_project
from macro_v5_mapping import ENVELOPE
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='0f33fc864bba6e7ead625ad5ca92651121376a24';ARCHIVE='integration/macro-crop09/RAW_002.zip';DIGEST='871c8182020fa1c765ea0bb186eaae72ebdaa723fc1ee5a60cc13bc8621d94a4';SCI='0f684ae1f206c97640c4bbf05b1330eaffee0df2'

def git(*args,body=None):
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*args],input=body,cwd=ROOT,env=env)
def Git_bodies(ref,names):
 names=list(names);data=git('cat-file','--batch',body=('\n'.join(ref+':'+n for n in names)+'\n').encode());at=0;result={}
 for n in names:
  end=data.index(b'\n',at);header=data[at:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);result[n]=data[end+1:end+1+size];at=end+size+2
 assert at==len(data);return result

def load():
 if os.environ.get('GITHUB_ACTIONS')=='true':
  q=subprocess.run(['git','cat-file','-e',DATA+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True)
  if q.returncode:git('fetch','--filter=blob:none','--depth=1','origin',DATA)
 raw=git('cat-file','blob',DATA+':'+ARCHIVE);assert H(raw)==DIGEST;bodies={}
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  m=json.loads(z.read('manifest.json'));assert m['SCI_source']==SCI and m['SCI_run']==48353567573;base=m['base_archive'];prior=git('cat-file','blob',base['commit']+':'+base['path']);assert H(prior)==base['sha256']
  with zipfile.ZipFile(io.BytesIO(prior))as old:
   original=json.loads(old.read('manifest.json'))
   for r in original['files']+original['source_bytes']:
    if r['sha256']not in bodies:
     body=old.read(r['member']);assert H(body)==r['sha256']and len(body)==r['bytes'];bodies[r['sha256']]=body
  for r in m['files']+m['source_bytes']:
   h=r['sha256']
   if h not in bodies:
    body=z.read(r['member']);assert H(body)==h and len(body)==r['bytes'];bodies[h]=body
   assert len(bodies[h])==r['bytes']
 return m,bodies,{r['path']:r for r in m['files']},{(r['path'],r['sha256']):bodies[r['sha256']]for r in m['source_bytes']}

def verify(out):
 out.mkdir(parents=True,exist_ok=False);m,bodies,paths,sources=load();read=lambda n:bodies[paths[n]['sha256']];receipt=json.loads(read('evidence/CI_CURRENT_RECEIPT.json'));assert receipt['run']['id']==48353567573 and receipt['run']['head_sha']==SCI and receipt['run']['conclusion']=='success'
 assert len(receipt['jobs']['jobs'])==2 and all(j['conclusion']=='success'for j in receipt['jobs']['jobs'])
 artifacts=receipt['artifacts']['artifacts'];assert{a['id']for a in artifacts}=={16309925551,16309890422}
 # Independently regenerate the original constructor inputs from retained source.
 original=out/'original';original.mkdir();envelope=json.loads(ENVELOPE.read_text())
 for name,digest in envelope['original_inputs'].items():
  body=read('fixture/original/'+name);assert H(body)==digest;p=original/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
 reference=out/'reference';prepare_project(original,reference)
 for p in (reference/'native-input').rglob('*.bin'):assert p.read_bytes()==read('fixture/reference/native-input/'+p.name)
 contexts=[]
 for host in ('Windows','Ubuntu'):
  for opt in ('O0','O2'):
   if host=='Windows':
    def case_read(n):
     if n.startswith('crop-build/bundle/source/'):return read('fixture/'+n[len('crop-build/bundle/source/'):])
     climate={'sources/weather.dat':'weather','sources/rain1.dat':'rain1','sources/rain2.dat':'rain2'}
     packet=n.removeprefix('crop-build/bundle/')
     if n.startswith('crop-build/bundle/')and packet in climate:
      doc=json.loads(read('fixture/project.json'));return read('fixture/'+doc['inputs'][climate[packet]]['path'])
     for prefix,target in [('crop-evidence/','evidence/qualification006-'+opt+'/'),('crop-build/','builds/'+opt+'/build006/')]:
      if n.startswith(prefix):return read(target+n[len(prefix):])
     raise KeyError(n)
    def check(hashes):
     current=Git_bodies('HEAD',hashes);eol=0
     for name,digest in hashes.items():
      actual=sources[(name,digest)];assert H(actual)==digest and actual.replace(b'\r\n',b'\n')==current[name].replace(b'\r\n',b'\n'),('Changed actual compiler/host source',name);eol+=actual!=current[name]
     return dict(actual_byte_images_retained_in=DATA,all_original_compiler_host_hashes_verified=True,count=len(hashes),explicit_EOL_differences=eol)
    result=inspect(case_read,out/(host+'-'+opt),host,opt,check)
   else:
    raw=read('evidence/ubuntu-current-'+opt+'/artifact.zip');expected=next(a for a in artifacts if a['name'].endswith(opt));assert H(raw)==expected['digest'].split(':',1)[1]
    with zipfile.ZipFile(io.BytesIO(raw))as z:
     members={n:z.read(n)for n in z.namelist()if not n.endswith('/')};case_read=members.__getitem__
     for p in(reference/'native-input').rglob('*.bin'):assert p.read_bytes()==case_read('crop-evidence/source-project/reference/native-input/'+p.name)
     def check(hashes):
      actual=Git_bodies(SCI,hashes);current=Git_bodies('HEAD',hashes)
      for name,digest in hashes.items():assert H(actual[name])==digest and actual[name]==current[name]and sources[(name,digest)]==actual[name],('Changed actual portable source',name)
      return dict(actual_source=SCI,all_original_Git_compiler_host_hashes_verified=True,all_current_Git_sources_literal=True,count=len(hashes),all_HTTP_members_read=len(members),HTTP_artifact_sha256=H(raw))
     result=inspect(case_read,out/(host+'-'+opt),host,opt,check)
     assert result['producer']==SCI
   contexts.append(result)
 assert all(r['complete']for r in contexts)and len({r['native_sha256']for r in contexts})==1 and len({r['material_sha256']for r in contexts})==1
 return dict(scope=m['scope'],data_commit=DATA,archive=ARCHIVE,archive_sha256=DIGEST,original_raw_roles=len(m['files']),actual_source_byte_roles=len(m['source_bytes']),unique_retained_bodies=len(bodies),actual_HTTP_artifacts=[a['id']for a in artifacts],contexts=contexts,all_four_complete_native_images_exact=True,all_four_own_restart_histories_exact=True,all_four_actual_root_uptake_positive=True,maximum_component_residual_cm=max(r['maximum_component_residual_cm']for r in contexts),maximum_native_seconds=max(v['seconds']for r in contexts for v in r['routes']),native_limit_seconds=20,physics_changes=False,budget_changes=False,complete=True,full_seasonal_crop_mapping=False,second_authentic_field_qualified=False,native_calls=0,compiler_calls=0)
