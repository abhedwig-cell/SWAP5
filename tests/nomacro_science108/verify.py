"""Composed current finite-canopy callback/private/energy owner; pure readers."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:]=[str(R)]+[p for p in sys.path if Path(p or '.').resolve()!=Path(__file__).resolve().parent and Path(p or '.').resolve()!=R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science108.current_scope import check,tree,META,expected_custody
from tests.nomacro_science108.evidence import previous107,selected
SEAL='99a89314c0550c363efc0e0ce53b7291be05c362'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current108 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science108/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current108 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();pins=expected_custody();past=previous107(pins['unchanged_science107_metadata_admission']);science=selected(pins);actor=git('rev-parse','HEAD').decode().strip();assert science.pop('current_binding_rechecked_at')==actor;science['current_binding_rechecked']=True
 assert len(science['contexts'])==6 and science['original_native_regular_members_read']==4494 and science['current_public_runtime_and_own_cold_for_controlled_case_qualified'] and science['current_public_bundle_n34_private_restore_qualified']
 assert science['native_exact_pairs']==14 and science['native_unequal_pairs']==16 and not science['universal_cross_host_bitwise_qualified']
 assert past['source_controls_per_actor']==66 and past['metadata_controls_per_actor']==10 and past['original106_prefix_books']==6140

 r=dict(status='CURRENT108_PUBLIC_FULL_COLD_DECLARED_ENERGY_PRIVATE_B1_RESTORE_AND_LITERAL_PRESERVATION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical107=past,current_selected108=science,functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',local_residues='UNCHANGED105_106_PLUS_CURRENT_SIX_CONTEXT_REAL_FINITE_CANOPY_CALLBACK_COMPLETE_DECLARED_PREFIX_ENERGY_AND_PRIVATE_STATE',full_energy='CURRENT_DECLARED_WARM_SOIL_LIQUID_GAS_SOLID_SENSIBLE_MASSLESS_SKIN_LEAF_AND_FINITE_CANOPY_LIQUID_HEAT_ACTUAL_EXTERNAL_PORTS_INTERNAL_ROOT_CANCELLATION_BOUNDED_CONTROLLED_PUBLIC_FULL_AND_OWN_COLD',internal_rollback='SELECTED_GENERATED_FINITE_CANOPY_NUMERIC_B1_CALLBACK_PRIVATE_TRANSACTION_QUALIFIED_NO_EXTERNAL_REFUSAL_TO_RETRY_RESTORE',canonical_admitted=False,bounded_finite_canopy_callback_private_rollback_qualified=True,bounded_finite_canopy_callback_complete_declared_energy_qualified=True,public_E24_runtime_build_or_period_qualified=True,public_E24_runtime_restart_composition_qualified=True,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,cold_process_private_memory_equality=False,automatic_CLI_internal_retry_claimed=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_unequal_and_operator_roles_preserved=True,original107_checkout_and_CRLF_reader_failures_preserved=True,zero_rain_NOT_APPLICABLE_not_scientific_PASS=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
