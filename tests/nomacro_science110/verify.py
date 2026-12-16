"""Current composed read-only local-cell/energy owner; no closed owner replay."""
import argparse,json,re,sys
from decimal import Decimal as D
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:]=[str(R)]+[p for p in sys.path if Path(p or '.').resolve()!=Path(__file__).resolve().parent and Path(p or '.').resolve()!=R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science110.current_scope import check,tree,META,expected_custody
from tests.nomacro_science110.evidence import previous109,selected
SEAL='ded8479ec48e12dbcd1261903962521ebed57aae'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current110 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science110/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current110 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();pins=expected_custody();past=previous109(pins['unchanged_science109_metadata_admission']);science=selected(pins['selected110']);actor=git('rev-parse','HEAD').decode().strip()
 assert len(science['contexts'])==18 and science['actual_selected_prefixes']==26734 and science['actual_private_managed_refusals']==54 and science['actual_invalid_private_import_controls']==108 and len(science['actual_compiler_profiles'])==3
 assert past['source_controls_per_actor']==83 and past['metadata_controls_per_actor']==10 and past['original109_soil_frames']==9228 and past['original108_full_cold_finite_canopy_N34_private_qualified'] and past['original106_prefix_books']==6140
 r=dict(status='CURRENT110_EIGHTEEN_WARM_PUBLIC_DECLARED_ENERGY_LOCAL_CELL_REFERENCE_ALLOCATED_B1_PRIVATE_ROLLBACK_AND_LITERAL_PRIOR_PRESERVATION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical109=past,current_selected110=science,functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',local_residues='CURRENT_EIGHTEEN_PROFILE_FULL_COLD_100_DIGIT_CELL_OPERATOR_SOLUTION_AND_REPORTED_LEDGER',full_energy='CURRENT_DECLARED_WARM_SOIL_SKIN_MASSLESS_LEAF_INSTANTANEOUS_INTERCEPTION_PREFIX_PLUS_UNCHANGED_ADMITTED_FINITE_CANOPY',internal_rollback='CURRENT_BARE_BRADEN_GASH_PUBLIC_OBJECT_N3_ALLOCATED_ORIGINAL_TABLE_PRIVATE_RESTORE_AND_DIRECT_RETRY_PLUS_UNCHANGED_N34_FINITE_CANOPY',canonical_admitted=False,current_warm_declared_energy_and_private_profiles_qualified=18,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,cold_process_private_memory_equality=False,automatic_CLI_internal_retry_claimed=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_unequal_signed_zero_and_operator_roles_preserved=True,zero_or_nondiscriminating_ports_NOT_APPLICABLE_not_scientific_PASS=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
