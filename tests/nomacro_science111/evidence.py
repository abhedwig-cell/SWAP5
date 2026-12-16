"""Read actual sealed110 admission reports under literal source inheritance."""
import hashlib,json
from tests.nomacro_science71.git_bytes import RetainedArchive
from tests.nomacro_science111.fresh import selected

def previous110(pin):
 meta=RetainedArchive(pin);code=RetainedArchive(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2090 and ca['M']==ma['P']=='b49080cd3061e458c7b2f868a62898986be6df1b' and ma['M']=='863ce6195a56a8ee204211a6f7e321640dd291d6' and ma['PR']==2091 and ca['canonical_admitted'] is True
 assert ca['hard_guard_observed_tool_chunk']=='b3107e' and ma['hard_guard_observed_tool_chunk']=='789ede' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 reports=[]
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  r=json.loads(code.read(actor+'110.json'));assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT110.bin'),ca[actor],ca['actual_tree']);assert json.loads(code.read(actor+'_CONTROLS110.json'))['count']==119
  r.pop('actual_head');r['scope'].pop('actual_head');reports.append(r)
  m=json.loads(meta.read('METADATA_'+actor+'_SCOPE110_V1.json'));assert m['actual_metadata_head']==ma[actor] and m['code_M']==ca['M'] and not m['sealed_code_or_science_owner_executed'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS110_V1.json'))['count']==10;commit(meta.read('METADATA_'+actor+'_RAW_COMMIT110.bin'),ma[actor],ma['actual_tree'])
 assert reports[0]==reports[1]==reports[2] and ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M']
 s=reports[0]['current_selected110'];assert len(s['contexts'])==18 and s['actual_selected_prefixes']==26734 and s['actual_private_managed_refusals']==54 and s['actual_invalid_private_import_controls']==108
 prior=reports[0]['actual_retained_canonical109'];assert prior['source_controls_per_actor']==83 and prior['metadata_controls_per_actor']==10 and prior['original109_soil_frames']==9228 and prior['original108_full_cold_finite_canopy_N34_private_qualified'] and prior['original106_prefix_books']==6140
 assert not reports[0]['whole_SWAP_energy_qualified'] and reports[0]['historical_scientific_equivalence']=='NOT_QUALIFIED' and not reports[0]['production_default_B1_patch_selected'] and not reports[0]['universal_private_rollback_qualified']
 return dict(status='ACTUAL110_CODE_METADATA_SIGNATURES_AND_IMMUTABLE_LITERAL_DEPENDENCY_INHERITANCE',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success']},metadata_admission=ma,source_controls_per_actor=119,metadata_controls_per_actor=10,original110_warm_profiles=18,original110_selected_prefixes=26734,original110_real_private_refusals=54,original110_invalid_import_refusals=108,actual_retained_prior109=prior,original_unequal_signed_zero_failure_censor_negative_and_operator_roles_unchanged=True,source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)
