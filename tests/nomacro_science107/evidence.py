"""Pure current readers; actual raw ports and prior actual admission signatures."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git
from tests.nomacro_science106.evidence import previous105,selected as original106
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_science107.read_callback import read as callback_read

def previous106(pin):
 meta=RetainedArchive(pin);code=RetainedArchive(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors'];assert ca['PR']==2082 and ca['M']==ma['P']=='b5cee4a905bd4078854243a24f622621458e021b' and ma['M']=='feb75c0cb0f4f90f632d8a4b06ff78b47cffeff7' and ma['PR']==2083 and ca['canonical_admitted']
 assert ca['hard_guard_observed_tool_chunk']=='a3f90e' and ma['hard_guard_observed_tool_chunk']=='b6b313' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 reports=[]
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  r=json.loads(code.read(actor+'106.json'));assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT106.bin'),ca[actor],ca['actual_tree']);assert json.loads(code.read(actor+'_CONTROLS106.json'))['count']==94
  r.pop('actual_head');r['scope'].pop('actual_head');reports.append(r)
  s=json.loads(meta.read('METADATA_'+actor+'_SCOPE106_V1.json'));assert s['actual_metadata_head']==ma[actor] and s['code_M']==ca['M'] and not s['sealed_code_or_science_owner_executed'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS106_V1.json'))['count']==10;commit(meta.read('METADATA_'+actor+'_RAW_COMMIT106.bin'),ma[actor],ma['actual_tree'])
 assert reports[0]==reports[1]==reports[2] and ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M']
 pins=code.manifest['scientific_custody'];prior=previous105(pins);science=original106(pins);assert science.pop('current_binding_rechecked_at')==git('rev-parse','HEAD').decode().strip()
 assert science['total_prefixes']==6140 and science['fresh_active_interpretation_refusals']==68 and science['fresh_zero_rain_NOT_APPLICABLE_roles']==4 and not science['zero_rain_controls_scientific_PASS']
 return dict(status='ACTUAL106_CODE_METADATA_SIGNATURES_AND_UNCHANGED105_106_PHYSICS_REAUDITED',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success']},metadata_admission=ma,source_controls_per_actor=94,metadata_controls_per_actor=10,current105_private_and_energy_proofs=prior,original106_prefix_books=6140,original106_active_controls=68,original106_zero_rain_NOT_APPLICABLE=4,whole_SWAP_energy_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0)

class MemoryOutput:
 def __init__(self,store=None,name=''):self.store={} if store is None else store;self.name=name
 def is_dir(self):return True
 def iterdir(self):return iter(self.store)
 def __truediv__(self,name):return MemoryOutput(self.store,name)
 def write_text(self,s):self.store[self.name]=s.encode();return len(s)
 def write_bytes(self,b):self.store[self.name]=b;return len(b)

def callback_context(reader,prefix,old_reader,read_prefix):
 out=MemoryOutput();callback_read(LogicalPath(reader,prefix),out);fresh=json.loads(out.store['READ_CALLBACK107.json']);expected=copy.deepcopy(json.loads(old_reader(read_prefix+'/READ_CALLBACK107.json')))
 assert fresh.pop('actual_reader_source')==git('rev-parse','HEAD').decode().strip();expected.pop('actual_reader_source');assert fresh==expected
 for name,raw in out.store.items():
  if name=='READ_CALLBACK107.json':continue
  original=old_reader(read_prefix+'/'+name)
  if name.endswith('.json'):
   assert json.loads(raw)==json.loads(original) and raw==original.replace(b'\r\n',b'\n'),('Changed actual book after explicit Windows text newline decode',name)
  else:assert raw==original,('Changed actual observer bytes',name)
 assert fresh['actual_energy_prefixes']==12 and fresh['control_refusals']==42 and not fresh['non_discriminating_controls'];return fresh

def selected(pins):
 from tests.nomacro_science107.fresh import main,LOCAL,SOURCE
 a=RetainedArchive(pins['native107']);assert a.manifest['unchanged_local_custody']['data']==LOCAL['data'] and a.manifest['actual_native_source']==SOURCE
 out=MemoryOutput();main(LogicalPath(a.read,'original-http'),out);fresh=json.loads(out.store['FRESH107.json']);expected=copy.deepcopy(a.manifest['qualification']);actor=git('rev-parse','HEAD').decode().strip();assert fresh.pop('actual_reader_source')==actor;producer=expected.pop('actual_reader_source');assert fresh==expected
 assert fresh['total_actual_energy_prefixes']==72 and fresh['total_actual_control_refusals']==252 and fresh['native_original_members_read']==3274 and fresh['bounded_selected_callback_private_B1_rollback_qualified'] and not fresh['public_E24_runtime_build_or_period_qualified']
 fresh.update(original_fresh_reader_source=producer,current_binding_rechecked_at=actor,current_immutable_actual_raw_bytes_reaudited=True,original_first_native_checkout_failures_and_CRLF_reader_refusal_preserved=True,old_closed_owners_executed=False)
 return fresh
