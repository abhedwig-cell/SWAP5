"""Current composed116 actual-byte owner; never replay a sealed old owner."""
import argparse,json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:]=[str(R)]+[p for p in sys.path if Path(p or '.').resolve()!=Path(__file__).resolve().parent and Path(p or '.').resolve()!=R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science116.current_scope import check,tree,META,expected_custody
from tests.nomacro_science116.evidence import selected
SEAL='6e3d7e078e31254869f92f6abe3dafbfbb6c747c'

def sealed():
    assert re.fullmatch('[0-9a-f]{40}',SEAL),'Seal actual current116 source before admission'
    before,now=tree(SEAL),tree('HEAD');assert set(before)-META==set(now)-META
    for p,entry in now.items():
        if p in META:continue
        if p=='tests/nomacro_science116/verify.py':
            normalize=lambda b:re.sub(br"(?m)^SEAL='[^']+'$",b"SEAL='ACTUAL_ANCHOR'",b)
            assert normalize(git('show',SEAL+':'+p))==normalize(git('show','HEAD:'+p))
        else:assert entry==before[p],('Changed sealed current116 source',p)
    return dict(actual_seal=SEAL,only_four_own_admission_metadata_paths_excepted=True,only_seal_anchor_line_normalized=True)

def publication_dependencies_unchanged():check();sealed();return True

def verify(output):
    scope=check();seal=sealed();pins=expected_custody();actor=git('rev-parse','HEAD').decode().strip()
    science=selected(pins)
    assert science['previous115']['source_controls_per_actor']==364
    assert science['affected_profiles']==6 and science['actual_omitted_native_restore_controls']==6
    assert science['local_plus_native_thermal_prefixes']==2778
    q=dict(status='CURRENT116_REAL_WARM_CDE_OWNED_ABORT_NATIVE_WORKER_REPLACEMENT_ENERGY_AND_LITERAL_PRIOR_QUALIFICATION_PRESERVATION',
      actual_head=actor,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),scope=scope,seal=seal,
      current_selected116=science,actual_retained_canonical115=science['previous115'],
      functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',
      bounded_scientific_qualification='SIX_PROFILE_WARM_CDE_SAME_KERNEL_ABORT_FRESH_NATIVE_WORKER_REPLACEMENT_AND_ENERGY',
      new_coupled_native_recovery_qualified=True,same_legacy_worker_private_heap_restored=False,
      new_physical_model_selected=False,production_default_E26_modified=False,production_default_B1_patch_selected=False,
      whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,original_frozen_material_full_energy_qualified=False,
      historical_scientific_equivalence='NOT_QUALIFIED',general_release_ready=False,canonical_admitted=False,
      universal_private_rollback_qualified=False,whole_coupled_water_step_private_heap_rollback_qualified=False,
      all_prior_failure_censor_unequal_signed_zero_and_operator_roles_preserved=True,
      old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,
      unchanged_completed_models_reexecuted=0,excluded_pair_actual_selections=0,root_task_active=True)
    assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(q,indent=2)+'\n');print(q['status']);return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);verify(p.parse_args().output)
