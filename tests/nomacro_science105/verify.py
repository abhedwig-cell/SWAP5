"""Composed warm numeric B1 private transaction and full declared soil/skin owner."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science105.current_scope import check,tree,META,expected_custody
from tests.nomacro_science105.evidence import previous104,selected
SEAL='80bdf1207fe583af2211e7e3468b646f92db561a'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current105 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science105/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current105 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();pins=expected_custody();past=previous104(pins);science=selected(pins);actor=git('rev-parse','HEAD').decode().strip()
 assert science.pop('current_binding_rechecked_at')==actor;science['current_binding_rechecked']=True
 assert science['native_four_qualified'] and len(science['contexts'])==6 and science['independent_energy_controls']==42 and science['independent_private_controls']==24 and science['public_literal_file_comparisons']==396 and science['native_unequal_pairs']==16 and science['unequal_frame_pairs']==2560 and science['unpaired_frames']==0
 assert past['unchanged102_public_thermal_callback_words']==15250 and past['old_closed_owners_executed'] is False
 r=dict(status='CURRENT105_WARM_NUMERIC_B1_PRIVATE_TRANSACTION_FULL_DECLARED_SOIL_BARE_SURFACE_ENERGY_NATIVE_COLD_AND_ACTUAL_PRIOR_ADMISSION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical104=past,current_selected105=science,functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED_ALL290_DEFAULT_INPUTS_LITERAL',local_residues='TRUE_CELL_SKIN_AND_FIXED_ORIGIN_SYSTEM_ENERGY_LIQUID_AND_DRY_GAS_BOOKS',full_energy='COMPLETE_DECLARED_WARM_SOIL_LIQUID_GAS_SOLID_SENSIBLE_AND_MASSLESS_BARE_SURFACE_WITH_ALL_EXTERNAL_RADIATION_AIR_LIQUID_VAPOR_RUNOFF_BOTTOM_AND_RESERVOIR_PORTS',internal_rollback='SELECTED_WARM_NUMERIC_B1_SAME_PROCESS_FULL_PRIVATE_PERSISTENT_WORKSPACE_AND_EXISTING_PUBLIC_THERMAL_IMAGE_RESTORE_WITH_EXACT_VALID_RETRY',explicit_public_private_build_qualified=True,private_B1_allocation_shapes_and_initialization_generation_must_match=True,canonical_admitted=False,bounded_full_declared_soil_surface_energy_profile_qualified=True,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,cold_process_private_memory_equality=False,automatic_CLI_internal_retry_claimed=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_and_unresolved_roles_preserved=True,all_unequal_and_unpaired_observations_preserved=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
