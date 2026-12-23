"""Independent actual-byte public/private readers; no models or compilers."""
import io,json,pathlib,struct,zipfile
from tests.nomacro_science71.git_bytes import H,blobs
from tests.nomacro_science102.evidence import LogicalPath as OriginalLogicalPath
from tests.nomacro_science107.callback import PUBLIC
from tests.nomacro_science112.application import cold_exact
from tests.nomacro_science112.driver_source import render as caller
from app.soil_energy112 import original_project as selected
from app.soil_energy112.bridge_source import render as bridge
from app.soil_energy105.private_source import render as B1,MEMBER_SHA
from app.soil_energy105.backend import LEGACY_FLAGS
from app.soil_energy26 import original_project as literal
from app.soil_energy26 import render_state,render_runtime
from tests.nomacro_energy26.reference import local_reader,native_state,read_events
from tests.nomacro_science111.ledger import audit as prefix_audit

def same(a,b):return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)

class LogicalPath(OriginalLogicalPath):
 def __truediv__(self,name):return LogicalPath(self.reader,(self.path+'/'+str(name)).strip('/'))
 def open(self,mode='r',encoding=None,**kwargs):
  assert mode in ['r','rb','rt'], 'Scientific archive is read-only'
  raw=self.read_bytes()
  return io.BytesIO(raw) if 'b' in mode else io.StringIO(raw.decode(encoding or 'utf8').replace('\r\n','\n').replace('\r','\n'))

def binding(reader,build,cache,opt):
 reports={};source26=blobs('HEAD',['app/soil_energy26/original_project.py'])['app/soil_energy26/original_project.py'];assert H(source26)==selected.SOURCE26_SHA
 for route in ['literal','selected']:
  prefix=build+'/'+route;raw=reader(prefix+'/BUILD.json');meta=json.loads(raw);assert meta['optimization']==opt and meta['numerical_policy']=='ENERGY17_WATER_CLOSURE_V1'
  expected={**meta['sources'],**meta['runtime_sources']};old=blobs(meta['actual_source'],sorted(expected));current=blobs('HEAD',sorted(expected))
  for path,sha in expected.items():
   body=old[path];lf=body.replace(b'\r\n',b'\n');assert sha in [H(body),H(lf),H(lf.replace(b'\n',b'\r\n'))] and current[path].replace(b'\r\n',b'\n')==lf,('Changed actual build/runtime dependency',route,path)
  parent=reader(cache+'/'+opt+'/parent/BUILD.json');prior=reader(cache+'/'+opt+'/literal24/BUILD.json');assert meta['parent_BUILD']==json.loads(parent) and meta['parent_BUILD_sha256']==H(parent) and meta['previous_energy_BUILD']==json.loads(prior) and meta['previous_energy_BUILD_sha256']==H(prior)
  assert meta['compiler_sha256']==meta['parent_BUILD']['identity']['compiler_sha256']==meta['previous_energy_BUILD']['compiler_sha256']
  for name,sha in meta['runtime_inputs'].items():assert H(reader(cache+'/application/case/'+name))==sha
  for name,sha in meta['original_producer_inputs'].items():assert H(reader(cache+'/producer-inputs/case/'+name))==sha
  native,native_inverse=render_runtime.native(reader(cache+'/'+opt+'/parent/macropore.f90'));surface,surface_inverse=render_runtime.surface();state,state_inverse=render_state.render()
  assert reader(prefix+'/macropore.f90')==native and meta['native_inverse']==native_inverse and meta['state_inverse']==state_inverse
  assert reader(prefix+'/original_surface.f90')==surface and meta['surface_inverse']['generated_sha256']==surface_inverse['generated_sha256'] and meta['surface_inverse']['changes']==surface_inverse['changes']
  assert meta['surface_inverse']['original_sha256']==meta['previous_energy_BUILD']['sources']['app/soil_energy24/original_surface.f90']
  changed_interfaces={}
  for name,sha in meta['reused_objects_and_modules'].items():
   previous=reader(cache+'/'+opt+'/literal24/'+name);body=reader(prefix+'/'+name);assert H(previous)==sha
   if name in ['mod_canopy_state24.mod','mod_energy24_original_temperature.mod','mod_original_surface24.mod']:changed_interfaces[name]=dict(original_precompile_copy_sha256=sha,actual_generated_sha256=H(body),not_old_reused_interface=True)
   else:assert body==previous,('Changed unmodified current literal object',route,name)
  if route=='selected':
   p=meta['private_B1_rollback'];body,inverse=B1();adapter,adapter_inverse=bridge();assert reader(prefix+'/private_b1_temperature.f90')==body and p['derived_B1_source_sha256']==H(body) and p['B1_source_inverse']==inverse and inverse['original_member_sha256']==MEMBER_SHA
   assert p['legacy_flags']==LEGACY_FLAGS and p['compiler_sha256']==meta['compiler_sha256'] and p['contract']=='finite-canopy-liquid-export-numeric-B1-private-transaction112-v1'
   for name,key in [('private_b1_temperature.o','derived_B1_object_sha256'),('mod_soiltemperature.mod','derived_B1_module_sha256'),('energy26_temperature.o','bridge_object_sha256')]:assert H(reader(prefix+'/'+name))==p[key]
   assert p['bridge_source_inverse']==adapter_inverse and p['selected_bridge_source_sha256']==H(adapter) and meta['selected_public_function_inverses']==selected.functions()['source_inverses']
   assert p['original_provider_temperature_object_sha256']==meta['previous_energy_BUILD']['original_temperature_object_sha256'] and p['physical_equations_parameters_or_acceptance_limits_changed'] is False and p['original_archive_or_provider_modified'] is False and meta['production_default_E26_modified'] is False
   assert len([c for c in meta['commands'] if '-c' in c])==6 and meta['commands'][0][1:1+len(LEGACY_FLAGS)]==LEGACY_FLAGS
  else:
   adapter,adapter_inverse=render_runtime.adapter();assert meta['model']==literal.MODEL and meta['adapter_inverse']==adapter_inverse and len([c for c in meta['commands'] if '-c' in c])==5
  assert reader(prefix+'/energy26_temperature.f90')==adapter
  suffix='.exe' if meta['parent_BUILD']['identity']['target'].startswith('x86_64-w64') else ''
  for name,key in [('energy26-donor'+suffix,'donor_sha256'),('day_kernel'+suffix,'kernel_sha256')]:assert H(reader(prefix+'/'+name))==meta[key]
  reports[route]=dict(actual_build_source=meta['actual_source'],BUILD_sha256=H(raw),compiler_sha256=meta['compiler_sha256'],optimization=opt,numerical_policy=meta['numerical_policy'],actual_source_files_checked=len(expected),recompiled_own_interfaces=changed_interfaces,original_provider_or_source_modified=False)
 return reports

