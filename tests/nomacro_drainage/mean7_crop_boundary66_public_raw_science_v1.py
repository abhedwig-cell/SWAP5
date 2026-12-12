"""Independent retained66 public/native envelopes, original roles and source-typed crop fields."""
from pathlib import Path as RealPath
import hashlib,io,json,math,re,struct,zipfile
from coefficient55_checkpoint_science import native_records
H=lambda b:hashlib.sha256(b).hexdigest()

def independent_slots(end,source,witness,identity):
 calls=re.findall(r'call\s+my_rw(?:s(?:dou|int)|adou)\s*\(unit_ini,\s*rw,\s*s_(pot|act)%(\w+)',source.decode('cp1252'),re.I)
 expected=['wrt','wst','wlv','wso','dwrt','dwst','dwlv','laiexp','lai','ilv','sla','lvage','lv']
 assert [(owner.lower(),field.lower()) for owner,field in calls]==[(owner,field) for owner in ('pot','act') for field in expected]
 records=native_records(end);wrt,lai=struct.unpack('<2d',witness[-16:]);assert wrt>0 and lai>0
 def shape(i):
  if i<0 or i+13>=len(records) or [len(v) for v in records[i:i+10]]!=[8]*9+[4]:return False
  count=struct.unpack('<i',records[i+9])[0]
  return 0<count<=10000 and [len(v) for v in records[i+10:i+13]]==[8*count]*3
 candidates=[i for i in range(len(records)-13) if shape(i) and shape(i-13) and len(records[i+13])==4 and records[i]==struct.pack('<d',wrt) and records[i+8]==struct.pack('<d',lai)]
 assert candidates==[identity['actual_state_first_record']]
 for name,delta in [('WRT',0),('LAI',8)]:assert sum(8+len(v) for v in records[:candidates[0]+delta])+4==identity['field_payload_offsets'][name]

def coherent(files,original):
 m=json.loads(files['checkpoint.json']);old=json.loads(original['checkpoint.json']);assert m['binding']==old['binding'] and m['receipt']==old['receipt']
 for n,pin in m['files'].items():assert H(files[n])==pin
 for k,v in old.items():
  if k!='files':assert m[k]==v
 return m

