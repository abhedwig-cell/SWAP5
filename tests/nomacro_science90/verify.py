"""Current90 composed owner: literal production and active-root workspace reconstruction."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science90.current_scope import check,tree
from tests.nomacro_science90.evidence import canonical89,selected90
SEAL='25a9cf691e99de372cc3d4919a87be1bd3206b7b'
META={'integration/nomacro-science90/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual90 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science90/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current90 source or scientific owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();past=canonical89();joint=selected90();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT90_BOUNDED_PERSISTENT_JOINT_SOIL_SKIN_KNOWN_COLD_ROOT_WARM_STATELESS_LEAF_COMPLETE_ENERGY_AND_COLD_REFUSAL_RETRY',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical89=past,current_selected90_joint=joint,
 functional_release='PRACTICAL_RELEASE06_RETAINED_ALL_PRIOR_SRC_APP_REFERENCE_AND290_DEFAULT_COMPILE_INPUTS_LITERAL',
 local_residues='QUALIFIED_SELECTED_RIGID_FROZEN_MIXED_N2_EVERY_CELL_WITH_ACTUAL_ROOT_AND_DECLARED_LEAF',
 full_energy='QUALIFIED_BOUNDED_PERSISTENT_JOINT_SOIL_SKIN_STATELESS_LEAF_INTERVAL_AND_FIXED_ORIGIN_TRUE_EXTERIOR',
 internal_rollback='QUALIFIED_ACTUAL_POST_SOIL_LEAF_REFUSAL_FULL_JOINT_COMMITTED_IMAGE_UNCHANGED_DIRECT_RETRY_AND_OWN_CHAINED_COLD_EXACT',
 bounded_persistent_joint_soil_skin_stateless_leaf_worker_qualified=True,native_four_qualified=True,whole_crop_energy_qualified=False,persistent_canopy_heat_storage_qualified=False,biological_uptake_feedback_qualified=False,arbitrary_fabricated_history_authentication_qualified=False,
 original_default_B1_heat_source_unchanged=True,production_B1_heat_defect_established=False,production_default_heat_repair_selected=False,all_original_energy_and_mass_limits_unchanged=True,
 original90_reader_hot_cold_diagnostic_binding_assertion_failure_preserved=True,original90_retainer_locator_refusal_preserved=True,publisher_host_match_observation_not_scientific_identity=True,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',actual_original_frozen_material_transport_qualified=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,native_whole_project_cross_opt_bitwise_qualified=False,absolute_continuum_accuracy_certified=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_separate_baseline_periods_repeated=False,SWTILL1_with_SWBOTB9_excluded=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 ca=past['actual_code_admission'];r['prior_failure_and_unresolved_roles']=dict(ca['prior_failure_and_unresolved_roles'])
 r['prior_failure_and_unresolved_roles'].update({k:v for k,v in ca.items() if any(t in k.lower() for t in ['original','unresolved','censor','short76','retained76','later_native74']) and k!='prior_failure_and_unresolved_roles'})
 r['prior_failure_and_unresolved_roles']['original89_unselected_FSI35_lineage_failure']=ca['original89_unselected_FSI35_lineage_failure']
 r['prior_failure_and_unresolved_roles']['original90_reader_hot_cold_diagnostic_binding_failure_preserved']=True
 r['prior_failure_and_unresolved_roles']['original90_retainer_locator_refusal_preserved']=True
 roles=r['prior_failure_and_unresolved_roles'];assert roles['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and roles['unresolved_short_fields']==11 and roles['unresolved_long_fields']==9
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
