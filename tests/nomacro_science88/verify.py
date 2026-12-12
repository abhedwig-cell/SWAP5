"""Current88 composed owner: literal production and active-root workspace reconstruction."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science88.current_scope import check,tree
from tests.nomacro_science88.evidence import canonical87,selected88
SEAL='0fba60de144a07a6d34d58dace205a2f6e82dc90'
META={'integration/nomacro-science88/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual88 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science88/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current88 source or scientific owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();past=canonical87();workspace=selected88();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT88_BOUNDED_ROOT_DYNAMIC_POINT_SAME_WORKSPACE_RECONSTRUCTION_WITH_UNCHANGED_ENERGY87',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical87=past,current_selected88_root_workspace=workspace,
 functional_release='PRACTICAL_RELEASE06_RETAINED_ALL_PRIOR_SOURCE_APP_REFERENCE_AND290_DEFAULT_COMPILE_ENTRIES_LITERAL_NO_PRODUCTION_CHANGE',
 local_residues='QUALIFIED_SELECTED_RIGID_FIXED_ICE_N2_ACTUAL_REFERENCE_EVERY_CELL_WITH_ACTIVE_ROOT_AND_DYNAMIC_POINT_SURFACE',
 full_energy='UNCHANGED_BOUNDED_COMPLETE_ENERGY87_QUALIFICATION_REUSED_NO_NEW_HEAT_PERIOD_OR_GLOBAL_PROMOTION',
 internal_rollback='QUALIFIED_SELECTED_ROOT_DYNAMIC_POINT_CHANGED_FAILED_FORCING_SAME_WORKSPACE_DIRECT_RETRY_FULL_DIAGNOSTIC_AND_BASE_PROVIDER_IMAGES_EXACT_WITHIN_PROFILE',
 bounded_root_dynamic_point_same_workspace_reconstruction_qualified=True,native_four_qualified=True,unchanged_complete_energy87_qualification_reused=True,diagnostic_images_not_restart_envelopes=True,
 original_default_B1_heat_source_unchanged=True,production_B1_heat_defect_established=False,production_default_heat_repair_selected=False,all_original_energy_and_mass_limits_unchanged=True,
 original88_reader_import_and_rational_quad_refusals_preserved=True,original88_native_residual_differences_preserved=True,native_diagnostic_bitwise_equal_across_profiles=False,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',actual_original_frozen_material_transport_qualified=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,native_whole_project_cross_opt_bitwise_qualified=False,absolute_continuum_accuracy_certified=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,SWTILL1_with_SWBOTB9_excluded=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 ca=past['actual_code_admission'];r['prior_failure_and_unresolved_roles']=dict(ca['prior_failure_and_unresolved_roles'])
 r['prior_failure_and_unresolved_roles'].update({k:v for k,v in ca.items() if any(t in k.lower() for t in ['original','unresolved','censor','short76','retained76','later_native74']) and k!='prior_failure_and_unresolved_roles'})
 r['prior_failure_and_unresolved_roles']['original88_native_residual_differences']=workspace['original_native_residual_diagnostic_differences']
 r['prior_failure_and_unresolved_roles']['original88_reader_import_and_rational_quad_refusals_preserved']=True
 roles=r['prior_failure_and_unresolved_roles'];assert roles['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and roles['unresolved_short_fields']==11 and roles['unresolved_long_fields']==9
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
