"""Current composed root/soil sensible source/science owner; zero model executions."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science103.current_scope import check,tree,META,expected_custody
from tests.nomacro_science103.evidence import previous102,selected
SEAL='ae2f3676279f0f9b7ed7fc831fd04f5216c8c573'
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current103 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science103/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current103 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();pins=expected_custody();past=previous102(pins);science=selected(pins);n=science['retained_independent_qualification'];actor=git('rev-parse','HEAD').decode().strip()
 assert n['native_four_qualified'] and len(n['contexts'])==6 and n['producer_control_observations']==36 and n['independent_native_control_rechecks']==24 and n['native_unequal_pairs']==16 and n['unequal_frame_pairs']==2896 and n['unpaired_frames']==400
 old=past['reused_bounded_public102'];assert old['full_declared_image_words']==15250 and old['real_water_refusals']==old['real_missing_heat_refusals']==6 and old['unequal_native_pairs']==16 and old['unequal_trace_frame_pairs']==1248 and old['unpaired_trace_frames']==16
 r=dict(status='CURRENT103_ACTUAL_ACTIVE_ROOT_PUBLIC_SOIL_SENSIBLE_ENERGY_NATIVE_COLD_OUTER_TRANSACTIONS_WITH_UNCHANGED102_CALLBACK_AND_PRIOR_ADMISSION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical102=past,current_selected103=science,functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED_ALL290_DEFAULT_INPUTS_LITERAL',local_residues='TRUE_CELL_AND_FIXED_ORIGINAL_ORIGIN_WATER_WITH_INDEPENDENT_PRESCRIBED_DEMAND_AND_ORIGINAL_DAILY_ROOT_EVAPORATION_RECEIPTS',full_energy='COMPLETE_DECLARED_PUBLIC_SOIL_LIQUID_GAS_SOLID_SENSIBLE_STOCKS_AND_PORTS_WITH_ACTUAL_ROOT_EXPORT_AND_PRESCRIBED_HEAT',internal_rollback='UNCHANGED_ACTUAL102_15250_PUBLIC_THERMAL_WATER_LOOKUP_WORD_REFUSAL_PROOF_REUSED_ONLY_NO_PRIVATE_ROOT_OR_FULL_COUPLED_WATER_PROMOTION',canonical_admitted=False,bounded_public_active_root_soil_energy_profile_qualified=True,biomass_growth_qualification_claimed=False,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,automatic_CLI_internal_retry_claimed=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_and_unresolved_roles_preserved=True,all_unequal_and_unpaired_observations_preserved=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
