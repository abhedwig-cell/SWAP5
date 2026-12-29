"""Affected local-cell proof reread; inherit exact admitted108 source and books."""
import ast,copy,hashlib,io,json,zipfile
from decimal import Decimal as D,localcontext
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git,blobs
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_energy08 import audit as auditor
from app.soil_energy08.protocol import frames

def previous108(pin):
 meta=RetainedArchive(pin);code=RetainedArchive(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2086 and ca['M']==ma['P']=='7b7142b61829361e268054a0b7ff600204cd9996' and ma['M']=='59e9e83ef5241d30a95d8469245cd4911225e83b' and ma['PR']==2087 and ca['canonical_admitted'] is True
 assert ca['hard_guard_observed_tool_chunk']=='fb71ee' and ma['hard_guard_observed_tool_chunk']=='0aaaf1' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 reports=[]
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  r=json.loads(code.read(actor+'108.json'));assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT108.bin'),ca[actor],ca['actual_tree']);assert json.loads(code.read(actor+'_CONTROLS108.json'))['count']==81
  r.pop('actual_head');r['scope'].pop('actual_head');reports.append(r)
  s=json.loads(meta.read('METADATA_'+actor+'_SCOPE108_V1.json'));assert s['actual_metadata_head']==ma[actor] and s['code_M']==ca['M'] and not s['sealed_code_or_science_owner_executed'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS108_V1.json'))['count']==10;commit(meta.read('METADATA_'+actor+'_RAW_COMMIT108.bin'),ma[actor],ma['actual_tree'])
 assert reports[0]==reports[1]==reports[2] and ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M']
 science=reports[0]['current_selected108'];past=reports[0]['actual_retained_canonical107'];assert science['original_native_regular_members_read']==4494 and len(science['contexts'])==6 and science['current_public_runtime_and_own_cold_for_controlled_case_qualified'] and science['current_public_bundle_n34_private_restore_qualified'] and science['native_exact_pairs']==14 and science['native_unequal_pairs']==16
 assert past['original106_prefix_books']==6140 and past['original106_active_controls']==68 and past['original106_zero_rain_NOT_APPLICABLE']==4 and past['original107_prefixes']==72
 return dict(status='ACTUAL108_CODE_METADATA_SIGNATURES_AND_IMMUTABLE_LITERAL_DEPENDENCY_INHERITANCE',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success']},metadata_admission=ma,source_controls_per_actor=81,metadata_controls_per_actor=10,original108_native_members=4494,original108_public_profiles=6,original108_public_full_cold_energy_and_private_restore_qualified=True,original108_native_exact_pairs=14,original108_native_unequal_pairs=16,original108_unequal_source_level_cause='NOT_ESTABLISHED',original106_prefix_books=6140,original106_active_controls=68,original106_zero_rain_NOT_APPLICABLE=4,original107_prefixes=72,original107_control_refusals=252,immutable_qualified_reports_read_and_compared_under_literal_current_source=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)

def same(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'))==json.dumps(b,sort_keys=True,separators=(',',':'))

def selected(pins):
 a=RetainedArchive(pins['local_cell109']);q=copy.deepcopy(a.manifest['qualification']);v=a.manifest['additive_numeric_and_signed_zero_diagnosis'];d=a.manifest['original_strict_profile_diagnosis'];actor=git('rev-parse','HEAD').decode().strip()
 assert q['status']=='CURRENT_PUBLIC109_SIX_PROFILE_FULL_COLD_LOCAL_CELL_OPERATOR_SOLUTION_REPORTED_LEDGER_AND_SOIL_PREFIX_PASS' and q['actual_selected_soil_frames']==9228 and q['actual_reference_operator_calls']==18468 and q['actual_control_refusals']==6 and q['model_executions']==q['compiler_executions']==0
 deps=q['unchanged_accepted_auditor_and_oracle_sha256'];assert all(H(b)==deps[p] for p,b in blobs(actor,sorted(deps)).items())
 source=a.read('audit/local_cell_audit.py');assert H(source)==q['actual_reader_recipe_sha256'];node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='control');body='\n'.join(source.decode().splitlines()[node.lineno-1:node.end_lineno])+'\n';namespace=dict(auditor=auditor,copy=copy,D=D,localcontext=localcontext,frames=frames);exec(compile(body,'exact-original109-control','exec'),namespace);control=namespace['control']
 inherited=a.manifest['scientific_custody'];local=RetainedArchive(inherited['local108']);native=RetainedArchive(inherited['native108']);cut=json.loads(native.read('audit/ORIGINAL_NATIVE108_HTTP_CUSTODY_V1.json'));contexts={};opened=[]
 for opt in ['O0','O2']:contexts['local-'+opt]=(local.read,'audit/public-'+opt+'-v1/selected')
 for ar in cut['artifacts']:
  raw=native.read('original-http/'+str(ar['id'])+'.zip');assert H(raw)==ar['sha256'] and len(raw)==ar['bytes'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;opened.append(z);host='Windows' if 'windows' in ar['name'] else 'Ubuntu'
  for opt in ['O0','O2']:contexts[host+'-'+opt]=(z.read,opt+'/public/selected')
 count=0
 for name,(reader,prefix) in contexts.items():
  for kind in ['full','cold']:
   path=LogicalPath(reader,prefix+'/'+kind+'/original')/'energy08-trace.txt';fresh=auditor.audit(path);assert fresh.pop('actual_source_auditor')==actor;old=copy.deepcopy(q['contexts'][name][kind]);assert old.pop('actual_source_auditor')==q['actual_metadata_authority'];assert same(fresh,old);count+=fresh['frames']
   if kind=='full':assert same(control(path),q['controls'][name])
 assert count==9228 and len(contexts)==6
 # Preserve the complete strict-bit observations; numeric classification adds no tolerance.
 assert len(d['comparisons'])==len(v['comparisons'])==14 and same(d['contexts'],v['contexts'])
 for name,old in d['comparisons'].items():
  new=v['comparisons'][name];assert same({k:x for k,x in new.items() if k not in ['groups','numeric_comparison_role']},{k:x for k,x in old.items() if k!='groups'})
  for key,row in old['groups'].items():assert same({k:new['groups'][key][k] for k in row},row)
 for name in ['local-O0--local-O2--full','local-O0--local-O2--cold','Windows-O0--Windows-O2--full','Windows-O0--Windows-O2--cold']:
  c=v['comparisons'][name];assert c['groups']['request']['numerically_unequal_exact_time_step_pairs']==0 and c['groups']['request']['signed_zero_only_unequal_pairs']==c['exact_time_step_pairs']
  for key in ['surface','response/temperature','response/residual']:assert c['groups'][key]['unequal_exact_time_step_pairs']==0
 for name in ['Windows-O0--Ubuntu-O0--full','Windows-O2--Ubuntu-O2--full']:
  c=v['comparisons'][name];word=c['groups']['request']['first_numerically_unequal_value']['word'];assert word['path']=='request/water1/12' and word['ordered_binary64_word_distance']==1 and c['first_ordinal_timeline_divergence']['index']==130
 return dict(status='CURRENT109_AFFECTED_PUBLIC_LOCAL_CELL_OPERATOR_SOLUTION_REPORTED_LEDGER_SOIL_PREFIX_AND_IMMUTABLE_PROFILE_ROLES_PASS',local_cell_qualification=q,current_affected_actual_cell_books_recomputed=True,current_binding_rechecked_at=actor,current_accepted_auditor_and_reference_literal=True,actual_soil_frames=9228,actual_control_refusals=6,diagnostic_profile_pairs=7,diagnostic_full_cold_sequence_pairs=14,original_strict_bits_preserved_in_additive_numeric_diagnosis=True,Windows_O0_O2_request_bit_differences_observed_signed_zero_only_for_this_case=True,cross_host_first_nonzero_actual_water1_difference_cell_zero_based=12,cross_host_first_nonzero_actual_water1_difference_ULP=1,cross_host_first_full_timeline_divergence_index=130,complete_operator_and_caller_state_equality_established=False,source_level_cause='NOT_ESTABLISHED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
