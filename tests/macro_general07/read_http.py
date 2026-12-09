"""Independent original HTTP/source/native/ledger readback; zero compiler/model calls."""
import argparse,hashlib,importlib.util,io,json,math,os,struct,subprocess,sys,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_inventory_general07 import material_from_source_packet,read_inventory
from macro_material_general07 import verify_prepared_material
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--artifact',type=Path,required=True);p.add_argument('--sha256',required=True);p.add_argument('--source',required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert H(a.artifact.read_bytes())==a.sha256
z=zipfile.ZipFile(a.artifact);members={name:z.read(name)for name in z.namelist()if not name.endswith('/')};z.close()
def read(name):return members[name]
def record(name):return json.loads(read(name))
portable=record('PORTABLE.json');assert portable['complete']and portable['source_commit']==a.source and portable['optimization']==a.opt and all(c['returncode']==0 for c in portable['commands'])
ev='macro-general07-evidence/';build=f'macro-general07-{a.opt}/';mat=ev+f'material001-{a.opt}/';audit=ev+f'material-audit003-{a.opt}/';public=ev+f'public001-{a.opt}/';handoff=ev+f'handoff004-{a.opt}/'
r=record(mat+'RESULT.json');assert r['complete']and r['source_commit']==a.source and r['optimization']==a.opt
source_files={x['source']:x['source_sha256']for x in r['objects']}
assert len(r['objects'])==r['compiler_calls']==31
for row in r['objects']:
 c=row['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds']==20
