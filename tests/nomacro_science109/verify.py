"""Current composed read-only local-cell/energy owner; no closed owner replay."""
import argparse,json,re,sys
from decimal import Decimal as D
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:]=[str(R)]+[p for p in sys.path if Path(p or '.').resolve()!=Path(__file__).resolve().parent and Path(p or '.').resolve()!=R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science109.current_scope import check,tree,META,expected_custody
from tests.nomacro_science109.evidence import previous108,selected
SEAL='8f607a9247a6d63e88ea959e4c3a2c67662758ad'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current109 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science109/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current109 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();pins=expected_custody();past=previous108(pins['unchanged_science108_metadata_admission']);science=selected(pins);actor=git('rev-parse','HEAD').decode().strip();assert science.pop('current_binding_rechecked_at')==actor;science['current_binding_rechecked']=True;q=science['local_cell_qualification']
 assert science['actual_soil_frames']==9228 and science['actual_control_refusals']==6 and len(q['contexts'])==6 and D(q['maximum_cell_J_cm2'])<=D('1e-9') and D(q['maximum_temperature_error_K'])<=D('1e-10') and D(q['maximum_soil_prefix_J_cm2'])<=D('1e-9')
 assert past['source_controls_per_actor']==81 and past['metadata_controls_per_actor']==10 and past['original108_public_full_cold_energy_and_private_restore_qualified'] and past['original106_prefix_books']==6140 and science['original_strict_bits_preserved_in_additive_numeric_diagnosis']
 r=dict(status='CURRENT109_PUBLIC_LOCAL_CELL_OPERATOR_SOLUTION_REPORTED_LEDGER_SOIL_PREFIX_AND_LITERAL108_PRESERVATION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical108=past,current_selected109=science,functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',local_residues='CURRENT_SIX_PROFILE_PUBLIC_FULL_COLD_100_DIGIT_CELL_OPERATOR_SOLUTION_AND_REPORTED_LEDGER',full_energy='UNCHANGED108_COMPLETE_DECLARED_WARM_SOIL_SKIN_LEAF_FINITE_WATER_PREFIX_PLUS_AFFECTED_INDEPENDENT_SOIL_CELL_COLUMN_AND_PREFIX',internal_rollback='UNCHANGED_ADMITTED108_PUBLIC_N34_PRIVATE_B1_RESTORE_AND_DIRECT_RETRY',canonical_admitted=False,current_public_local_cell_operator_and_soil_prefix_qualified=True,public_E24_runtime_build_or_period_qualified=True,public_E24_runtime_restart_composition_qualified=True,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,cold_process_private_memory_equality=False,automatic_CLI_internal_retry_claimed=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_unequal_signed_zero_and_operator_roles_preserved=True,zero_rain_NOT_APPLICABLE_not_scientific_PASS=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
