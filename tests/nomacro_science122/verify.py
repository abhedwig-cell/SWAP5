"""Current composed122 owner; old sealed owners are signatures, never replay."""
import argparse
import json
import re
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.path[:] = [str(R)] + [p for p in sys.path if Path(p or '.').resolve() != Path(__file__).resolve().parent and Path(p or '.').resolve() != R]
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science122.current_scope import check, tree, META, expected_custody
from tests.nomacro_science122.evidence import selected
SEAL='ec7fbe83436cd51a281d552d9d9ef36ea5d7b624'


def sealed():
    assert re.fullmatch('[0-9a-f]{40}', SEAL), 'Seal actual current122 source before admission'
    before, now = tree(SEAL), tree('HEAD')
    assert set(before) - META == set(now) - META
    for path, entry in now.items():
        if path in META:
            continue
        if path == 'tests/nomacro_science122/verify.py':
            normalize = lambda body: re.sub(br"(?m)^SEAL='[^']+'$", b"SEAL='ACTUAL_ANCHOR'", body)
            assert normalize(git('show', SEAL + ':' + path)) == normalize(git('show', 'HEAD:' + path))
        else:
            assert entry == before[path], ('Changed sealed current122 source', path)
    return dict(actual_seal=SEAL, only_four_own_admission_metadata_paths_excepted=True,
                only_seal_anchor_line_normalized=True)


def publication_dependencies_unchanged():
    check()
    sealed()
    return True


def verify(output):
    scope = check()
    seal = sealed()
    science = selected(expected_custody())
    actor = git('rev-parse', 'HEAD').decode().strip()
    assert science['total_profiles'] == 6 and science['actual_original_thermal_prefixes'] == 9108
    assert science['actual_preparation_aborts'] == science['actual_accepted_publication_failures_and_retries'] == 6
    assert science['full_native_pairs_equal_original'] == science['accepted_changed_suffix_days'] == 18
    assert science['previous121']['source_controls_per_actor'] == 499
    q = dict(status='CURRENT122_ORIGINAL_NATIVE_PREPARATION_ABORT_ACCEPTED_PUBLICATION_RETRY_COLD_AND_COMPLETE_DECLARED_WARM_ENERGY_WITH_LITERAL_PRIOR_PRESERVATION',
        actual_head=actor, actual_tree=git('rev-parse', 'HEAD^{tree}').decode().strip(),
        scope=scope, seal=seal, current_selected122=science,
        actual_retained_canonical121=science['previous121'],
        functional_release='PRIOR_PRACTICAL_RELEASE06_DOMAINS_AND_ALL290_DEFAULT_COMPILE_INPUTS_PRESERVED',
        bounded_scientific_qualification='SIX_PROFILES_ORIGINAL_WARM_CDE_NATIVE_PRECOMMIT_PREPARATION_SAME_KERNEL_ABORT_FRESH_WORKER_RESTORE_ACCEPTED_PUBLICATION_RETRY_AND_COLD_FULL_DECLARED_ENERGY',
        joint_original_application_native_publication_qualified=True,
        joint_native_publication_scope='Explicit optional original E112 warm CDE application runtime; complete native pair prepared before water proposal and retained across durable failure',
        accepted_but_not_durable_is_not_physical_refusal=True,
        post_replacement_directory_durability_failure_and_same_pair_republication_qualified=True,
        actual_preparation_aborts_and_accepted_publication_retry_qualified=True,
        actual_original_native_cold_and_full_declared_warm_energy_qualified=True,
        original_E112_actual_heat_owner_preserved=True,
        original121_internal_B1_rollback_direct_retry_evidence_preserved=True,
        joint121_original_application_owner_selected=False,
        all_legacy_private_heap_qualified=False, universal_private_rollback_qualified=False,
        same_legacy_worker_private_heap_restored=False,
        new_default_physical_model_selected=False, production_default_B1_patch_selected=False,
        production_default_E26_modified=False, selected_compiler_flags_or_energy_gates_changed=False,
        original_Ubuntu_profile_refusal_retained_not_PASS=True,
        Windows_completed_native_proof_reused_with_complete_domain_extension_inverse=True,
        original_read_only_Windows_C_materialization_refusal_preserved=True,
        whole_SWAP_energy_qualified=False, whole_crop_energy_qualified=False,
        original_frozen_material_full_energy_qualified=False,
        historical_scientific_equivalence='NOT_QUALIFIED', general_release_ready=False,
        canonical_admitted=False, all_prior_failure_censor_unequal_signed_zero_and_operator_roles_preserved=True,
        old_closed_owners_executed=False, old_owner_HEAD_projected=False,
        compiler_executions=0, model_executions=0, unchanged_completed_models_reexecuted=0,
        excluded_pair_actual_selections=0, root_task_active=True)
    assert actor == git('rev-parse', 'HEAD').decode().strip() and not git('status', '--porcelain')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(q, indent=2, allow_nan=False) + '\n')
    print(q['status'])
    return q


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    verify(p.parse_args().output)
