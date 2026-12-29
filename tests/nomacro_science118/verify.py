"""Current composed118 owner; never project previous sealed owners to this HEAD."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:]=[str(R)]+[p for p in sys.path if Path(p or '.').resolve()!=Path(__file__).resolve().parent and Path(p or '.').resolve()!=R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science118.current_scope import check,tree,META,expected_custody
from tests.nomacro_science118.evidence import selected
SEAL='067600f1c9541c5aa96d5d79f75485ccdd044c30'

def sealed():
    assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current118 source before admission'
    before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
    for p,entry in now.items():
        if p in META:continue
        if p=='tests/nomacro_science118/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
        else:assert entry==before[p],('Changed sealed current118 source',p)
    return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
    scope=check();seal=sealed();science=selected(expected_custody());actor=git('rev-parse','HEAD').decode().strip()
    assert science['previous117']['thermal_prefixes']==768 and science['previous117']['prior116_actual_thermal_prefixes']==2782 and science['thermal_prefixes']==48
    q=dict(status='CURRENT118_OPTIONAL_PRIVATE_TISSUE_STATE_ATOMIC_REFUSAL_EXACT_COLD_AND_SENSIBLE_ENERGY_WITH_LITERAL_PRIOR_QUALIFICATION_PRESERVATION',
      actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,current_selected118=science,
      actual_retained_canonical117=science['previous117'],functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',
      bounded_scientific_qualification='SIX_PROFILES_DECLARED_MANUFACTURED_PRIVATE_FINITE_TISSUE_STATE_ATOMIC_REFUSAL_EXACT_COLD_AND_SENSIBLE_ENERGY',
      new_optional_private_tissue_state_qualified=True,new_default_physical_model_selected=False,selected_compiler_flags_or_energy_gates_changed=False,
      original_failed_O2_integrity_source_preserved_unqualified=True,application_native_publication_qualified=False,
      production_default_E26_modified=False,production_default_B1_patch_selected=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,
      original_frozen_material_full_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',general_release_ready=False,canonical_admitted=False,
      universal_private_rollback_qualified=False,same_legacy_worker_private_heap_restored=False,
      all_prior_failure_censor_unequal_signed_zero_and_operator_roles_preserved=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,
      compiler_executions=0,model_executions=0,unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0,root_task_active=True)
    assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n');print(q['status']);return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
