"""Read actual sealed111 signatures and science under literal dependency inheritance."""
import hashlib,json
from tests.nomacro_science71.git_bytes import RetainedArchive

def previous111(pin):
 meta=RetainedArchive(pin);code=RetainedArchive(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2092 and ca['M']==ma['P']=='90d259a9dc2e095788b21e6941351e1f87339557' and ma['M']=='1da6c7aa5702ef5db1931b9540a028dfb9dd4f12' and ma['PR']==2093 and ca['canonical_admitted'] is True
 assert ca['hard_guard_observed_tool_chunk']=='f2eddb' and ma['hard_guard_observed_tool_chunk']=='5477eb' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 reports=[]
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  r=json.loads(code.read(actor+'111.json'));assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT111.bin'),ca[actor],ca['actual_tree']);assert json.loads(code.read(actor+'_CONTROLS111.json'))['count']==255
  r.pop('actual_head');r['scope'].pop('actual_head');reports.append(r)
  m=json.loads(meta.read('METADATA_'+actor+'_SCOPE111_V1.json'));assert m['actual_metadata_head']==ma[actor] and m['code_M']==ca['M'] and not m['sealed_code_or_science_owner_executed'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS111_V1.json'))['count']==10;commit(meta.read('METADATA_'+actor+'_RAW_COMMIT111.bin'),ma[actor],ma['actual_tree'])
 assert reports[0]==reports[1]==reports[2] and ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M']
 s=reports[0]['current_selected111'];assert len(s['contexts'])==24 and s['actual_thermal_prefixes']==16972 and s['actual_completed_export_prefixes']==24 and s['active_interpretation_refusals']==80 and s['zero_export_NOT_APPLICABLE_nonPASS']==16
 prior=reports[0]['actual_retained_canonical110'];assert prior['source_controls_per_actor']==119 and prior['metadata_controls_per_actor']==10 and prior['original110_warm_profiles']==18 and prior['original110_selected_prefixes']==26734 and prior['original110_real_private_refusals']==54
 assert not reports[0]['whole_SWAP_energy_qualified'] and reports[0]['historical_scientific_equivalence']=='NOT_QUALIFIED' and not reports[0]['production_default_B1_patch_selected'] and not reports[0]['universal_private_rollback_qualified'] and not reports[0]['strict_private_E26_B1_rollback_qualified']
 return dict(status='ACTUAL111_CODE_METADATA_SIGNATURES_AND_IMMUTABLE_LITERAL_DEPENDENCY_INHERITANCE',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success']},metadata_admission=ma,source_controls_per_actor=255,metadata_controls_per_actor=10,original111_thermal_prefixes=16972,original111_completed_exports=24,original111_active_interpretation_refusals=80,original111_zero_export_NOT_APPLICABLE_nonPASS=16,actual_retained_prior110=prior,original_unequal_signed_zero_failure_censor_negative_and_operator_roles_unchanged=True,source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)
