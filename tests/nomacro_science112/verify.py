"""Current composed read-only local-cell/energy owner; no closed owner replay."""
import argparse,json,re,sys
from decimal import Decimal as D
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:]=[str(R)]+[p for p in sys.path if Path(p or '.').resolve()!=Path(__file__).resolve().parent and Path(p or '.').resolve()!=R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science112.current_scope import check,tree,META,expected_custody
from tests.nomacro_science112.evidence import previous111,selected
SEAL='ab5d8432758071e457513681e1e2c1838cd1dba9'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current112 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science112/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current112 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();pins=expected_custody();past=previous111(pins['unchanged_science111_metadata_admission']);science=selected(pins);actor=git('rev-parse','HEAD').decode().strip()
 assert len(science['contexts'])==6 and science['actual_selected_thermal_prefixes']==25172 and science['actual_selected_export_prefixes']==36 and science['actual_private_managed_refusals']==24 and science['actual_invalid_private_import_refusals']==36 and science['actual_native_omitted_restore_reader_controls']==4
 assert past['source_controls_per_actor']==255 and past['metadata_controls_per_actor']==10 and past['original111_thermal_prefixes']==16972 and past['original111_active_interpretation_refusals']==80 and past['original111_zero_export_NOT_APPLICABLE_nonPASS']==16
 r=dict(status='CURRENT112_EXPLICIT_E26_SIX_PROFILE_DECLARED_ENERGY_PRIVATE_B1_EXPORT_OWNER_OLD_CALLER_COLD_AND_LITERAL_CURRENT111_PRESERVATION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical111=past,current_selected112=science,functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',local_residues='INHERITED_CURRENT110_LOCAL_CELL_OPERATOR_AND_UNCHANGED_E26_LOCAL_STEP_EVENT_CHECKS',full_energy='CURRENT_EXPLICIT_FINITE_RUTTER_E26_ALL_THERMAL_AND_COMPLETED_EXPORT_FIXED_ORIGIN_PREFIXES_PLUS_UNCHANGED_ADMITTED_CURRENT110_WARM_AND_ORIGINAL111_OBSERVATION',internal_rollback='CURRENT_EXPLICIT112_SAME_PROCESS_N34_PRIVATE_B1_AND_COMPLETE204_BYTE_EXPORT_OWNER_ONLY',canonical_admitted=False,current_explicit112_E26_runtime_qualified=True,strict_private_explicit112_E26_B1_rollback_qualified=True,production_default_E26_modified=False,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,cold_process_private_memory_equality=False,automatic_CLI_internal_retry_claimed=False,universal_cross_host_bitwise_qualified=False,all_prior_failure_censor_unequal_signed_zero_and_operator_roles_preserved=True,zero_export_NOT_APPLICABLE_not_scientific_PASS=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
