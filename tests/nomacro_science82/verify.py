"""Current82 composed owner: literal production plus actual bounded melt energy."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science82.current_scope import check,tree
from tests.nomacro_science82.evidence import canonical81,selected82
SEAL='c234648d8d65730ca4cdad38699e8fcffd301af0'
META={'integration/nomacro-science82/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual82 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science82/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current82 source or scientific owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();past=canonical81();energy=selected82();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT82_BOUNDED_ACTUAL_MELT_DELIVERY_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical81=past,current_selected82_melt_delivery_complete_energy=energy,
 functional_release='PRACTICAL_RELEASE06_RETAINED_LITERAL_PRODUCTION_APP_REFERENCE_AND_ALL290_CURRENT_DEFAULT_COMPILE_ENTRIES',
 local_residues='QUALIFIED_SELECTED_RIGID_UNSATURATED_FROZEN_N2_ACTUAL_REFERENCE_EVERY_CELL_WITH_INTERNAL_MELT_DELIVERY',
 full_energy='QUALIFIED_SELECTED_PERSISTENT_SOIL_LIQUID_ICE_DRY_GAS_AND_ICE_SKIN_SNOW_SUBLIMATION_MELT_INTERNAL_TRANSFER_ATMOSPHERE_AND_DECLARED_CONTACTS_ONLY',
 internal_rollback='QUALIFIED_OWN_FULL_ACCEPTED_STATE_ACTUAL_NEWTON_AND_OUTER_HEAT_REFUSALS_EXACT_RETRY_STALE_FORGED_AND_COLD_ONLY_PRIOR81_SAME_WORKSPACE_PROOF_REUSED_UNCHANGED',
 bounded_persistent_melt_delivery_complete_energy_qualified=True,native_four_qualified=True,bounded_own_accepted_state_refusal_retry_and_cold_qualified=True,
 original_default_B1_heat_source_unchanged=True,production_B1_heat_defect_established=False,production_default_heat_repair_selected=False,all_original_energy_and_mass_limits_unchanged=True,
 original_sign_protocol_refusal_still_failure=True,original_successful_pilot_model_and_trailing_builder_failure_distinguished=True,original_first_reader_NameError_preserved=True,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',actual_original_frozen_material_transport_qualified=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,native_whole_project_cross_opt_bitwise_qualified=False,absolute_continuum_accuracy_certified=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,SWTILL1_with_SWBOTB9_excluded=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 ca=past['actual_code_admission'];r['prior_failure_and_unresolved_roles']={k:v for k,v in ca.items() if any(t in k.lower() for t in ['original','unresolved','censor','short76','retained76','later_native74'])}
 assert ca['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and ca['unresolved_short_fields']==11 and ca['unresolved_long_fields']==9
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
