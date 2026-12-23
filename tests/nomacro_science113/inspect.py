"""Independent actual allocated-byte/public/native/negative-role reader."""
import json,struct
from tests.nomacro_science71.git_bytes import H,blobs,RetainedArchive
from tests.nomacro_science110.native_reuse import INPUT
from tests.nomacro_science107.callback import PUBLIC
from tests.nomacro_science113.driver_source import render

def same(a,b):return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)

def original_table():
 a=RetainedArchive(INPUT);prefix='audit/Braden-O0-allocated-table-v2/selected-private/refuse-root-scalar/';case=a.read(prefix+'original.swp');raw=a.read(prefix+'PRIVATE_BEFORE.bin');h=struct.unpack_from('<13q',raw);assert h[3]==h[5]==3 and h[4]==8 and h[10]==h[11]==8;start=len(raw)-8*(h[4]+h[5]);vector=raw[start:start+8*h[4]];assert struct.unpack('<8d',vector)==(10.,15.,40.,12.,70.,10.,95.,9.);return case,vector

def observe(reader,prefix,controls=True):
 def read(name):return reader(prefix+'/'+name)
 q=json.loads(read('ROLLBACK113.json'));assert q['status']=='CURRENT_PUBLIC113_ORIGINAL_READER_ALLOCATED_N34_PRIVATE_EXPORT_OWNER_REFUSAL_EXTENT_GUARDS_DIRECT_RETRY_AND_PENDING_WITNESS_PASS';assert (q['neutral_caller_compiles'],q['actual_links'],q['inspection_calls'],q['thermal_driver_processes'],q['production_component_compiles'],q['observer_bridge_compiles'],q['original_periods_reexecuted'])==(2,4,1,13,0,0,0)
 body,inverse=render();assert read('ACTUAL_DRIVER113.f90')==body and same(q['driver_inverse'],inverse);old=blobs(q['actual_source'],['tests/nomacro_science113/driver_source.py','tests/nomacro_science113/rollback.py']);current=blobs('HEAD',list(old));assert all(current[p].replace(b'\r\n',b'\n')==v.replace(b'\r\n',b'\n') for p,v in old.items());case,vector=original_table();assert H(case)==q['original_table_custody']['case']['sha256'] and H(vector)==q['original_table_custody']['actual_private_table_vector_sha256'];events=q['events'];assert len(events)==20
 for e in events:
  assert e['status']=='CHILD_RETURNED' and e['returncode']==0
  if e['kind'] in ['neutral_caller_compiles','actual_links']:assert e['executable_sha256']==q['compiler_sha256'] and '-'+q['optimization'] in e['argv'] and '-ffp-contract=off' in e['argv'] and '-fcheck=all' in e['argv']
  for field in ['stdout','stderr']:raw=read(e[field]['path']);assert len(raw)==e[field]['bytes'] and H(raw)==e[field]['sha256']
 def private(raw):
  h=struct.unpack_from('<13q',raw);assert h[3]==34 and h[4]==8 and h[5]==34 and h[10]==h[11]==8;size=104+8*(8*h[2]+2+h[4]+h[5]);assert len(raw)==size==320456;offset=len(raw)-(h[4]+h[5])*8;assert raw[offset:offset+h[4]*8]==vector;return h,offset
 contexts={}
 for label in ['refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership']:
  base='literal-extended/'+label
  for route in ['selected-extended','selected-private']:
   for name in PUBLIC:
    raw=read(route+'/'+label+'/'+name);assert raw==read(base+'/'+name) and H(raw)==q['contexts'][label]['public_results_inputs_traces_exact_to_literal'][route][name]
  for route in ['literal-extended','selected-extended','selected-private']:
   path=route+'/'+label;assert read(path+'/original.swp')==case;before=read(path+'/CANOPY_REFUSAL_BEFORE.bin');assert len(before)==248 and before==read(path+'/CANOPY_REFUSAL_AFTER.bin')
  path='selected-private/'+label;before=read(path+'/PRIVATE_BEFORE.bin');assert before==read(path+'/PRIVATE_AFTER_REFUSAL.bin');direct=read(path+'/PRIVATE_DIRECT.bin');assert direct==read(path+'/PRIVATE_RETRY.bin') and direct!=before;h,offset=private(before);private(direct);observed=[line.split() for line in read(path+'/INVALID_PRIVATE_IMPORT113.txt').decode().splitlines()];assert observed==[['payload','3'],['signature','2'],['allocated_extent','2']] and observed==q['contexts'][label]['invalid_private_import_observations'];assert q['contexts'][label]['complete_private_snapshot']['header']==list(h) and q['contexts'][label]['complete_private_snapshot']['actual_TSOILTB_offset']==offset;contexts[label]=dict(private_bytes=len(before),allocated_TSOILTB_count=8,dynamic_fAir_count=34,private_before_after_exact=True,private_direct_retry_exact=True,semantic_export_owner_bytes=204,semantic_export_owner_before_after_exact=True,invalid_private_import_observations=observed,original_table_vector_exact=True)
 for route in ['literal-extended','selected-extended','selected-private']:
  path=route+'/refuse-pending-export';assert read(path+'/original.swp')==case;a=read(path+'/EXPORT_PENDING_BEFORE.bin');assert len(a)==204 and a==read(path+'/EXPORT_PENDING_AFTER.bin') and struct.unpack_from('<i',a,124)[0]==1 and struct.unpack_from('<d',a,24)[0]>0;assert read(path+'/PENDING_PHYSICAL_BEFORE.bin')==read(path+'/PENDING_PHYSICAL_AFTER.bin');v=read(path+'/PENDING_REFUSAL112.txt').decode().split();assert v[:2]==['2404','T'] and float(v[2])==float(v[3])>0
  if route=='selected-private':a=read(path+'/PRIVATE_PENDING_BEFORE.bin');assert a==read(path+'/PRIVATE_PENDING_AFTER.bin');private(a)
 path='pending-no-restore-witness/refuse-pending-export';a=read(path+'/PRIVATE_PENDING_BEFORE.bin');b=read(path+'/PRIVATE_PENDING_AFTER.bin');private(a);private(b);changed=sum(x!=y for x,y in zip(a,b));assert changed>0 and changed==q['pending_no_restore_observer']['actual_private_changed_bytes'];assert read(path+'/EXPORT_PENDING_BEFORE.bin')==read(path+'/EXPORT_PENDING_AFTER.bin') and read(path+'/PENDING_PHYSICAL_BEFORE.bin')==read(path+'/PENDING_PHYSICAL_AFTER.bin');assert q['pending_no_restore_observer']['role']=='REUSED112_TEST_ONLY_ACTUAL_ALLOCATED_PENDING_PRIVATE_MUTATION_WITNESS_NOT_PRODUCTION_PASS'
 target=prefix+'/selected-private/refuse-pending-export/PRIVATE_PENDING_AFTER.bin';assert b!=reader(target);real_witness_refused=False
 if controls:
  # Substitute only the actual recorded omitted-restore state and invoke the
  # complete reader again. Every other original byte remains unchanged.
  def without_restore(name):return b if name==target else reader(name)
  try:observe(without_restore,prefix,controls=False)
  except AssertionError:real_witness_refused=True
  else:raise AssertionError('Real omitted-restore bytes accepted as restored production state')
 return dict(status='INDEPENDENT_ACTUAL113_ALLOCATED_N34_PRIVATE_EXTENT_DIRECT_RETRY_OWNER_PENDING_AND_REAL_OMITTED_RESTORE_READ_PASS',actual_producer=q['actual_source'],optimization=q['optimization'],compiler_sha256=q['compiler_sha256'],contexts=contexts,actual_private_managed_refusals=len(contexts)+1,actual_invalid_private_import_refusals=sum(len(v['invalid_private_import_observations']) for v in contexts.values()),actual_private_bytes=320456,actual_original_table_vector_sha256=H(vector),pending_actual_private_mutation_bytes=changed,actual_omitted_restore_reader_refusal=real_witness_refused,neutral_caller_compiles=2,actual_links=4,thermal_driver_processes=13,production_component_compiles=0,observer_bridge_compiles=0,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,cross_process_private_heap_equality_claimed=False)
