"""Current composed public energy source/science owner; zero model executions."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science102.current_scope import check,tree,META,expected_custody
from tests.nomacro_science102.evidence import previous101,selected
SEAL='f4003382e05246e1c0c4815a4f65697f2e108aa2'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current102 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science102/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current102 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();pins=expected_custody();past=previous101(pins);science=selected(pins);actor=git('rev-parse','HEAD').decode().strip()
 assert science['native_contexts']==4 and science['full_declared_image_words']==15250 and science['real_water_refusals']==science['real_missing_heat_refusals']==6 and science['unequal_native_pairs']==16 and science['unequal_trace_frame_pairs']==1248 and science['unpaired_trace_frames']==16
 old=past['actual_retained_canonical99'];assert old['reused_bounded_science98']['original_full_CLI_periods_censored']==6 and old['reused_bounded_science98']['completed_calendar_days']==0 and old['reused_bounded_science92']['six_context_unequal_image_pairs']==1374 and old['reused_bounded_energy90']['unchanged_actual_physical_compile_inputs']==45
 r=dict(status='CURRENT102_EXPLICIT_PUBLIC_SENSIBLE_ENERGY_WATER_ACCEPTANCE_NATIVE_COLD_AND_REAL_CALLBACK_ROLLBACK_WITH_UNCHANGED_PRIOR_ADMISSION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical101=past,current_selected102=science,functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED_ALL290_DEFAULT_INPUTS_LITERAL',local_residues='SOURCE_BOUND_PRIVATE_WATER_ACCEPTANCE_AND_INDEPENDENT_PRESCRIBED_CLOSED_BOUNDARY_STOCKS_WITH_PUBLIC_CELL_PORT_BOOKS',full_energy='COMPLETE_DECLARED_PUBLIC_SOIL_LIQUID_GAS_SOLID_SENSIBLE_CONTROL_VOLUME_WITH_EXPLICIT_RESERVOIR_AND_PRESCRIBED_HEAT_AT_FIXED_ORIGINAL_ORIGIN',internal_rollback='REAL_WATER_AND_MISSING_HEAT_REFUSALS_AFTER_FOUR_ACCEPTANCES_FULL_PUBLIC_THERMAL_ARRAYS_OBSERVED_WATER_AND_LOOKUP_15250_WORDS_EXACT_COMPLETE_DIRECT_RETRY_OWN_COLD_AND_OUTER_TRANSACTIONS',canonical_admitted=False,bounded_public_energy_profile_qualified=True,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,automatic_CLI_internal_retry_claimed=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_and_unresolved_roles_preserved=True,all_unequal_and_unpaired_observations_preserved=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