def public(reader,prefix):
 root=LogicalPath(reader,prefix);expected=json.loads(reader(prefix+'/CURRENT112.json'));execution=json.loads(reader(prefix+'/EXECUTION112.json'));assert expected['status']=='CURRENT_PUBLIC112_EIGHT_FULL_COLD_NATIVE_COMPLETE_DECLARED_ENERGY_AND_LITERAL_PRESERVATION_PASS' and len(execution['runs'])==8 and execution['model_child_processes']==16
 local,source,inverse=local_reader();assert reader(prefix+'/LOCAL_READER112.py')==source and same(json.loads(reader(prefix+'/LOCAL_READER_INVERSE112.json')),inverse);reports={}
 for calendar,days,post in [('application',4,3),('later-harvest',5,4)]:
  for route,starts in [('literal',[0]),('selected',[0,2,post])]:
   base=root/calendar/route
   for start in starts:
    kind='full' if not start else 'cold' if start==2 else 'cold-bare';key=calendar+'/'+route+'/'+kind;directory=base/kind/'original';origin=None if not start else base/'full'/f'accepted-column-1-day-{start}.zip';final=base/kind/f'accepted-column-1-day-{days}.zip';kwargs={} if not start else dict(initial_temperature=native_state(origin)[1])
    if kind=='cold-bare':assert native_state(origin)[0]==0;kwargs['allow_bare_only']=True
    result=dict(local=local(directory,**kwargs),complete_period_and_prefix=prefix_audit(directory,origin,final),events=read_events(directory))
    if start:result['cold_preservation']=cold_exact(base,start,days)
    if route=='selected' and not start:
     a=root/calendar/'literal/full';b=base/'full';physical={};native={}
     for name in ['energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt','energy26-export.txt']:body=(a/'original'/name).read_bytes();assert (b/'original'/name).read_bytes()==body;physical[name]=H(body)
     for day in range(1,days+1):
      with zipfile.ZipFile(a/f'accepted-column-1-day-{day}.zip') as x,zipfile.ZipFile(b/f'accepted-column-1-day-{day}.zip') as y:
       for name in literal.host.CHECKPOINT_FILES:body=x.read(name);assert y.read(name)==body;native[str(day)+'/'+name]=H(body)
     result['literal_physical_trace_sha256']=physical;result['literal_complete_native_sha256']=native
    assert same(result,expected['contexts'][key]),('Changed actual independent public book',key);reports[key]=dict(thermal_prefixes=result['complete_period_and_prefix']['prefix111']['thermal_prefixes'],completed_export_prefixes=result['complete_period_and_prefix']['prefix111']['completed_event_prefixes'],maximum_prefix_J_cm2=result['complete_period_and_prefix']['prefix111']['maximum_absolute_prefix_residual_J_cm2'],maximum_local_J_cm2=result['complete_period_and_prefix']['prefix111']['maximum_absolute_local_residual_J_cm2'],cold=bool(start))
 assert len(reports)==8;return dict(status=expected['status'],actual_execution_source=execution['actual_source'],contexts=reports,selected_thermal_prefixes=expected['actual_selected_thermal_prefixes'],selected_export_prefixes=expected['actual_selected_export_prefixes'],model_child_processes=16,compiler_executions=0,model_executions=0)

