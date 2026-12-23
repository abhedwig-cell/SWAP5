"""Current composed read-only local-cell/energy owner; no closed owner replay."""
import argparse,json,re,sys
from decimal import Decimal as D
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:]=[str(R)]+[p for p in sys.path if Path(p or '.').resolve()!=Path(__file__).resolve().parent and Path(p or '.').resolve()!=R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science115.current_scope import check,tree,META,expected_custody
from tests.nomacro_science114.audit import run as phase_finding
from tests.nomacro_science115.evidence import selected
SEAL='71c1eddaf6cf929342e5a205c5dce23daf6d9a3f'

def sealed():
 assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current115 source before admission';before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
 for p,entry in now.items():
  if p in META:continue
  if p=='tests/nomacro_science115/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
  else:assert entry==before[p],('Changed sealed current115 source',p)
 return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
 scope=check();seal=sealed();pins=expected_custody();actor=git('rev-parse','HEAD').decode().strip()
 phase=phase_finding(output.with_name(output.stem+'-original-phase114.json'));science=selected(pins)
 assert phase.pop('actual_reader_source')==actor
 assert science['original']['actual_cause'].pop('actual_reader_source')==actor
 assert science['current_strict'].pop('actual_reader_source')==actor
 past=phase['actual_retained_canonical113']
 assert past['source_controls_per_actor']==328 and past['metadata_controls_per_actor']==10
 assert not phase['new_full_phase_energy_qualified'] and not phase['findings']['new_B1_physical_correction_justified']
 assert science['original']['actual_cause']['actual_last_ten_backtrack_Newton_heads_exact_reconstructed']==33
 assert science['current_strict']['independently_read_boundary_decompositions']==12 and science['current_strict']['full_period_censored']
 r=dict(status='CURRENT115_ORIGINAL_PHASE_ENVELOPE_GARDNER_CAUSE_AND_CURRENT_NEGATIVE_BOUNDARY_FINDINGS_WITH_LITERAL_ADMITTED113_ENERGY_PRESERVATION',actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,actual_retained_canonical113=past,original_phase114=phase,current_selected115=science,all_new_readers_actual_source_bound_to_head=True,functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',bounded_scientific_qualification='UNCHANGED_ADMITTED113_WARM_ENERGY_AND_PRIVATE_ROLLBACK_REUSED',new_source_findings_qualified=True,new_physical_model_selected=False,canonical_admitted=False,production_default_E26_modified=False,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,original_frozen_material_full_energy_qualified=False,production_default_B1_patch_selected=False,general_release_ready=False,universal_private_rollback_qualified=False,whole_coupled_water_step_rollback_qualified=False,all_prior_failure_censor_unequal_signed_zero_and_operator_roles_preserved=True,root_task_active=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(r,indent=2)+'\n');print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
