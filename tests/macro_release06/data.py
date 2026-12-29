"""Read immutable original macro proof; no compiler or model execution."""
import hashlib,io,json,math,os,struct,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='bf901fc5eda19f0364548f78ca49e7c591915748'
ARCHIVES={'PREDECESSORS_RAW_001.zip':'d1e950d1a58730cf5d1559f6d4dedada110dfd202cbbd9a219021836496d18a0','FULL_RAW_002.zip':'b375663cbb3eb3332fa39fa569bcea1aad1822651452b2c48090a0b35c6770b0'}
SCI='e62ea7b3381ec4c909bfc4fa0271e1b418df35b3'
class Evidence:
 def __init__(self):
  self.paths={};self.bodies={};self.manifests=[];env=dict(os.environ)
  if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
  else:env['GIT_NO_LAZY_FETCH']='1'
  if env.get('GITHUB_ACTIONS')=='true':
   probe=subprocess.run(['git','cat-file','-e',DATA+'^{commit}'],cwd=ROOT,env={**env,'GIT_NO_LAZY_FETCH':'1'},capture_output=True)
   if probe.returncode!=0:subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',DATA],cwd=ROOT,env=env,check=True,capture_output=True,timeout=60)
  for name,digest in ARCHIVES.items():
   body=subprocess.check_output(['git','cat-file','blob',DATA+':integration/macro-release06/'+name],cwd=ROOT,env=env);assert H(body)==digest
   with zipfile.ZipFile(io.BytesIO(body))as z:
    manifest=json.loads(z.read('manifest.json'));self.manifests.append(manifest)
    for row in manifest['files']:
     digest=row['sha256']
     if digest not in self.bodies:
      raw=z.read(row['member']);assert len(raw)==row['bytes']and H(raw)==digest;self.bodies[digest]=raw
     assert len(self.bodies[digest])==row['bytes']
     if row['path']in self.paths:assert self.paths[row['path']]['sha256']==digest
     self.paths[row['path']]=row
 def read(self,name):return self.bodies[self.paths[name]['sha256']]
 def json(self,name):return json.loads(self.read(name))
 def stage(self,prefix,out):
  out.mkdir(parents=True,exist_ok=False);count=0
  for name in self.paths:
   if name.startswith(prefix+'/'):
    relative=Path(name[len(prefix)+1:]);assert not relative.is_absolute()and '..'not in relative.parts
    target=out/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(self.read(name));count+=1
  assert count,prefix
