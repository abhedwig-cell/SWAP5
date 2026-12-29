"""Pure actual-byte public/34-node rollback readers; no models or compilers."""
import copy,json,pathlib,struct
from tests.nomacro_science71.git_bytes import H,blobs,git
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_science106.ledger import audit,CONTROLS
from tests.nomacro_science108.application import activity,native
from tests.nomacro_science108.driver_source import render as driver
from tests.nomacro_science107.callback import PUBLIC
from app.soil_energy24 import original_project as literal
from app.soil_energy108 import original_project as selected
from app.soil_energy105.private_source import render as B1
from app.soil_energy107.bridge_source import render as bridge
R=pathlib.Path(__file__).resolve().parents[2]

def same(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'))==json.dumps(b,sort_keys=True,separators=(',',':'))
def logical_native(reader,path,day,binding):
 import io,zipfile
 raw=reader(path+'/accepted-column-1-day-'+str(day)+'.zip')
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None;q=json.loads(z.read('checkpoint.json'));files={n:z.read(n) for n in literal.host.CHECKPOINT_FILES};assert q['binding']==binding and q['receipt']['committed'] and q['receipt']['day']==day and q['files']=={n:H(b) for n,b in files.items()};return files

def binding(reader,build,case_reader):
 reports={}
 for route in ['literal','selected']:
  prefix=build+'/'+route;raw=reader(prefix+'/BUILD.json');meta=json.loads(raw);source=meta['actual_source'];expected={**meta['sources'],**meta['runtime_sources']};old=blobs(source,tuple(expected))
  for p,sha in expected.items():
   b=old[p].replace(b'\r\n',b'\n');assert sha in [H(old[p]),H(b),H(b.replace(b'\n',b'\r\n'))] and (R/p).read_bytes().replace(b'\r\n',b'\n')==b,p
  for key,name in [('donor_sha256','energy24-donor'),('kernel_sha256','day_kernel')]:
   suffix='.exe' if meta['parent_BUILD']['identity']['target'].startswith('x86_64-w64') else '';assert H(reader(prefix+'/'+name+suffix))==meta[key]
  for name,sha in meta['parent_BUILD']['binding']['inputs'].items():assert H(case_reader(name))==sha
  assert json.loads(reader(build+'/parent-build/parent/BUILD.json'))==meta['parent_BUILD'] and H(reader(build+'/parent-build/parent/BUILD.json'))==meta['parent_BUILD_sha256']
  if route=='selected':
   p=meta['private_B1_rollback'];assert not p['original_archive_or_provider_modified'] and p['physical_equations_parameters_or_acceptance_limits_changed'] is False
   for name,key in [('private_b1_temperature.f90','derived_B1_source_sha256'),('private_b1_temperature.o','derived_B1_object_sha256'),('mod_soiltemperature.mod','derived_B1_module_sha256'),('energy24_temperature.f90','selected_bridge_source_sha256'),('energy24_temperature.o','bridge_object_sha256')]:assert H(reader(prefix+'/'+name))==p[key]
   assert reader(prefix+'/private_b1_temperature.f90')==B1()[0] and reader(prefix+'/energy24_temperature.f90')==bridge()[0] and meta['selected_public_function_inverses']==selected.functions()['source_inverses']
  reports[route]=dict(actual_source=source,compiler_sha256=meta['compiler_sha256'],optimization=meta['optimization'],BUILD_sha256=H(raw),generated_and_runtime_actual_bytes_rechecked=True)
 return reports

def public(reader,prefix):
 raw=reader(prefix+'/CURRENT108.json');q=json.loads(raw);assert q['status']=='CURRENT_PUBLIC108_LITERAL_PRESERVATION_FULL_DECLARED_PREFIX_ENERGY_LIQUID_DIAGNOSTIC_AND_OWN_NATIVE_COLD_PASS' and q['logical_model_calls']==4 and q['actual_model_child_processes']==8 and q['compiler_executions']==0;reports={};refused=inactive=prefixes=0
 for route,v in q['routes'].items():
  full=logical_native(reader,prefix+'/'+route+'/full',3,v['binding']);cold=logical_native(reader,prefix+'/'+route+'/cold',3,v['binding']);assert full==cold
  fork=logical_native(reader,prefix+'/'+route+'/full',2,v['binding']);assert fork['macro.bin'].startswith(b'S5FW2401');temperature=struct.unpack('=d',fork['macro.bin'][-8:])[0];wet=list(map(float,reader(prefix+'/'+route+'/cold/original/energy24-surface.txt').decode().splitlines()[3].split()));assert wet[8]==temperature==v['actual_restored_canopy_temperature'] and wet[6]==v['actual_cold_initial_canopy_stock_cm']>0
  for kind,oldbook in v['books'].items():
   path=LogicalPath(reader,prefix+'/'+route+'/'+kind+'/original');book=audit(path,keep=True);assert book==oldbook and book['prefix106']['global_liquid_diagnostic']['qualified'];prefixes+=book['frames'];rain=activity(path);assert rain==v['actual_rain_activity'][kind]
   for control,old in v['controls'][kind].items():
    try:audit(path,control)
    except AssertionError as e:
     role=dict(status='INTERPRETATION_REFUSED',reason=e.args,raw_or_model_changed=False);assert old['status']=='INTERPRETATION_REFUSED' and same(role,old);refused+=1
    else:assert control=='rain-units' and old['status']=='NOT_APPLICABLE_ZERO_ACTUAL_GROSS_RAIN' and old['scientific_PASS'] is False and rain['all_actual_gross_rain_volumes_and_heat_zero'];inactive+=1
   reports[route+'-'+kind]=dict(frames=book['frames'],maximum_energy_prefix_J_cm2=book['prefix106']['maximum_absolute_prefix_residual_J_cm2'],maximum_liquid_prefix_kg_m2=book['prefix106']['global_liquid_diagnostic']['maximum_absolute_prefix_residual_kg_m2'],own_complete_native_cold_exact=True,actual_restored_canopy_temperature=temperature if kind=='cold' else None)
 for kind in ['full','cold']:
  for n in ['energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt']:
   a=reader(prefix+'/literal/'+kind+'/original/'+n);assert a==reader(prefix+'/selected/'+kind+'/original/'+n);old=q['literal_public_trace_preservation'][kind+'/'+n];assert H(a)==old['sha256'] and len(a)==old['bytes']
  assert logical_native(reader,prefix+'/literal/'+kind,3,q['routes']['literal']['binding'])==logical_native(reader,prefix+'/selected/'+kind,3,q['routes']['selected']['binding'])
 return dict(status='CURRENT_PUBLIC108_FRESH_FULL_PREFIX_ENERGY_LIQUID_NATIVE_COLD_AND_LITERAL_PRESERVATION_READ_PASS',contexts=reports,total_actual_energy_prefixes=prefixes,active_interpretation_refusals=refused,zero_rain_NOT_APPLICABLE=inactive,zero_rain_scientific_PASS=False,actual_model_child_processes=q['actual_model_child_processes'],compiler_executions=0,model_executions=0)

def rollback(reader,prefix):
 q=json.loads(reader(prefix+'/ROLLBACK108.json'));assert q['status']=='CURRENT_PUBLIC108_ACTUAL_BUNDLE_N34_PRIVATE_REFUSAL_RESTORE_OLD_CALLER_LITERAL_PRESERVATION_AND_DIRECT_RETRY_PASS' and q['neutral_caller_compiles']==2 and q['actual_links']==3 and q['thermal_driver_processes']==9;assert reader(prefix+'/driver.f90')==driver()[0];books={};refusals=0
 controls=['initial-stock','omit-canopy-storage','omit-vapor','reverse-vapor','rain-units','root-double','gas-omit']
 for label,role in q['contexts'].items():
  for variant in ['selected-old-caller','selected-private']:
   for n in PUBLIC:assert reader(prefix+'/literal-original/'+label+'/'+n)==reader(prefix+'/'+variant+'/'+label+'/'+n)
  base=prefix+'/selected-private/'+label;before=reader(base+'/PRIVATE_BEFORE.bin');after=reader(base+'/PRIVATE_AFTER_REFUSAL.bin');assert before==after and len(before)==role['complete_private_snapshot_bytes']==320392;header=list(struct.unpack_from('<13q',before));assert header==role['private_header'] and header[3]==header[5]==34 and header[4]==-1;assert reader(base+'/PRIVATE_DIRECT.bin')==reader(base+'/PRIVATE_RETRY.bin')
  for branch,indices in [('direct',[0,1]),('retry',[0,2])]:
   def material(name):
    raw=reader(base+'/'+name)
    if name=='energy08-trace.txt':
     marker=b'ENERGY08_STEP';parts=raw.split(marker);assert parts[0]==b'' and len(parts)==4;return b''.join(marker+parts[i+1] for i in indices)
    if name=='energy24-surface.txt':
     rows=raw.splitlines(keepends=True);assert len(rows)==12;return b''.join(b''.join(rows[4*i:4*i+4]) for i in indices)
    return raw
   path=LogicalPath(material);book=audit(path,keep=True);assert book['frames']==2 and book['prefix106']['global_liquid_diagnostic']['qualified'];roles={}
   for control in controls:
    try:audit(path,control)
    except AssertionError as e:roles[control]=dict(status='INTERPRETATION_REFUSED',reason=e.args);refusals+=1
    else:raise AssertionError(('Nondiscriminating34-node active control',label,branch,control))
   books[label+'-'+branch]=dict(book=book,controls=roles)
 return dict(status='CURRENT_PUBLIC108_ACTUAL_BUNDLE_N34_FRESH_PRIVATE_RESTORE_AND_COMPLETE_PREFIX_ENERGY_PASS',contexts=books,complete_private_snapshot_bytes=320392,managed_refusal_private_changed_bytes=0,active_interpretation_refusals=refusals,actual_energy_prefixes=12,model_executions=0,compiler_executions=0)

def witness(reader,prefix,completed):
 q=json.loads(reader(prefix+'/WITNESS108.json'));prior=json.loads(reader(completed+'/ROLLBACK108.json'));assert q['status']=='CURRENT_PUBLIC108_N34_ORIGINAL_PRIVATE_GAP_WITNESS_WITH_LITERAL_PUBLIC_PRESERVATION_AND_EXACT_RETRY_PASS' and q['neutral_caller_compiles']==q['original_legacy_or_modern_compiles']==q['original_periods_reexecuted']==q['completed_nine_shape_drivers_reexecuted']==0 and q['actual_links']==1 and q['thermal_driver_processes']==3;assert q['reused_neutral_caller_producer']==prior['actual_source'] and H(reader(completed+'/private.o'))==q['reused_caller_sha256'];contexts={}
 for label,role in q['contexts'].items():
  base=prefix+'/'+label
  for name in PUBLIC:
   raw=reader(base+'/'+name);assert H(raw)==role['all_public_bytes_exact_to_literal_and_selected'][name] and raw==reader(completed+'/literal-original/'+label+'/'+name)==reader(completed+'/selected-private/'+label+'/'+name)
  before=reader(base+'/PRIVATE_BEFORE.bin');after=reader(base+'/PRIVATE_AFTER_REFUSAL.bin');assert len(before)==len(after)==320392 and before!=after;changed=sum(a!=b for a,b in zip(before[104:],after[104:]));assert changed==role['actual_original_private_payload_changed_bytes']>0 and reader(base+'/PRIVATE_DIRECT.bin')==reader(base+'/PRIVATE_RETRY.bin');assert role['existing_selected_private_restore_proof']==prior['contexts'][label] and prior['contexts'][label]['managed_refusal_private_changed_bytes']==0
  contexts[label]=dict(actual_original_private_payload_changed_bytes=changed,selected_private_payload_changed_bytes=0,original_and_selected_direct_retry_exact=True,all_public_bytes_exact_to_literal_control=True)
 return dict(status='CURRENT_PUBLIC108_N34_FRESH_ORIGINAL_PRIVATE_GAP_AND_SELECTED_RESTORE_COUNTEREXAMPLE_READ_PASS',contexts=contexts,model_executions=0,compiler_executions=0,unchanged_completed_drivers_reexecuted=0)
