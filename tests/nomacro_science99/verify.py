"""Current99 admission: complete original sensible fixture and native continuation."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science99.current_scope import check,tree,META,FALSE_FLAGS,TRUE_FLAGS
from tests.nomacro_science99.evidence import canonical98,selected97,selected98,selected99,selected92,unchanged_energy90,diagnostic93
SEAL='f4ad912b99bcef65e09b3e08f3b61ea3abf9f9b3'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual99 owner before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science99/verify.py':
   norm=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert norm(git('show',SEAL+':'+p))==norm(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed99 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True
def verify(output):
 scope=check();seal=sealed();past=canonical98();phase=selected92();rollback=unchanged_energy90();diag=diagnostic93();water=selected97();prefix=selected98();current=selected99();actor=git('rev-parse','HEAD').decode().strip()
 r=dict(status='CURRENT99_FULL_ORIGINAL_CONSERVATIVE_WARM_SENSIBLE_ENERGY_NATIVE_CONTINUATION_AND_SCOPED_LATE_REFUSAL_DIRECT_RETRY_WITH_UNCHANGED92_PHASE_ENERGY_AND90_ROLLBACK',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical98=past,reused_bounded_science92=phase,reused_bounded_energy90=rollback,bounded_readonly_diagnostic93=diag,reused_bounded_strict97=water,reused_bounded_science98=prefix,current_selected99=current,prior_failure_censor_and_unresolved_roles=past['original_failure_censor_and_unresolved_roles'],functional_release='PRACTICAL_RELEASE06_AND_PRIOR_ADMITTED_DOMAINS_PRESERVED_ALL290_DEFAULT_INPUTS_LITERAL',local_residues='STRICT_ORIGINAL97_WATER_AND99_EVERY_CELL_STOCK_PORT_CORRECTION_QUALIFIED_FOR_DECLARED_COMPLETE_CLOSED_SENSIBLE_FIXTURE_MATCHED_LEGACY_NEGATIVES_PRESERVED',full_energy='SAME_FIXED_ORIGINAL_ORIGIN_COMPLETE_TWO_DAY_ORIGINAL_WARM_CLOSED_SENSIBLE_AND_NATIVE_CONTINUATION_PLUS_UNCHANGED92_PHASE_SOIL_SKIN_STATELESS_LEAF_ENERGY_ONLY',internal_rollback='EIGHTEEN_GENUINE99_LATE_MASS_REFUSALS_DECLARED352_PUBLIC_THERMAL_OBSERVED_WATER_WORDS_AND_COMPLETE_DIRECT_RETRY_EXACT_SIX_OWN_NATIVE_COLD_CONTINUATIONS_PLUS_UNCHANGED90_ACTUAL_COMMITTED_IMAGE_COLD_PROOF',canonical_admitted=False,historical_scientific_equivalence='NOT_QUALIFIED',old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0)
 r.update(dict.fromkeys(FALSE_FLAGS,False));r.update(dict.fromkeys(TRUE_FLAGS,True))
 assert phase['six_context_unequal_image_pairs']==1374 and phase['original_serialized_differences_preserved_with_source_level_cause']=='NOT_ESTABLISHED'
 assert rollback['unchanged_actual_physical_compile_inputs']==45 and not rollback['closed90_source_and_science_owners_executed']
 assert water['original_heat_inventory_negatives_preserved']==20 and prefix['combined_unpublished_original_conduction_inventory_negatives_preserved']==60 and prefix['original_full_CLI_periods_censored']==6 and prefix['completed_calendar_days']==0
 assert current['combined_corrected_callbacks']==684 and current['combined_real_E08_water_refusals']==18 and current['six_context_unequal_binary_pairs']==1144 and current['selected_unequal_trace_frame_pairs']==1056 and current['total_physical_controls_refused']==380 and current['original_full_CLI_periods_censored']==0 and current['original_configured_CLI_periods_normally_completed']==18
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
