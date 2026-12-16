"""Inherit sealed109 reports literally; only the affected110 views are recomputed."""
import hashlib,json
from tests.nomacro_science71.git_bytes import RetainedArchive
from tests.nomacro_science110.fresh import selected

def previous109(pin):
 meta=RetainedArchive(pin);code=RetainedArchive(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2088 and ca['M']==ma['P']=='9b59fdae8fa2cd5dc1994375ba371c4dd28445a2' and ma['M']=='dd7c2283dc603f8f0fe4c389eee7660d19447c16' and ma['PR']==2089 and ca['canonical_admitted'] is True
 assert ca['hard_guard_observed_tool_chunk']=='b6f7e4' and ma['hard_guard_observed_tool_chunk']=='e310c0' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 reports=[]
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  r=json.loads(code.read(actor+'109.json'));assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT109.bin'),ca[actor],ca['actual_tree']);assert json.loads(code.read(actor+'_CONTROLS109.json'))['count']==83
  r.pop('actual_head');r['scope'].pop('actual_head');reports.append(r)
  m=json.loads(meta.read('METADATA_'+actor+'_SCOPE109_V1.json'));assert m['actual_metadata_head']==ma[actor] and m['code_M']==ca['M'] and not m['sealed_code_or_science_owner_executed'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS109_V1.json'))['count']==10;commit(meta.read('METADATA_'+actor+'_RAW_COMMIT109.bin'),ma[actor],ma['actual_tree'])
 assert reports[0]==reports[1]==reports[2] and ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M']
 science=reports[0]['current_selected109'];past=reports[0]['actual_retained_canonical108'];assert science['actual_soil_frames']==9228 and science['actual_control_refusals']==6 and science['original_strict_bits_preserved_in_additive_numeric_diagnosis']
 assert past['source_controls_per_actor']==81 and past['metadata_controls_per_actor']==10 and past['original108_public_full_cold_energy_and_private_restore_qualified'] and past['original106_prefix_books']==6140
 return dict(status='ACTUAL109_CODE_METADATA_SIGNATURES_AND_IMMUTABLE_LITERAL_DEPENDENCY_INHERITANCE',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success']},metadata_admission=ma,source_controls_per_actor=83,metadata_controls_per_actor=10,original109_soil_frames=9228,original109_active_controls=6,original108_full_cold_finite_canopy_N34_private_qualified=True,original108_native_exact_pairs=14,original108_native_unequal_pairs=16,original106_prefix_books=6140,original106_active_controls=68,original106_zero_rain_NOT_APPLICABLE=4,immutable_prior_qualified_reports_read_and_compared_under_literal_current_source=True,original_unequal_signed_zero_failure_censor_negative_and_operator_roles_unchanged=True,source_level_cause='NOT_ESTABLISHED',old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)
