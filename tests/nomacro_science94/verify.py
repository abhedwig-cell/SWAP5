"""Current94 composed admission, original negatives and unchanged bounded energy proof."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science94.current_scope import check,tree,META,FALSE_FLAGS,TRUE_FLAGS
from tests.nomacro_science94.evidence import canonical92,diagnostic93,selected94,selected92,unchanged_energy90
SEAL='e8852134b5d4202d50bffe813cd26f897b2bbd0d'
def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual94 owner before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science94/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert norm(git('show',SEAL+':'+p))==norm(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed94 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)
def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=canonical92();phase=selected92();rollback=unchanged_energy90();diagnostic=diagnostic93();current=selected94();actor=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT94_BOUNDED_CLOSED_ORIGINAL_INVENTORY_NEGATIVES_AND_UNCHANGED_CONSERVATIVE_ENERGY_WITH_REUSED92_PHASE_ENERGY_AND90_ROLLBACK',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical92=past,reused_bounded_science92=phase,reused_bounded_energy90=rollback,bounded_readonly_diagnostic93=diagnostic,current_selected94=current,prior_failure_and_unresolved_roles=past['original_failure_and_unresolved_roles'],functional_release='PRACTICAL_RELEASE06_AND_ADMITTED91_CHECKPOINT_DOMAIN_PRESERVED_ALL290_DEFAULT_INPUTS_LITERAL',local_residues='ORIGINAL94_CONDUCTION_AND_CONSERVATIVE94_EVERY_CELL_STOCK_PORT_GATES_QUALIFIED_ONLY_FOR_DECLARED_CASES_ORIGINAL_INVENTORY_NEGATIVES_PRESERVED',full_energy='EXISTING_E08_CLOSED_LIQUID_GAS_SENSIBLE_COMPONENT_AND_UNCHANGED92_DECLARED_PHASE_SOIL_SKIN_STATELESS_LEAF_ENERGY_ONLY',internal_rollback='UNCHANGED90_ACTUAL_POST_SOIL_LEAF_REFUSAL_FULL_COMMITTED_IMAGE_DIRECT_RETRY_AND_OWN_COLD_PROOF_REUSED_BY_LITERAL45_INPUTS',canonical_admitted=False,historical_scientific_equivalence='NOT_QUALIFIED',old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0)
 r.update(dict.fromkeys(FALSE_FLAGS,False));r.update(dict.fromkeys(TRUE_FLAGS,True))
 assert phase['six_context_unequal_image_pairs']==1374 and phase['original_serialized_differences_preserved_with_source_level_cause']=='NOT_ESTABLISHED' and len(phase['original_and_fresh_derived_log2_display_differences'])==2
 assert rollback['unchanged_actual_physical_compile_inputs']==45 and not rollback['closed90_source_and_science_owners_executed'] and current['original_native_jobs_terminal_failure']==4 and current['readonly_jobs_terminal_success']==4
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
