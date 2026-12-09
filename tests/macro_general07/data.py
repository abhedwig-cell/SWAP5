"""Read actual immutable general07 proof; original producers/negative roles unchanged."""
import hashlib,io,json,os,struct,subprocess,sys,zipfile,importlib.util,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_inventory_general07 import material_from_source_packet,read_inventory
from macro_material_general07 import verify_prepared_material
DATA='23f92caa195d2a036d990985b228c20650a84842'
ARCHIVE='integration/macro-general07/RAW_001.zip'
DIGEST='ce8bf590e7ef7df4b764b7c244aff081567a04f8658006b692bcf3ff12674f4c'
SCI='e010e7c596453a39be8f05ba52cdac6662846a9a'
SOURCE_DATA='b629a1633a7591ccf9c37cc89c41de9de5a670fb'
SOURCE_ARCHIVE='integration/macro-general07/SOURCE_BYTES_003.zip'
SOURCE_DIGEST='6dfadf1d3f181a322d88d58adc2ce4c51cfbbaafcafbb3bf3cfb4b565c47f5f9'
H=lambda b:hashlib.sha256(b).hexdigest()


def compiled_sources(source_hashes):
 env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}
 if os.environ.get('GITHUB_ACTIONS')=='true':
  q=subprocess.run(['git','cat-file','-e',SOURCE_DATA+'^{commit}'],cwd=ROOT,env=env,capture_output=True)
  if q.returncode:
   fetch_env=dict(os.environ);fetch_env.pop('GIT_NO_LAZY_FETCH',None)
   subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',SOURCE_DATA],cwd=ROOT,env=fetch_env,check=True,capture_output=True,timeout=60)
  # Isolated Actions clones fetch this one immutable capsule blob on demand.
  # Local shared object stores retain the no-lazy-fetch restriction.
  env.pop('GIT_NO_LAZY_FETCH',None)
 raw=subprocess.check_output(['git','cat-file','blob',SOURCE_DATA+':'+SOURCE_ARCHIVE],cwd=ROOT,env=env);assert H(raw)==SOURCE_DIGEST
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  manifest=json.loads(z.read('manifest.json'));assert manifest['raw_data']==DATA
  exact={}
  for row in manifest['files']:
   body=z.read(row['member']);assert H(body)==row['sha256']and len(body)==row['bytes']
   key=(row['path'],row['sha256']);assert key not in exact or exact[key]==body;exact[key]=body
 names=list(source_hashes);batch=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join('HEAD:'+n for n in names)+'\n').encode(),cwd=ROOT,env=env);cursor=0;line_endings=0
 for name in names:
  end=batch.index(b'\n',cursor);head=batch[cursor:end].decode().split();assert len(head)==3 and head[1]=='blob';size=int(head[2]);body=batch[end+1:end+1+size];cursor=end+2+size
  original=exact[(name,source_hashes[name])]
  assert original.replace(b'\r\n',b'\n')==body.replace(b'\r\n',b'\n'),('Changed actual compiled source dependency',name)
  line_endings+=original!=body
 assert cursor==len(batch)
 return dict(data_commit=SOURCE_DATA,archive=SOURCE_ARCHIVE,archive_sha256=SOURCE_DIGEST,all_original_source_roles_read=len(manifest['files']),actual_compiler_input_hashes_exact=True,explicit_CRLF_LF_differences_from_current_Git=line_endings,all_source_content_otherwise_literal=True)


def load():
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':
  env.pop('GIT_NO_LAZY_FETCH',None)
  q=subprocess.run(['git','cat-file','-e',DATA+'^{commit}'],cwd=ROOT,env={**env,'GIT_NO_LAZY_FETCH':'1'},capture_output=True)
  if q.returncode:subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',DATA],cwd=ROOT,env=env,check=True,capture_output=True,timeout=60)
 else:env['GIT_NO_LAZY_FETCH']='1'
 body=subprocess.check_output(['git','cat-file','blob',DATA+':'+ARCHIVE],cwd=ROOT,env=env);assert H(body)==DIGEST
 bodies={};paths={}
 with zipfile.ZipFile(io.BytesIO(body))as z:
  manifest=json.loads(z.read('manifest.json'))
  for row in manifest['files']:
   digest=row['sha256']
   if digest not in bodies:
    raw=z.read(row['member']);assert H(raw)==digest and len(raw)==row['bytes'];bodies[digest]=raw
   assert len(bodies[digest])==row['bytes']
   paths[row['path']]=row
 return manifest,bodies,paths


