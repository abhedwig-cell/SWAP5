"""Current composed original full-profile and prescribed-heat source/science admission."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science101.current_scope import check,tree,META
from tests.nomacro_science101.evidence import canonical99,selected100,selected101
SEAL='80f56e2482f68cc1a79c4de9547634ccf0b71ccc'
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual composed101 owner before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science101/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert norm(git('show',SEAL+':'+p))==norm(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed composed101 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=canonical99();profiles=selected100();heat=selected101();actor=git('rev-parse','HEAD').decode().strip()
 assert profiles['accepted_callbacks']==heat['accepted_callbacks']==1368 and profiles['unequal_binary_pairs']==2288 and heat['unequal_binary_pairs']==2320 and heat['real_missing_heat_refusals']==36
 assert past['reused_bounded_science98']['original_full_CLI_periods_censored']==6 and past['reused_bounded_science98']['completed_calendar_days']==0 and past['reused_bounded_science92']['six_context_unequal_image_pairs']==1374 and past['reused_bounded_energy90']['unchanged_actual_physical_compile_inputs']==45
 r=dict(status='CURRENT101_ORIGINAL_FULL_PROFILES_PRESCRIBED_HEAT_SENSIBLE_ENERGY_NATIVE_CONTINUATION_AND_TWO_REAL_REFUSAL_SCOPED_ROLLBACK_WITH_UNCHANGED_PRIOR_ADMISSION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical99=past,current_selected100=profiles,current_selected101=heat,prior_failure_censor_and_unresolved_roles=past['original_failure_censor_and_unresolved_roles'],functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED_ALL290_DEFAULT_INPUTS_LITERAL',local_residues='STRICT_ORIGINAL97_WATER_AND_EVERY_CELL_TRUE_STOCK_PORT_CORRECTION_FOR_ADDITIONAL_FULL_WARM_PROFILES_AND_PRESCRIBED_HEAT',full_energy='SAME_FIXED_ORIGINAL_ORIGIN_DECLARED_SOIL_SENSIBLE_ENERGY_WITH_ORIGINAL_PRESCRIBED_HEAT_ACROSS_FULL_AND_NATIVE_COLD_PERIODS_PLUS_UNCHANGED92_PHASE_SOIL_SKIN_STATELESS_LEAF_PROOF',internal_rollback='REAL_WATER_AND_MISSING_HEAT_REFUSALS_AFTER_FOUR_ACCEPTANCES_DECLARED352_PUBLIC_WORDS_AND_COMPLETE_DIRECT_RETRY_EXACT_PLUS_UNCHANGED90_COMMITTED_IMAGE_COLD_PROOF',canonical_admitted=False,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,public_B1_correction_qualified=False,general_release_ready=False,universal_private_rollback_qualified=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_and_unresolved_roles_preserved=True,all_unequal_serialized_bytes_preserved=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_original_periods_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
