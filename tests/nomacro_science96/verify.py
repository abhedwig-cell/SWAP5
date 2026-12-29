"""Current96 admission: actual original negatives and bounded corrected energy."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science96.current_scope import check,tree,META,FALSE_FLAGS,TRUE_FLAGS
from tests.nomacro_science96.evidence import canonical94,selected95,selected96,selected94,selected92,unchanged_energy90,diagnostic93
SEAL='a020e9ca6f92455e12f46c0ca58884ff32cf1465'
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual96 owner before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science96/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert norm(git('show',SEAL+':'+p))==norm(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed96 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=canonical94();phase=selected92();rollback=unchanged_energy90();diag=diagnostic93();prior=selected94();original=selected95();corrected=selected96();actor=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT96_ACTUAL_ORIGINAL_WATER_HEAT_NEGATIVES_AND_BOUNDED_CONSERVATIVE_SENSIBLE_CORRECTION_WITH_UNCHANGED92_PHASE_ENERGY_AND90_ROLLBACK',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical94=past,reused_bounded_science92=phase,reused_bounded_energy90=rollback,bounded_readonly_diagnostic93=diag,reused_bounded_closed94=prior,current_selected95=original,current_selected96=corrected,prior_failure_and_unresolved_roles=past['original_failure_and_unresolved_roles'],functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED_ALL290_DEFAULT_INPUTS_LITERAL',local_residues='ACTUAL_ORIGINAL95_EVERY_CELL_CONDUCTION_PASS_WITH_PRESERVED_STRICT_MASS_AND_INVENTORY_NEGATIVES;96_STRICT_WATER_EVERY_CELL_STOCK_PORT_CORRECTION_AND_REAL_MASS_REFUSALS',full_energy='BOUNDED_DECLARED_LIQUID_GAS_SENSIBLE_CORRECTION_AND_UNCHANGED92_PHASE_SOIL_SKIN_STATELESS_LEAF_ENERGY_ONLY',internal_rollback='UNCHANGED90_ACTUAL_POST_SOIL_LEAF_REFUSAL_FULL_COMMITTED_IMAGE_DIRECT_RETRY_OWN_COLD_BY_LITERAL45_INPUTS',canonical_admitted=False,historical_scientific_equivalence='NOT_QUALIFIED',old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0)
 r.update(dict.fromkeys(FALSE_FLAGS,False));r.update(dict.fromkeys(TRUE_FLAGS,True))
 assert phase['six_context_unequal_image_pairs']==1374 and phase['original_serialized_differences_preserved_with_source_level_cause']=='NOT_ESTABLISHED'
 assert rollback['unchanged_actual_physical_compile_inputs']==45 and not rollback['closed90_source_and_science_owners_executed']
 assert original['strict_inventory_failure_frames_local']==244 and original['strict_inventory_failure_frames_native']==488 and original['unequal_frame_pairs']==864
 assert corrected['all90_six_context_selected_result_pairs_exact'] and corrected['actual_real_water_refusals_preserved']==18 and not corrected['full_original_project_energy_corrected']
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