def verify(output):
 output.mkdir(parents=True,exist_ok=False);manifest,bodies,paths=load()
 read=lambda name:bodies[paths[name]['sha256']]
 record=lambda name:json.loads(read(name))
 spec=importlib.util.spec_from_file_location('original_raw',ROOT/'tests/macro_release06/data.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old);original=old.Evidence()
 source_hashes={};results=[];windows={}
 for opt,public_label in [('O0','public001'),('O2','public002')]:
  base='evidence/material001-'+opt+'/';m=record(base+'RESULT.json');assert m['complete']and m['optimization']==opt
  for row in m['objects']:
   source_hashes[row['source']]=row['source_sha256'];c=row['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=20
  for c in m['runs']:assert c['command']['returncode']==0 and not c['command']['censored']and c['command']['seconds']<=20
  for name,digest in m['files'].items():assert H(read(base+name))==digest
  assert H(read('builds/'+opt+'/material001/material_probe.exe'))==m['executable_sha256']
  normalized=read(base+'default-original.normalized');assert normalized==read(base+'explicit-transfer.normalized')
  initial=original.read('evidence/'+opt+'-initial006/day-0001/native.bin-initial.bin');n,nd=struct.unpack_from('<2i',normalized);count=7+nd+5*nd*n+n
  assert(n,nd)==(112,5)and normalized[8+2*n*8:8+3*n*8]==initial[8*26:8*(26+n)]and normalized[8+3*n*8:8+4*n*8]==initial[8*(26+n):8*(26+2*n)]and normalized[-8*count:]==initial[8*(26+2*n):8*(26+2*n+count)]
  material=verify_prepared_material(read(base+'manufactured50702.bin'),record(base+'manufactured50702.json'),m['manufactured'])
  hp='evidence/handoff004-'+opt+'/';h=record(hp+'RESULT.json');assert h['complete']and h['own_complete_native_cold_exact']and h['all_accepted_component_and_total_balances_closed']
  for c in h['commands']:assert c['returncode']==0 and not c['censored']and c['seconds']<=20
  assert H(read('builds/'+opt+'/handoff004/handoff.exe'))==h['executable_sha256']
  source_hashes['tests/macro_general07/dimensioned_handoff.f90']=h['caller_source_sha256']
  states={name:read_inventory(read(hp+name),material)for name in h['states']};assert states==h['states'];windows[opt]=states
  assert read(hp+'cold-initial.bin')==read(hp+'hot-checkpoint.bin')and read(hp+'cold-final.bin')==read(hp+'hot-final.bin')
  for c in h['commands']:
   if c['label']not in('hot','cold'):continue
   for line in c['stdout'].splitlines():
    if'DIMENSIONED_INTERVAL'not in line:continue
    v=list(map(float,line.split()[1:]));assert len(v)==8
    before='hot-initial.bin'if v[0]==0.0 else'hot-checkpoint.bin';after='hot-checkpoint.bin'if v[1]==.001 else'hot-final.bin'
    assert abs(math.fsum([states[after]['stock_cm'],-states[before]['stock_cm'],-v[6],v[7]]))<=1e-9
  pp='evidence/'+public_label+'-'+opt+'/';pr=record(pp+'RESULT.json');assert pr['complete']and pr['original_first_three_native_and_history_exact']and pr['own_cold_native_and_complete_history_exact']
  appbase='builds/'+opt+'/'+public_label+'/';app=record(appbase+'APPLICATION.json');b=app['build'];assert b['build_complete']
  assert b['compiler_sha256']==original.json('builds/'+opt+'/build006/native-build/BUILD.json')['compiler_sha256']
  assert H(read(appbase+'native-build/project_window.exe'))==b['executable_sha256']
  for row in b['compile']:
   source_hashes[row['source']]=row['source_sha256'];c=row['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds'];assert c['limit_seconds']==(60 if Path(row['source']).stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20)
  for name,digest in app['project']['native_input_files'].items():assert H(read(appbase+'input/native-input/'+name))==digest
  for day in(1,2,3):assert read(pp+f'hot/day-{day:04d}/native.bin')==original.read('evidence/'+opt+f'-initial006/day-{day:04d}/native.bin')
  assert read(pp+'hot/day-0003/native.bin')==read(pp+'cold/day-0003/native.bin')and read(pp+'hot/daily.csv')==read(pp+'cold/daily.csv')
  assert read(pp+'hot/daily.csv').splitlines()==original.read('evidence/'+opt+'-initial006/daily.csv').splitlines()[:4]
  for mode in('hot','cold'):
   rr=record(pp+mode+'/RESULT.json');assert rr['accepted_day']==3 and all(c['returncode']==0 and not c['censored']and c['seconds']<=20 for c in rr['day_routes'])
  refusal='evidence/handoff002-'+opt+'/';rr=record(refusal+'RESULT.json');assert not rr['complete']and rr['refusal_observation_complete']and rr['rollback_native_exact']
  assert read(refusal+'hot-initial.bin')==read(refusal+'hot-refused.bin')
 assert windows['O0']==windows['O2']
 source_custody=compiled_sources(source_hashes)
 api=record('evidence/CI_RUN.json');assert api['id']==48291609634 and api['head_sha']==SCI and api['conclusion']=='success'
 jobs=record('evidence/CI_JOBS.json');assert len(jobs['jobs'])==2 and all(j['conclusion']=='success'for j in jobs['jobs'])
 artifacts=record('evidence/CI_ARTIFACTS.json');assert{a['id']for a in artifacts['artifacts']}=={16278656105,16278851126}
 for opt in('O0','O2'):
  raw=read('evidence/ubuntu-'+opt+'/artifact.zip');prior=record('evidence/ubuntu-'+opt+'/INDEPENDENT_AUDIT.json');assert prior['complete']and H(raw)==prior['artifact_sha256']
  target=output/('HTTP-'+opt+'.zip');target.write_bytes(raw);out=output/('ubuntu-'+opt+'.json')
  argv=[sys.executable,'-B',str(ROOT/'tests/macro_general07/read_http.py'),'--artifact',str(target),'--sha256',H(raw),'--source',SCI,'--opt',opt,'--output',str(out)]
  q=subprocess.run(argv,cwd=ROOT,capture_output=True,timeout=60);(output/(opt+'.stdout')).write_bytes(q.stdout);(output/(opt+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,q.stderr.decode(errors='replace')[-2500:];results.append(json.loads(out.read_text()))
 assert results[0]['manufactured_native_states']==results[1]['manufactured_native_states']
 return dict(scope='Actual immutable original Windows/Ubuntu material/inventory/public-preservation/short-handoff proof and all negative roles reread. No compiler/model calls; no generic project or field admission.',data_commit=DATA,archive=ARCHIVE,archive_sha256=DIGEST,source_custody=source_custody,original_roles=len(manifest['files']),unique_raw_bodies=len(bodies),compiled_source_dependencies_verified=len(source_hashes),actual_HTTP_artifacts_read=[16278656105,16278851126],Windows_O0_O2_manufactured_native_exact=True,Ubuntu_O0_O2_manufactured_native_exact=True,own_cold_complete_native_exact=True,original_default_material_and_public_native_history_preserved=True,incomplete_input_native_rollback_exact=True,all_producer_ids_and_negative_roles_preserved=True,native_calls=0,compiler_calls=0,complete=True,field_qualified=False,general_public_project_ready=False)
