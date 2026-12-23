"""Current85 composed owner: literal production plus actual bounded melt energy."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science85.current_scope import check,tree
from tests.nomacro_science85.evidence import canonical84,selected85
SEAL='a8ef9a7019eb38903edd7a93aae9e9933ff51e53'
META={'integration/nomacro-science85/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual85 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science85/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current85 source or scientific owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();past=canonical84();energy=selected85();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT85_BOUNDED_ACTUAL_FROZEN_ROOT_RETENTION_AND_COOLING_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical84=past,current_selected85_frozen_root_complete_energy=energy,
 functional_release='PRACTICAL_RELEASE06_RETAINED_ALL_PRIOR_SOURCE_APP_REFERENCE_AND290_DEFAULT_COMPILE_ENTRIES_ONE_NEW_ISOLATED_READ_ONLY_ROOT_OBSERVER',
 local_residues='QUALIFIED_SELECTED_RIGID_UNSATURATED_FROZEN_N2_ACTUAL_REFERENCE_EVERY_CELL_WITH_INTERNAL_FROZEN_ROOT_RETENTION_AND_COOLING',
 full_energy='QUALIFIED_SELECTED_PERSISTENT_SOIL_LIQUID_ICE_DRY_GAS_AND_MIXED_LIQUID_ICE_SURFACE_SNOW_SUBLIMATION_RETENTION_MELT_EXPORT_AND_PARTIAL_FREEZING_ATMOSPHERE_AND_DECLARED_CONTACTS_PLUS_ACTUAL_PRESCRIBED_ROOT_LIQUID_ENTHALPY_EXTERIOR_ONLY',
 internal_rollback='QUALIFIED_OWN_FULL_ACCEPTED_STATE_ACTUAL_NEWTON_OUTER_HEAT_AND_ACTIVE_GAS_REFUSALS_EXACT_RETRY_STALE_FORGED_AND_COLD_ONLY_PRIOR81_SAME_WORKSPACE_PROOF_REUSED_UNCHANGED',
 bounded_persistent_frozen_root_complete_energy_qualified=True,same_actual_solve_observer_binding_controls_refused=16,additional_solves_for_observer_controls=0,new_isolated_read_only_root_observer_only=True,native_four_qualified=True,bounded_own_accepted_state_refusal_retry_and_cold_qualified=True,
 original_default_B1_heat_source_unchanged=True,production_B1_heat_defect_established=False,production_default_heat_repair_selected=False,all_original_energy_and_mass_limits_unchanged=True,
 inherited_original84_failure_roles_preserved=True,original84_strict_parser_retry_trace_refusal_still_failure=True,inactive_snow_and_zero_mass_export_donors_not_physical_zero=True,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',actual_original_frozen_material_transport_qualified=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,native_whole_project_cross_opt_bitwise_qualified=False,absolute_continuum_accuracy_certified=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,SWTILL1_with_SWBOTB9_excluded=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 ca=past['actual_code_admission'];r['prior_failure_and_unresolved_roles']=dict(ca['prior_failure_and_unresolved_roles'])
 r['prior_failure_and_unresolved_roles'].update({k:v for k,v in ca.items() if any(t in k.lower() for t in ['original','unresolved','censor','short76','retained76','later_native74']) and k!='prior_failure_and_unresolved_roles'})
 roles=r['prior_failure_and_unresolved_roles'];assert roles['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and roles['unresolved_short_fields']==11 and roles['unresolved_long_fields']==9
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
