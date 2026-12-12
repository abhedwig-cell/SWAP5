"""Current89 composed owner: literal production and active-root workspace reconstruction."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science89.current_scope import check,tree
from tests.nomacro_science89.evidence import canonical88,selected89
SEAL='25a69cdbab63a2d4a527388cbd07c96ec724b066'
META={'integration/nomacro-science89/'+n for n in ['STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']}

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Freeze actual89 candidate before admission'
 before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for path,entry in now.items():
  if path in META:continue
  if path=='tests/nomacro_science89/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
   assert normalize(git('show',SEAL+':'+path))==normalize(git('show','HEAD:'+path))
  else:assert entry==before[path],('changed sealed current89 source or scientific owner',path)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();past=canonical88();leaf=selected89();actual=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT89_BOUNDED_RETAINED_SOIL_SKIN_COLD_LIQUID_ROOT_WARM_DRY_LEAF_COMPLETE_ENERGY',actual_head=actual,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical88=past,current_selected89_leaf=leaf,
 functional_release='PRACTICAL_RELEASE06_RETAINED_ALL_PRIOR_SOURCE_APP_REFERENCE_AND290_DEFAULT_COMPILE_ENTRIES_LITERAL',
 local_residues='QUALIFIED_SELECTED_RIGID_FROZEN_MIXED_N2_EVERY_CELL_PLUS_KNOWN_COLD_LIQUID_ROOT_WARM_DRY_LEAF',
 full_energy='QUALIFIED_BOUNDED_RETAINED_SOIL_SKIN_STATELESS_LEAF_COMPOSITION_INTERVAL_AND_FIXED_ORIGIN_TRUE_EXTERIOR',
 internal_rollback='UNCHANGED86_88_SAME_WORKSPACE_PROOF_REUSED_PLUS_REAL89_TYPED_REFUSALS_REQUEST_PRESERVATION_AND_EXACT_DIRECT_RETRY',
 bounded_retained_soil_skin_stateless_leaf_composition_qualified=True,native_four_qualified=True,persistent_joint_worker_qualified=False,whole_crop_energy_qualified=False,
 original_default_B1_heat_source_unchanged=True,production_B1_heat_defect_established=False,production_default_heat_repair_selected=False,all_original_energy_and_mass_limits_unchanged=True,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',actual_original_frozen_material_transport_qualified=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,general_release_ready=False,native_whole_project_cross_opt_bitwise_qualified=False,absolute_continuum_accuracy_certified=False,canonical_admitted=False,
 old_closed_owners_executed=False,old_owner_HEAD_projected=False,unmodified_old_full_periods_repeated=False,SWTILL1_with_SWBOTB9_excluded=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 ca=past['actual_code_admission'];r['prior_failure_and_unresolved_roles']=dict(ca['prior_failure_and_unresolved_roles'])
 r['prior_failure_and_unresolved_roles'].update({k:v for k,v in ca.items() if any(t in k.lower() for t in ['original','unresolved','censor','short76','retained76','later_native74']) and k!='prior_failure_and_unresolved_roles'})
 r['prior_failure_and_unresolved_roles']['original88_native_residual_differences']=past['unchanged_selected88_evidence']['original_native_residual_diagnostic_differences']
 roles=r['prior_failure_and_unresolved_roles'];assert roles['original71_runtime_failure_cause']=='UNRESOLVED_NOT_REPRODUCED' and roles['unresolved_short_fields']==11 and roles['unresolved_long_fields']==9
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
