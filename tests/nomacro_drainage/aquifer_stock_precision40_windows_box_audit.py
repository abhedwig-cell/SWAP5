"""Independent original hosted source/SDK/ledger/native/output audit; no model replay."""
from pathlib import Path,PurePosixPath
from contextlib import ExitStack
import argparse,fnmatch,hashlib,io,json,math,re,subprocess,sys,tarfile,zipfile
R=Path(__file__).resolve().parents[2]
from aquifer_exchange29_ledger import audit as ledger_audit
from original_output_files import compare as compare_output
from analytical_hydraulic_archives import Archive as SDKArchive
from frost_boundary_git_archive import GitArchiveSource
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM,EXPECTED_SHA

def audit(proof):
 SOURCE='fa0165a20a5a54e1b809e3f5602d4654821fd241'
 PREFIX=5
 POLICY='ria12-aquifer-stock-precision-and-committed-receipts-v2'
 SHA=lambda b:hashlib.sha256(b).hexdigest()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 tree={}
 for entry in git('ls-tree','-r','-z','--full-tree',SOURCE).split(b'\0'):
  if not entry:continue
  meta,path=entry.split(b'\t',1);mode,kind,oid=meta.split();assert kind==b'blob'
  tree[path.decode()]=oid.decode()
 def identity(path,raw,item=None):
  oid=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
  if oid!=tree[path]:
   assert b'\0' not in raw
   known_lf=raw.replace(b'\r\n',b'\n');assert hashlib.sha1(b'blob '+str(len(known_lf)).encode()+b'\0'+known_lf).hexdigest()==tree[path],path
  if item is not None:assert item['git_blob']==tree[path] and item['bytes']==len(raw) and item['sha256']==SHA(raw),path
 class OriginalZip:
  def __init__(self,stem):
   self.manifest=json.loads((proof/(stem+'.json')).read_bytes());b=(proof/(stem+'.zip')).read_bytes();assert SHA(b)==self.manifest['sha256']
   assert self.manifest['actual_source']==SOURCE
   self.z=zipfile.ZipFile(io.BytesIO(b));assert self.z.testzip() is None
   self.names=self.manifest['members'];assert set(self.names)==set(self.z.namelist()) and len(self.names)==len(self.z.namelist())
   for n,m in self.names.items():raw=self.z.read(n);assert len(raw)==m['bytes'] and SHA(raw)==m['sha256']
  def get(self,name):return self.z.read(name)
 class View:
  def __init__(self,z,path):self.z=z;self.path=path.rstrip('/')
  def __truediv__(self,name):return View(self.z,self.path+'/'+str(name))
  def read_bytes(self):return self.z.get(self.path)
  def read_text(self,encoding='utf8'):return self.read_bytes().decode(encoding)
  @property
  def name(self):return PurePosixPath(self.path).name
  @property
  def suffix(self):return PurePosixPath(self.path).suffix
  def glob(self,pattern):
   prefix=self.path+'/'
   return [View(self.z,n) for n in self.z.names if n.startswith(prefix) and '/' not in n[len(prefix):] and fnmatch.fnmatchcase(n[len(prefix):],pattern)]
 def stable(q):return {k:v for k,v in q.items() if k!='actual_controller_sha256'}
 def checkpoint(z,path,build,expected,binding=None,coupling=None):
  with zipfile.ZipFile(io.BytesIO(z.get(path))) as cp:
   assert cp.testzip() is None and set(cp.namelist())=={'macro.bin','result.end','checkpoint.json'}
   q=json.loads(cp.read('checkpoint.json'));assert q['binding']==(build['binding'] if binding is None else binding) and q['receipt']['committed'] is True
   assert q['receipt'].get('coupling')==coupling
   assert {k:v for k,v in q['receipt'].items() if k not in ['column','revision','coupling']}=={k:v for k,v in expected.items() if k not in ['column','revision']}
   for name,digest in q['files'].items():assert SHA(cp.read(name))==digest
   return {name:cp.read(name) for name in ['macro.bin','result.end']}

 z=OriginalZip('AQUIFER_STOCK_PRECISION40_V2_BOX_WINDOWS_HOST_RAW_V1');source_archive=OriginalZip('AQUIFER_STOCK_PRECISION40_V2_WINDOWS_HOST_RAW_V1');assert z.manifest['source_snapshot_archive_sha256']==source_archive.manifest['sha256'];captured={}
 for path,item in source_archive.manifest['source_members'].items():
  raw=source_archive.get('actual-source/'+path);identity(path,raw,item);captured[path]=raw
 prepared_raw=z.get('sdk/PREPARED.json');prepared=json.loads(prepared_raw);assert SHA(prepared_raw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
 provider_stem='AQUIFER_STOCK_PRECISION40_ORIGINAL_J_PROVIDER_DEPENDENCY_RAW_V1'
 provider_manifest=json.loads((proof/(provider_stem+'.json')).read_bytes())
 provider_bytes=(proof/(provider_stem+'.zip')).read_bytes();assert SHA(provider_bytes)==provider_manifest['sha256']
 provider=zipfile.ZipFile(io.BytesIO(provider_bytes));assert provider.testzip() is None
 assert provider.read('provider/PREPARED.json')==prepared_raw
 verified=json.loads(z.get('sdk/ACTUAL_ORIGINAL_PROVIDER_INVENTORY_VERIFIED.json'))
 for path,digest in prepared['provider_files'].items():
  raw=provider.read('provider/'+path);assert SHA(raw)==digest==verified[path]['sha256'] and len(raw)==verified[path]['bytes']
 results=[]
 for opt in ['O0','O2']:
  profile='observations/'+opt+'/host';full='observations/'+opt+'/full';native='observations/'+opt+'/native';pub='observations/'+opt+'/public';bp='build/'+opt+'/bundle/'
  first=json.loads(z.get(profile+'/RESULT.json'));fr=json.loads(z.get(full+'/RESULT.json'));build_raw=z.get(bp+'BUILD.json');build=json.loads(build_raw);b=build['identity']
  assert first['actual_source']==first['actual_binary_producer_source']==SOURCE and first['days']==5 and first['water_polish_policy']==POLICY
  assert fr['actual_binary_producer']==SOURCE and fr['actual_original_start_date']=='2002-01-01' and fr['actual_original_end_date']=='2004-12-31'
  assert first['actual_BUILD_sha256']==fr['actual_BUILD_sha256']==SHA(build_raw) and build['binding']['build']==b and build['binding']['inputs']==build['inputs']
  assert b['compiler_sha256']==prepared['toolchain']['gfortran']['sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
  assert build['project']['nodes']==34 and build['project']['water_tolerance']==1e-10 and b['water_polish_policy']==POLICY
  for flags in ['donor_flags','kernel_flags']:assert '-'+opt in b[flags] and all(x in b[flags] for x in ['-ffp-contract=off','-march=x86-64','-mtune=generic'])
  for name,digest in build['inputs'].items():assert SHA(z.get('inputs/box-release/'+name))==digest
  assert re.findall(rb'(?mi)^\s*SWMACRO\s*=\s*([^\s!]+)',z.get('inputs/box-release/swap.swp'))==[b'0']
  for key,folder in [('donor_objects','swap-obj'),('donor_modules','swap-obj'),('ttutil_modules','ttutil-obj')]:
   for name,digest in b[key].items():assert digest==prepared['provider_files']['build/'+folder+'/'+name]
  assert b['ttutil_library']==prepared['provider_files']['build/ttutil-obj/libttutil.a']
  for path,digest in b['kernel_sources']:assert SHA(captured[path])==digest
  for key,path in [('host','app/hybrid_water/daily_host.py'),('adapter','app/hybrid_water/donor_adapter.f90'),('driver','app/hybrid_water/main.f90')]:assert SHA(captured[path])==b[key]
  for name,digest in b['donor_generated'].items():assert SHA(z.get(bp+name))==digest
  for name,key in [('day_donor.exe','donor'),('day_kernel.exe','kernel')]:assert SHA(z.get(bp+name))==build['executable_sha256'][key]
  rows=[json.loads(line) for part in [z.get(profile+'/trajectory/daily.jsonl'),z.get(full+'/continuation/daily.jsonl')] for line in part.splitlines()];assert len(rows)==1096
  audited=ledger_audit(View(z,profile),View(z,full))
  for row in rows:
   old,new,flow=row['stock_start_cm'],row['stock_end_cm'],row['external_flux_cm'];ind=math.fsum([*flow[:7],*(-v for v in flow[7:]),*old,*(-v for v in new)]);kernel=math.fsum(new)-math.fsum(old)-(math.fsum(flow[:7])-math.fsum(flow[7:]))
   assert ind==row['independent_residual_cm'] and kernel==row['kernel_residual_cm']
  windows=[]
  for owner,trajectory,controls in [(profile,profile+'/trajectory',first['cold']),(full,full+'/continuation',fr['cold'])]:
   for control in controls:
    start,end=control['start'],control['end'];cold=owner+('/own-' if owner==profile else '/cold-')+str(start)
    actual=[json.loads(line) for line in z.get(cold+'/daily.jsonl').splitlines()];expected=rows[start:end]
    assert [{k:v for k,v in r.items() if k not in ['column','revision']} for r in actual]==[{k:v for k,v in r.items() if k not in ['column','revision']} for r in expected]
    assert checkpoint(z,cold+'/accepted-column-1-day-'+str(end)+'.zip',build,rows[end-1])==checkpoint(z,trajectory+'/accepted-column-1-day-'+str(end)+'.zip',build,rows[end-1])
    report=compare_output(View(z,trajectory+'/original'),View(z,cold+'/original'),b['original_output'],start,end,build['project']['start_date']);assert report==control['exact_user_output'];windows.append([start,end])
  n=json.loads(z.get(native+'/RESULT.json'));assert n['actual_binary_producer']==SOURCE and n['actual_compiled_native_refusals']==65 and n['actual_native_own_positives']==2 and n['actual_BUILD_sha256']==SHA(build_raw)
  for folder,records in [('aq',n['refusals']+n['input_refusals']),('ria',n['actual_RIA_control_result']['refusals'])]:
   for attack in records:
    name=attack['attack'];err=z.get(native+'/'+folder+'/'+name+'/donor.stderr');assert attack['returncode'] not in [0,100] and err and b'HYBRID_READY' not in z.get(native+'/'+folder+'/'+name+'/donor.stdout')
    assert SHA(err)==attack.get('actual_stderr_sha256',attack.get('stderr_sha256'))
    if attack.get('mutant_sha256'):assert SHA(z.get(native+'/'+folder+'/'+name+'/origin/macro.bin'))==attack['mutant_sha256']
  assert n['genuine_own_positive']['returncode']==100 and not z.get(native+'/aq/own-positive/donor.stderr') and b'HYBRID_READY' in z.get(native+'/aq/own-positive/donor.stdout')
  q=json.loads(z.get(pub+'/RESULT.json'));assert q['actual_binary_producer_source']==SOURCE and q['status']=='ACTUAL_RIA12_DISCARD_REPLAY_ACCEPT_AND_RECOVERED_FOLLOWING_DAY_PASS'
  origin=q['origin_day'];expected_paths=['external/trial-1/accepted-column-1-day-'+str(origin+1)+'.zip','external/trial-2/accepted-column-1-day-'+str(origin+1)+'.zip','external/accepted-column-1-day-'+str(origin+1)+'.zip','recovered/trial-1/accepted-column-1-day-'+str(origin+2)+'.zip'];assert [v['path'] for v in q['complete_public_native_endpoints']]==expected_paths
  external_binding={**build['binding'],'external_daily':dict(version=1,source_sha256=SHA(captured['app/hybrid_water/daily_coupling.py']),coupling_id='original-output',forcing='original-project')}
  for endpoint in q['complete_public_native_endpoints']:
   day=endpoint['day'];committed_public=endpoint['path']==expected_paths[2];binding=external_binding if committed_public else build['binding'];epoch=b['original_output']['original_output_epoch']
   coupling=dict(id='original-output',revision=1,origin_revision=0,origin_sha256=SHA(z.get(profile+'/trajectory/accepted-column-1-day-'+str(origin)+'.zip')),origin_day=origin,window_day1900=[epoch+origin,epoch+origin+1],forcing='original-project') if committed_public else None
   assert checkpoint(z,pub+'/'+endpoint['path'],build,rows[day-1],binding,coupling)==checkpoint(z,profile+'/trajectory/accepted-column-1-day-'+str(day)+'.zip',build,rows[day-1])
  assert len(windows)==7
  results.append(dict(optimization=opt,actual_source=SOURCE,actual_primary_days=1096,actual_cold_windows=windows,actual_native_refusals=65,actual_public_native_endpoints=4,independent_complete_ledgers=audited))
 q=dict(status='TWO_ORIGINAL_WINDOWS_V2_FULL_CONTEXTS_SOURCE_SDK_COMPILED_ARTIFACT_COLD_NATIVE_PUBLIC_AND_INDEPENDENT_LEDGERS_PASS',actual_source=SOURCE,contexts=results,actual_raw_archive_sha256=z.manifest['sha256'],actual_independent_reader_sha256=SHA(Path(__file__).read_bytes()),source_raw_Git_and_known_EOL_identities_separate=True,earlier_Windows_V1_failure_roles_preserved=True,model_executions=0,compiler_executions=0,global_scientific_equivalence='NOT_QUALIFIED')
 return q
