"""Current91 composed source/interface owner with explicitly retained90 physics."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science91.current_scope import check,tree,META
from tests.nomacro_science91.evidence import canonical90,unchanged_energy90,selected91
SEAL='0157c084beade3ee817794d5bc72cdbd1973e46c'
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual91 source before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science91/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current91 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=canonical90();energy=unchanged_energy90();gates=selected91();actor=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT91_EARLY_ORIGINAL_THERMAL_CHECKPOINT_DOMAIN_ALIGNMENT_WITH_UNCHANGED_ADMITTED90_COMPLETE_ENERGY_AND_ROLLBACK_PROOF',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical90=past,reused_bounded_energy90=energy,current_selected91_checkpoint=gates,
 functional_release='PRACTICAL_RELEASE06_PRESERVED_ALL290_DEFAULT_COMPILE_INPUTS_LITERAL_UNSUPPORTED_N1_CHECKPOINT_REFUSED_EARLY',
 local_residues='UNCHANGED_QUALIFIED90_PROOF_REUSED_BY_LITERAL_ACTUAL_PHYSICAL_COMPILE_DEPENDENCIES',full_energy='UNCHANGED90_BOUNDED_SOIL_SKIN_STATELESS_LEAF_INTERVAL_AND_FIXED_ORIGIN_TRUE_EXTERIOR_PROOF_RETAINED',internal_rollback='UNCHANGED90_ACTUAL_POST_SOIL_LEAF_REFUSAL_FULL_COMMITTED_IMAGE_DIRECT_RETRY_AND_OWN_COLD_PROOF_RETAINED',
 bounded_checkpoint_domain_alignment_qualified=True,native_four_qualified=True,unchanged_bounded_energy90_qualification_preserved=True,bounded_persistent_joint_soil_skin_stateless_leaf_worker_qualification_preserved=True,all_original_energy_and_mass_limits_unchanged=True,default_B1_heat_equations_unchanged=True,B1_patch_selected=False,production_B1_heat_defect_established=False,original_unsupported_N1_component_failures_preserved=True,original_local_compiler_module_filename_refusal_preserved=True,
 whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',actual_original_frozen_material_transport_qualified=False,persistent_canopy_heat_storage_qualified=False,biological_uptake_feedback_qualified=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,native_whole_project_cross_opt_bitwise_qualified=False,absolute_continuum_accuracy_certified=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,closed90_broad_app_tree_reader_gates_left_literal_not_bypassed=True,arbitrary_fabricated_history_authentication_qualified=False,physical_models_or_original_periods_reexecuted=0,neutral_gate_programs_reexecuted=0,compiler_executions=0,model_executions=0,SWTILL1_with_SWBOTB9_excluded=True,excluded_pair_actual_selections=0,root_task_active=True)
 r['prior_failure_and_unresolved_roles']=past['prior_failure_and_unresolved_roles']
 r['prior_failure_and_unresolved_roles'].update(original91_N1_component_balance_failures=2,original91_discriminating_N2_and_zero_controls=6,original91_full_project_N1_admissibility_NOT_established=True,original91_local_mod_filename_comparison_refused_before_link_and_program=True)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