def verify(output):
 e=Evidence();output.mkdir(parents=True,exist_ok=False);commands=[]
 def reader(label,args):
  argv=[sys.executable,'-B',*map(str,args)];q=subprocess.run(argv,cwd=ROOT,capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);commands.append(dict(argv=argv,returncode=q.returncode));assert q.returncode==0,(label,q.stderr.decode(errors='replace')[-2500:])
 frozen=output/'frozen';e.stage('frozen-runtime006',frozen);windows=[];portable=[]
 for opt in['O0','O2']:
  bundle=output/('B'+opt);run=output/('W'+opt);prefix=output/('P'+opt)
  e.stage('builds/'+opt+'/build006',bundle);e.stage('evidence/'+opt+'-full006',run);e.stage('evidence/'+opt+'-initial006',prefix)
  target=output/('windows-'+opt+'.json');reader('windows-'+opt,[ROOT/'tests/macro_release06/audit_public_period.py','--bundle',bundle,'--run',run,'--prefix',prefix,'--source',frozen,'--observed-executable',bundle/'native-build/project_window.exe','--output',target]);windows.append(json.loads(target.read_text()))
  raw=e.read('evidence/ubuntu481-'+opt+'/artifact.zip');custody=e.json('evidence/ubuntu481-'+opt+'/HTTP_CUSTODY.json');assert H(raw)==custody['sha256'];archive=output/('HTTP-'+opt+'.zip');archive.write_bytes(raw);unpacked=output/('U'+opt);unpacked.mkdir()
  with zipfile.ZipFile(io.BytesIO(raw))as z:
   for name in z.namelist():
    if name.endswith('/'):continue
    relative=Path(name);assert not relative.is_absolute()and '..'not in relative.parts;path=unpacked/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(z.read(name))
  target=output/('ubuntu-'+opt+'.json');reader('ubuntu-'+opt,[ROOT/'tests/macro_release06/audit_portable_http.py','--artifact',archive,'--unpacked',unpacked,'--source',SCI,'--opt',opt,'--expected-sha256',custody['sha256'],'--output',target]);portable.append(json.loads(target.read_text()))
 assert windows[0]['native_days']==windows[1]['native_days']and portable[0]['native_days']==portable[1]['native_days']
 sys.path.insert(0,str(ROOT/'app/hybrid_water'));from native_inventory import read_native
 wmaterial=e.read('builds/O2/build006/input/native-input/material.bin');umat=(output/'UO2/macro-release06-O2/build006/input/native-input/material.bin').read_bytes();assert wmaterial==umat
 max_head=0.0;max_stock=0.0;cross_exact=0
 for day in range(1,482):
  w=e.read(f'evidence/O2-'+('initial006'if day<=3 else'full006')+f'/day-{day:04d}/native.bin');u=(output/f'UO2/macro-release06-evidence/public-run/day-{day:04d}/native.bin').read_bytes();cross_exact+=w==u
  ws=read_native(w,wmaterial);us=read_native(u,umat);assert ws['clock']==us['clock']and ws['revision']==us['revision'];assert w[:24*8]==u[:24*8]
  wh=struct.unpack_from('<112d',w,26*8);uh=struct.unpack_from('<112d',u,26*8);max_head=max(max_head,max(abs(x-y)for x,y in zip(wh,uh)));max_stock=max(max_stock,max(abs(x-y)for x,y in zip(ws['stocks_cm'],us['stocks_cm'])))
 comparison=e.json('evidence/UBUNTU_O2_WINDOWS_RAW_COMPARISON.json');assert max_head==comparison['maximum_head_difference_cm'][0]and max_stock==comparison['maximum_component_stock_difference_cm'][0]
 for opt in['O0','O2']:
  for before,after,label in[(232,233,'bare233'),(365,366,'year366'),(480,481,'final481')]:
   cold='evidence/'+opt+'-cold-'+label+'-006';hot='evidence/'+opt+'-full006';assert e.read(cold+f'/day-{after:04d}/native.bin')==e.read(hot+f'/day-{after:04d}/native.bin')
   assert e.read(cold+'/daily.csv').splitlines()==e.read(hot+'/daily.csv').splitlines()[:after+1]
  for day in[1,2,3]:assert e.read(f'evidence/{opt}-initial006/day-{day:04d}/native.bin')==e.read(f'evidence/{opt}-initial011/day-{day:04d}/native.bin')
  assert e.read(f'evidence/{opt}-initial011/day-0003/native.bin')==e.read(f'evidence/{opt}-cold011/day-0003/native.bin')
 assert e.json('evidence/DUAL_HOST_FULL_GATE.json')['complete']and e.json('evidence/CURRENT011_PUBLIC_COMPATIBILITY.json')['complete']
 api=e.json('evidence/CI_FULL_QUALIFICATION_API.json');run,jobs,artifacts=[json.loads(r['content'])for r in api['responses']];assert run['id']==48105525519 and run['head_sha']==SCI and run['conclusion']=='success'
 assert len(jobs['jobs'])==2 and all(j['conclusion']=='success'for j in jobs['jobs'])
 assert {r['id']for r in artifacts['artifacts']}=={16191178051,16189197163}
 return dict(data_commit=DATA,actual_Git_archives=ARCHIVES,all_original_paths_verified=sum(len(m['files'])for m in e.manifests),unique_raw_bodies_verified=len(e.bodies),windows_full481_O0_O2_native_exact=True,ubuntu_full481_O0_O2_native_exact=True,own_cold_and_complete_output_exact=True,all_four_whole_component_and_total_balances_closed=True,original_HTTP_source_and_interfaces_independently_read=True,cross_host_not_bitwise_native=cross_exact!=481,cross_host_exact_native_days=cross_exact,cross_host_maximum_head_difference_cm=max_head,cross_host_maximum_component_stock_difference_cm=max_stock,independent_configuration_is_not_second_field_data=True,compiler_compilations=0,model_calls=0,reader_commands=commands,complete=True)