def rollback(reader,prefix):
 q=json.loads(reader(prefix+'/ROLLBACK112.json'));assert q['status']=='CURRENT_PUBLIC112_N34_OPAQUE_PRIVATE_COMPLETE_EXPORT_OWNER_MANAGED_REFUSAL_OLD_CALLER_AND_DIRECT_RETRY_PASS' and q['neutral_caller_compiles']==2 and q['observer_bridge_compiles']==1 and q['actual_links']==5 and q['thermal_driver_processes']==16
 body,inverse=caller();assert reader(prefix+'/driver112.f90')==body and same(q['driver_inverse'],inverse);assert H(reader(prefix+'/original108-old.o'))==q['actual_old_compiled_caller']['sha256'];contexts={}
 for label in ['refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership']:
  base=prefix+'/literal-extended/'+label
  for route in ['selected-extended','selected-private','selected-old-caller']:
   for name in PUBLIC:
    a,b=reader(base+'/'+name),reader(prefix+'/'+route+'/'+label+'/'+name)
    if route=='selected-old-caller' and name in ['CANOPY_REFUSAL_BEFORE.bin','CANOPY_REFUSAL_AFTER.bin']:assert len(a)==248 and len(b)==44 and b==a[:44]
    else:assert a==b
    assert H(b)==q['contexts'][label]['public_results_inputs_traces_exact_to_literal'][route][name]
  for route in ['literal-extended','selected-extended','selected-private']:a=reader(prefix+'/'+route+'/'+label+'/CANOPY_REFUSAL_BEFORE.bin');b=reader(prefix+'/'+route+'/'+label+'/CANOPY_REFUSAL_AFTER.bin');assert len(a)==248 and a==b
  path=prefix+'/selected-private/'+label;before=reader(path+'/PRIVATE_BEFORE.bin');after=reader(path+'/PRIVATE_AFTER_REFUSAL.bin');direct=reader(path+'/PRIVATE_DIRECT.bin');retry=reader(path+'/PRIVATE_RETRY.bin');header=struct.unpack_from('<13q',before);assert len(before)==320392 and before==after and direct==retry and direct!=before and header[3]==header[5]==34 and header[4]==-1;assert q['contexts'][label]['complete_private_snapshot_bytes']==len(before);contexts[label]=q['contexts'][label]
 for route in ['literal-extended','selected-extended','selected-private']:
  path=prefix+'/'+route+'/refuse-pending-export';a=reader(path+'/EXPORT_PENDING_BEFORE.bin');b=reader(path+'/EXPORT_PENDING_AFTER.bin');assert len(a)==204 and a==b and struct.unpack_from('<i',a,124)[0]==1 and struct.unpack_from('<d',a,24)[0]>0;assert reader(path+'/PENDING_PHYSICAL_BEFORE.bin')==reader(path+'/PENDING_PHYSICAL_AFTER.bin')
  result=reader(path+'/PENDING_REFUSAL112.txt').decode().split();assert int(result[0])==2404 and result[1]=='T' and float(result[2])==float(result[3])>0
  if route=='selected-private':assert reader(path+'/PRIVATE_PENDING_BEFORE.bin')==reader(path+'/PRIVATE_PENDING_AFTER.bin')
 path=prefix+'/pending-no-restore-witness';a=reader(path+'/refuse-pending-export/PRIVATE_PENDING_BEFORE.bin');b=reader(path+'/refuse-pending-export/PRIVATE_PENDING_AFTER.bin');changed=sum(x!=y for x,y in zip(a,b));assert len(a)==len(b)==320392 and changed>0 and changed==q['pending_no_restore_observer']['actual_private_changed_bytes'];assert reader(path+'/refuse-pending-export/EXPORT_PENDING_BEFORE.bin')==reader(path+'/refuse-pending-export/EXPORT_PENDING_AFTER.bin')
 assert q['pending_no_restore_observer']['role']=='TEST_ONLY_ACTUAL_POST_B1_PENDING_PRIVATE_GAP_WITNESS_NOT_PRODUCTION_PASS';assert not q['cross_process_private_heap_equality_claimed']
 return dict(status=q['status'],actual_source=q['actual_source'],compiler_sha256=q['compiler_sha256'],ordinary_post_B1_private_refusals=len(contexts),additional_pending_post_B1_private_refusals=1,private_bytes=320392,semantic_export_owner_bytes=204,all_managed_refusal_private_and_semantic_bytes_unchanged=True,meaningful_private_direct_retry_contexts=3,invalid_private_import_refusals=6,real_old_compiled_caller=q['actual_old_compiled_caller'],pending_omitted_restore_mutation_bytes=changed,pending_contexts=q['pending_contexts'],neutral_caller_compiles=2,observer_bridge_compiles=1,actual_links=5,thermal_driver_processes=16,compiler_executions=0,model_executions=0)
