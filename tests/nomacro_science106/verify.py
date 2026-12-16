"""Composed original finite-canopy all-prefix energy owner; no models/compilers."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science106.current_scope import check,tree,META,expected_custody
from tests.nomacro_science106.evidence import previous105,selected
SEAL='3ed3a2f351b62d5444facaae15718f4e461fd61b'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current106 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science106/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current106 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();pins=expected_custody();past=previous105(pins);science=selected(pins);actor=git('rev-parse','HEAD').decode().strip()
 assert science.pop('current_binding_rechecked_at')==actor;science['current_binding_rechecked']=True
 assert science['total_prefixes']==6140 and science['fresh_original_sequences_reaudited']==8 and science['fresh_active_interpretation_refusals']==68 and science['fresh_zero_rain_NOT_APPLICABLE_roles']==4 and science['fresh_original_regular_members_read_and_hashed']==4140 and science['zero_rain_controls_scientific_PASS'] is False
 assert science['original_profile_current_runtime_qualified'] is False and science['private_E24_B1_rollback_qualified'] is False and science['new_water_production_qualification_claimed'] is False
 assert past['unchanged_current105_six_context_private_and_energy_proofs_rechecked'] and past['unchanged105_independent_energy_controls']==42 and past['unchanged105_independent_private_controls']==24 and past['unchanged105_literal_public_file_comparisons']==396 and past['unchanged102_public_thermal_callback_words']==15250
 r=dict(status='CURRENT106_ORIGINAL_FINITE_CANOPY_ALL_PREFIX_COMPLETE_ENERGY_LIQUID_DIAGNOSTIC_AND_ACTUAL_UNCHANGED105_PRIVATE_B1_ADMISSION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical105=past,current_selected106=science,functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED_ALL290_DEFAULT_INPUTS_AND_ALL_APP_SRC_REFERENCE_LITERAL',local_residues='UNCHANGED_CURRENT105_LOCAL_ENERGY_AND_PRIVATE_THERMAL_PROOFS_PLUS_ORIGINAL_FINITE_CANOPY_LOCAL_AND_FIXED_ORIGIN_ENERGY_AND_LIQUID_DIAGNOSTIC',full_energy='ORIGINAL_DECLARED_WARM_SOIL_LIQUID_GAS_SOLID_SENSIBLE_MASSLESS_SKIN_LEAF_AND_FINITE_CANOPY_LIQUID_SENSIBLE_WITH_ALL_EXTERNAL_PORTS_AND_INTERNAL_ROOT_CANCELLATION',internal_rollback='UNCHANGED_CURRENT105_EXPLICIT_PRIVATE_NUMERIC_B1_SAME_PROCESS_TRANSACTION_ONLY_NO_NEW_E24_PRIVATE_OR_GLOBAL_PROMOTION',canonical_admitted=False,bounded_original_finite_canopy_prefix_energy_qualified=True,original_profile_current_runtime_qualified=False,private_E24_B1_rollback_qualified=False,new_water_production_qualification_claimed=False,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,cold_process_private_memory_equality=False,automatic_CLI_internal_retry_claimed=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_unequal_and_operator_roles_preserved=True,first_original_non_discriminating_control_roles_preserved=True,zero_rain_controls_NOT_APPLICABLE_not_scientific_PASS=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