assert r['link']['returncode']==0 and not r['link']['censored']and r['link']['seconds']<=20
for run in r['runs']:
 c=run['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=20
 assert ('MATERIAL_READY'in c['stdout'])==run['expected_accept']
 if not run['expected_accept']:assert'MATERIAL_REFUSED'in c['stdout']and mat+run['label']+'.normalized'not in members
for name,digest in r['files'].items():assert H(read(mat+name))==digest
assert H(read(build+'material001/material_probe'))==r['executable_sha256']
assert read(mat+'default-original.normalized')==read(mat+'explicit-transfer.normalized')
typed=verify_prepared_material(read(mat+'manufactured50702.bin'),record(mat+'manufactured50702.json'),r['manufactured']);assert(len(typed.dz_cm),typed.domains)==(5,2)
ar=record(audit+'RESULT.json');assert ar['complete']and ar['actual_initial_heads_moisture_and_entire_macro_payload_exact']and ar['source_bound_crc_correct_tamper_and_forged_digest_refused']
for c in ar['supplemental_refusals']:
 body=read(audit+c['label']+'.bin');assert H(body)==c['input_sha256']and zlib.crc32(body[:-4])==struct.unpack('<I',body[-4:])[0]and c['returncode']==0 and c['seconds']<=c['limit_seconds']==20 and'MATERIAL_REFUSED'in c['stdout']
spec=importlib.util.spec_from_file_location('raw',ROOT/'tests/macro_release06/data.py');raw=importlib.util.module_from_spec(spec);spec.loader.exec_module(raw);e=raw.Evidence()
with zipfile.ZipFile(io.BytesIO(e.read('evidence/ubuntu481-'+a.opt+'/artifact.zip')))as original:
 old=lambda name:original.read('macro-release06-evidence/public-run/'+name)
 initial=old('day-0001/native.bin-initial.bin');normalized=read(mat+'default-original.normalized');n,nd=struct.unpack_from('<2i',normalized);count=7+nd+5*nd*n+n
 assert(n,nd)==(112,5)and normalized[8+2*n*8:8+3*n*8]==initial[8*26:8*(26+n)]and normalized[8+3*n*8:8+4*n*8]==initial[8*(26+n):8*(26+2*n)]and normalized[-8*count:]==initial[8*(26+2*n):8*(26+2*n+count)]
 app=record(build+'public001/APPLICATION.json');b=app['build'];assert b['build_complete']and b['source_head']==app['host_source_head']==a.source and b['optimization']==a.opt
 oldmeta=json.loads(original.read(f'macro-release06-{a.opt}/build006/APPLICATION.json'));assert b['compiler_sha256']==oldmeta['build']['compiler_sha256'],'Compiler changed from actual full-period producer'
 assert [x for x in b['flags']if not x.startswith(('-I','-J'))]==[x for x in oldmeta['build']['flags']if not x.startswith(('-I','-J'))]
 for row in b['compile']:
  source_files[row['source']]=row['source_sha256'];c=row['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds'];assert c['limit_seconds']==(60 if Path(row['source']).stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20)
 source_files.update(app['host_sources']);assert H(read(build+'public001/native-build/project_window'))==b['executable_sha256']
 for name,digest in app['project']['native_input_files'].items():assert H(read(build+'public001/input/native-input/'+name))==digest
 assert record(public+'RESULT.json')['complete']
 assert read(public+'hot/day-0003/native.bin')==read(public+'cold/day-0003/native.bin')and read(public+'hot/daily.csv')==read(public+'cold/daily.csv')
 for day in(1,2,3):assert read(public+f'hot/day-{day:04d}/native.bin')==old(f'day-{day:04d}/native.bin')
 assert read(public+'hot/daily.csv').splitlines()==old('daily.csv').splitlines()[:4]
 for label in('hot','cold'):
  rr=record(public+label+'/RESULT.json');assert rr['accepted_day']==3 and all(c['returncode']==0 and not c['censored']and c['seconds']<=20 and c['limit_seconds']==20 for c in rr['day_routes'])
hr=record(handoff+'RESULT.json');assert hr['complete']and hr['source_commit']==a.source and hr['own_complete_native_cold_exact']and hr['all_accepted_component_and_total_balances_closed']
for c in hr['commands']:assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds']==20
assert H(read(build+'handoff004/handoff'))==hr['executable_sha256']
source_files['tests/macro_general07/dimensioned_handoff.f90']=hr['caller_source_sha256']
states={name:read_inventory(read(handoff+name),typed)for name in hr['states']}
assert states==hr['states']and read(handoff+'cold-initial.bin')==read(handoff+'hot-checkpoint.bin')and read(handoff+'cold-final.bin')==read(handoff+'hot-final.bin')
for c in hr['commands']:
 if c['label']not in('hot','cold'):continue
 lines=[line for line in c['stdout'].splitlines()if'DIMENSIONED_INTERVAL'in line];assert len(lines)==(2 if c['label']=='hot'else 1)
 for line in lines:
  v=list(map(float,line.split()[1:]));assert len(v)==8
  before='hot-initial.bin'if v[0]==0.0 else'hot-checkpoint.bin';after='hot-checkpoint.bin'if v[1]==.001 else'hot-final.bin'
  assert abs(states[before]['stock_cm']-sum(v[2:4]))<=1e-12 and abs(states[after]['stock_cm']-sum(v[4:6]))<=1e-12
  assert abs(math.fsum([states[after]['stock_cm'],-states[before]['stock_cm'],-v[6],v[7]]))<=1e-9
for name in ('app/hybrid_water/macro_inventory_general07.py','app/hybrid_water/macro_material_general07.py'):source_files[name]=H((ROOT/name).read_bytes())
names=list(source_files);batch=subprocess.check_output(['git','cat-file','--batch'],input=('\n'.join(a.source+':'+n for n in names)+'\n').encode(),cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'});cursor=0
for name in names:
 end=batch.index(b'\n',cursor);head=batch[cursor:end].decode().split();assert len(head)==3 and head[1]=='blob';size=int(head[2]);body=batch[end+1:end+1+size];cursor=end+2+size;assert H(body)==source_files[name],name
assert cursor==len(batch)
inventory=record(ev+'inventory/RESULT.json');assert inventory['complete']and inventory['all_existing_Andelst_inventory_fields_bit_exact']and inventory['Andelst_native4_daily_records']==dict.fromkeys(['Windows-O0','Ubuntu-O0','Windows-O2','Ubuntu-O2'],481)
report=dict(scope='Original HTTP fully reopened; actual immutable source/compiler/executables/input/native and independent balances reread. No compiler/model calls. No field or general-project admission.',source=a.source,optimization=a.opt,artifact_sha256=a.sha256,members_read=len(members),source_files_verified=len(source_files),complete=True,material_original_initial_state_exact=True,existing_public_three_day_and_own_cold_exact=True,original_full_producer_compiler_and_flags_unchanged=True,manufactured_native_states=states,source_bound_material_verified=True,negative_material_refusals=len(ar['supplemental_refusals']),compiler_calls=0,native_calls=0,field_qualified=False)
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='manufactured_native_states'}))
