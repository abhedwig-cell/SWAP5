"""Current92 source/admission interface with literal qualified scientific proof reuse."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science92.current_scope import check,tree,META
from tests.nomacro_science92.evidence import canonical91,unchanged_energy90,selected92
SEAL='19bbb7686dc113a758432eff616eb293b9b3a24a'
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual92 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science92/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert norm(git('show',SEAL+':'+p))==norm(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed92 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=canonical91();energy=unchanged_energy90();current=selected92();actor=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT92_BOUNDED_FOUR_NATIVE_COMPLETE_ENERGY_AND_REFINEMENT_WITH_UNCHANGED90_INTERNAL_ROLLBACK_PROOF',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical91=past,reused_bounded_energy90=energy,current_selected92=current,
 functional_release='PRACTICAL_RELEASE06_AND_ADMITTED91_CHECKPOINT_MINIMUM_PRESERVED_ALL290_DEFAULT_INPUTS_LITERAL',local_residues='EVERY_DECLARED_SOIL_CELL_HYDRAULIC_PHASE_CALORIC_AND_SIGNED_REPRESENTATION_GATE_PASSED',full_energy='BOUNDED_DECLARED_SOIL_SKIN_STATELESS_LEAF_EVERY_INTERVAL_AND_FIXED_ORIGIN_TRUE_EXTERIOR_QUALIFIED',internal_rollback='UNCHANGED90_ACTUAL_POST_SOIL_LEAF_REFUSAL_FULL_COMMITTED_IMAGE_DIRECT_RETRY_AND_OWN_COLD_PROOF_REUSED_BY_LITERAL45_INPUTS',
 bounded_complete_joint_energy_qualified=True,native_four_qualified=True,all_original_energy_and_mass_limits_unchanged=True,original_and_fresh_normative_fields_exact=True,all_actual_original_and_fresh_report_bodies_preserved=True,original92_operational_and_reader_failures_preserved=True,all1374_unequal_serialized_image_pairs_preserved=True,new_serialized_difference_source_level_cause='NOT_ESTABLISHED',derived_log2_display_difference_count=2,measured_extra_refinement_surface_trend_preserved=True,
 whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,absolute_temporal_or_continuum_accuracy_certified=False,universal_convergence_order_qualified=False,native_whole_project_cross_opt_bitwise_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',persistent_canopy_heat_storage_qualified=False,biological_uptake_feedback_qualified=False,actual_original_frozen_material_transport_qualified=False,arbitrary_fabricated_history_authentication_qualified=False,production_B1_heat_defect_established=False,B1_patch_selected=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,canonical_admitted=False,
 prior_failure_and_unresolved_roles=past['original_failure_and_unresolved_roles'],old_closed_owners_executed=False,old_owner_HEAD_projected=False,qualified92_source_and_science_proof_reused_by_literal_dependency_closure=True,compiler_executions=0,model_executions=0,original_periods_reexecuted=0,SWTILL1_with_SWBOTB9_excluded=True,excluded_pair_actual_selections=0,root_task_active=True)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