def observe(a,actual_B_index,original_control_reports):
 class VPath:
  def __init__(self,path):self.path=str(path).replace('\\','/')
  def __truediv__(self,path):return VPath(self.path.rstrip('/')+'/'+str(path))
  def __str__(self):return self.path
  @property
  def parent(self):return VPath(self.path.rsplit('/',1)[0])
  def read_bytes(self):return a.get(a.absolute(self.path))
  def exists(self):
   try:return a.absolute(self.path) in a.names
   except AssertionError:return False
 Path=VPath;J=lambda path:json.loads(Path(path).read_bytes());lookup={v['name']:v for v in actual_B_index['actual_contexts']};contexts=[]
 for report in original_control_reports:
  for item in report['contexts']:
   assert item['actual_model_producer']==lookup[item['name']]['actual_model_producer'] and item['actual_BUILD_sha256']==lookup[item['name']]['actual_BUILD_sha256'];contexts.append(dict(lookup[item['name']],observations=item['observations']))
 assert len(contexts)==len({v['name'] for v in contexts})==10;campaign=dict(contexts=contexts)
 def leaf(i,kind):
  record=contexts[i]['observations'][kind];path=Path(record['original_result']);assert H(path.read_bytes())==record['sha256'];return path.parent,J(path)
 def zfiles(path):
  with zipfile.ZipFile(io.BytesIO(Path(path).read_bytes())) as z:return {n:z.read(n) for n in z.namelist()}
 counts=dict(public_endpoints=0,public_one_day_trials=0,footer_compiled_refusals=0,footer_public_early_refusals=0,crop_nonfinite_refusals=0,hydraulic_refusals=0,numeric_temperature_refusals=0,analytic_derived_cache_controls=0,genuine_native_initializations=0)
 records=[]
 for i,item in enumerate(campaign['contexts']):
  build=Path(item['build']);profile=Path(item['profile']);meta=J(build/'BUILD.json');br=(build/'BUILD.json').read_bytes();prior=J(profile/'RESULT.json');assert H(br)==item['actual_BUILD_sha256']==prior['actual_BUILD_sha256'] and prior['actual_source']==item['actual_model_producer']
  source=zfiles(profile/'trajectory/accepted-column-1-day-2.zip');rows={}
  p,q=leaf(i,'public');assert q['actual_model_producer']==item['actual_model_producer'] and q['actual_BUILD_sha256']==H(br) and q['public_endpoints']==8 and q['one_day_physical_trials']==4 and q['physical_Fortran_compiler_executions']==0 and q['full_qualified_periods_reexecuted']==0
  assert all(q[k] for k in ['discard_no_state_advance','replay_exact','disk_recovery_following_day_exact','complete_native_endpoint_exact'])
  endpoint=zfiles(q['actual_public_checkpoint']);warm=zfiles(profile/'trajectory/accepted-column-1-day-4.zip');assert all(endpoint[n]==warm[n] for n in ['macro.bin','result.end']);counts['public_endpoints']+=8;counts['public_one_day_trials']+=4;rows['public']=dict(original_result=str(p/'RESULT.json'),sha256=H((p/'RESULT.json').read_bytes()),actual_observer=q['actual_observer'],complete_native_endpoint_rechecked=True)
  p,q=leaf(i,'temperature');assert q['physical_model_days']==q['compiler_executions']==0 and len(q['controls'])==2
  expected=(Path(item['native_witness'])/'day-2/original/native-theta-dz-temperature-witness.bin').read_bytes()
  for c in q['controls']:
   d=p/c['role'];out=(d/'native.stdout').read_bytes();err=(d/'native.stderr').read_bytes();assert H(out)==c['stdout_sha256'] and H(err)==c['stderr_sha256'] and b'HYBRID_DAY_RETURN' not in out
   result=d/'original/native-theta-dz-temperature-witness.bin'
   if c['role']=='genuine':assert c['returncode']==100 and b'HYBRID_READY' in out and result.read_bytes()==expected;counts['genuine_native_initializations']+=1
   elif q['temperature_route']=='numerical':assert not c['READY'] and not result.exists() and b'Nonfinite original mean7 thermal state before readiness' in err;counts['numeric_temperature_refusals']+=1
   else:assert c['returncode']==100 and c['READY'] and result.read_bytes()==expected and c['observed_role']=='ANALYTICAL_DERIVED_CACHE_RECOMPUTED_EXACT_FINITE_STATE';counts['analytic_derived_cache_controls']+=1
  rows['temperature']=dict(original_result=str(p/'RESULT.json'),sha256=H((p/'RESULT.json').read_bytes()))
  if 'footer' in item['observations']:
   p,q=leaf(i,'footer');assert q['compiled_refusals']==q['public_early_refusals']==29 and q['genuine_compiled_controls']==2 and q['Fortran_compiler_executions']==q['physical_model_days']==0 and len(q['controls'])==31
   for c in q['controls']:
    d=Path(c.get('original_role_root',str(p/c['role'])));out=(d/'donor.stdout').read_bytes();err=(d/'donor.stderr').read_bytes();assert b'HYBRID_DAY_RETURN' not in out and (b'HYBRID_READY' in out)==c['ready']
    if c['role'].startswith('genuine'):assert c['returncode']==100 and (d/'origin/macro.bin').read_bytes()==source['macro.bin'];counts['genuine_native_initializations']+=1
    else:
     files=zfiles(d/'coherent-manifest-forgery.zip');coherent(files,source);assert files['result.end']==source['result.end'] and H(files['macro.bin'])==c['native_sha256'] and (d/'origin/macro.bin').read_bytes()==files['macro.bin'] and not c['ready'] and c['returncode']!=0 and c['python_structural_refusal'] and c['public_constructor_refusal'] and c['public_model_process_attempts']==[];counts['footer_compiled_refusals']+=1;counts['footer_public_early_refusals']+=1
   rows['footer']=dict(original_result=str(p/'RESULT.json'),sha256=H((p/'RESULT.json').read_bytes()))
  if 'crop' in item['observations']:
   p,q=leaf(i,'crop');assert q['physical_model_days']==q['compiler_executions']==0 and len(q['controls'])==4
   identity=q['actual_native_field_identity'];actual_source=(build/'swapoutput.f90').read_bytes();assert H(actual_source)==identity['actual_swapoutput_source_sha256']==meta['identity']['donor_generated']['swapoutput.f90'];assert identity['actual_state_first_record']==identity['potential_state_first_record']+13;independent_slots(source['result.end'],actual_source,(Path(item['native_witness'])/'day-2/original/native-crop-root-temperature-witness.bin').read_bytes(),identity)
   for c in q['controls']:
    d=p/c['role'];files=zfiles(d/'actual-consumer-envelope.zip');coherent(files,source);out=(d/'consumer.stdout').read_bytes();err=(d/'consumer.stderr').read_bytes();assert H(out)==c['stdout_sha256'] and H(err)==c['stderr_sha256'] and b'HYBRID_DAY_RETURN' not in out and files['macro.bin']==source['macro.bin']
    if c['role'].startswith('genuine'):assert c['READY'] and c['returncode']==100 and files['result.end']==source['result.end'];counts['genuine_native_initializations']+=1
    else:
     at=identity['field_payload_offsets']['WRT' if c['role']=='NaN-WOFOST-WRT' else 'LAI'];assert files['result.end']==source['result.end'][:at]+struct.pack('<d',math.nan)+source['result.end'][at+8:];assert not c['READY'] and c['returncode']!=0 and b'Nonfinite mean7 crop63 WOFOST state' in err;counts['crop_nonfinite_refusals']+=1
   rows['crop']=dict(original_result=str(p/'RESULT.json'),sha256=H((p/'RESULT.json').read_bytes()),source_typed_actual_state_payload_proved=True)
  if 'hydraulic' in item['observations']:
   p,q=leaf(i,'hydraulic');assert q['model_days']==q['compiler_executions']==0 and len(q['controls'])==7
   for c in q['controls']:
    d=p/c['role'];files=zfiles(d/'coherent-envelope.zip');coherent(files,source);out=(d/'native.stdout').read_bytes();err=(d/'native.stderr').read_bytes();assert H(out)==c['stdout_sha256'] and H(err)==c['stderr_sha256'] and b'HYBRID_DAY_RETURN' not in out and files['result.end']==source['result.end']
    if c['role'].startswith('genuine'):assert c['READY'] and c['returncode']==100 and files['macro.bin']==source['macro.bin'];counts['genuine_native_initializations']+=1
    else:assert not c['READY'] and c['returncode']!=0 and b'groundwater' in err.lower() and files['macro.bin']!=source['macro.bin'];counts['hydraulic_refusals']+=1
   rows['hydraulic']=dict(original_result=str(p/'RESULT.json'),sha256=H((p/'RESULT.json').read_bytes()))
  records.append(dict(name=item['name'],actual_model_producer=item['actual_model_producer'],actual_BUILD_sha256=H(br),observations=rows))
 assert counts==dict(public_endpoints=80,public_one_day_trials=40,footer_compiled_refusals=174,footer_public_early_refusals=174,crop_nonfinite_refusals=10,hydraulic_refusals=25,numeric_temperature_refusals=6,analytic_derived_cache_controls=4,genuine_native_initializations=42),counts
 return dict(status='INDEPENDENT_RETAINED66_TEN_PUBLIC_NATIVE_ENVELOPES_SOURCE_TYPED_CROP_AND_ORIGINAL_OBSERVER_ROLES_PASS',actual_independent_reader_sha256=H(RealPath(__file__).read_bytes()),counts=counts,contexts=records,original_SOURCE_BUILD_or_observer_identity_rewritten=False,model_or_compiler_executions_this_independent_read=0,whole_qualified_primary_periods_reexecuted=0,canonical_admission=False)
