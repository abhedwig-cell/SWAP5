"""Finite literal MOD21-23 composition; source identity only, not science admission."""
BASE = '57eb2bb09940568b31a53c7ee85a9ff99f9e82ac'
POSTIMAGE = 'e3b7f0496064de5ae71ffb05dc6ad62a552ae8ea'
PREFIX = 'integration/architecture-modularity01/'
OWNER = PREFIX + 'closure_scope23.py'
ENTRY = PREFIX + 'verify_scope.py'
MODIFIED = {
    "app/solute_project/main_water.f90",
    "src/runtime/mod_fmr_macropore_core_profile.f90",
    "src/runtime/mod_fmr_production_application_bootstrap.f90",
    "src/runtime/mod_fmr_serialized_multiswap_runtime.f90",
    "src/runtime/mod_fmr_serialized_reference_backend.f90",
    "src/runtime/mod_macropore_single_column_runtime.f90",
    "tests/fpm/run_ppa_wu05_migmac01_active_e2e.sh",
    "tests/fpm/run_ppa_wu05_migmac01_source_origin_diagnostic.sh",
    "tests/fpm/run_ppa_wu05a8_real_richards.sh",
    "tests/fpm/test_ppa_wu05_migmac01_active_e2e.f90",
    "tests/fpm/test_ppa_wu05_migmac01_corrected_source_diagnostic.f90",
    "tests/fpm/test_ppa_wu05_perch20_transaction_continuation.f90",
    "tests/fpm/test_ppa_wu05a10_fmr_rapid_drain_replay.f90",
    "tests/fpm/test_ppa_wu05a10_fmr_rapid_drain_trial.f90",
    "tests/fpm/test_ppa_wu05a7_real_richards_runtime.f90",
    "tests/fpm/test_ppa_wu05a8_fmr_macropore_trial.f90",
    "tests/fpm/test_ppa_wu05a9_fmr_top_input_replay.f90",
    "tests/fpm/test_ppa_wu05a9_fmr_top_input_trial.f90",
    "tests/macro_core/andelst_bootstrap_probe.inc",
    "tests/macro_core/andelst_initial_case.f90",
    "tests/macro_core/priority04_core_case.f90",
    "tests/support/augment_bartholomeus_backend_sources.py",
}
ADDED = {
    "src/runtime/mod_macropore_execution_contract.f90",
    "src/runtime/mod_macropore_runtime_policy.f90",
    "tests/modularity/test_macropore_core_profile_independent.f90",
    "tests/modularity/test_macropore_runtime_policy_independent.f90",
}

def finite(now, expected):
    assert set(now) == set(expected), ('Unreviewed MOD23 inventory', sorted(set(now) ^ set(expected)))
    for path, prior in expected.items():
        if path == ENTRY:
            assert now[path].startswith('100644 blob '), 'Invalid reviewed entrypoint mode'
        else:
            assert now[path] == prior, ('Unreviewed MOD23 blob', path)

def controls(now, expected):
    original = dict(now)
    def refused(altered):
        try:
            finite(altered, expected)
        except AssertionError:
            return True
        raise AssertionError('MOD23 negative control accepted')
    fake = '100644 blob ' + '0' * 40
    source = 'src/runtime/mod_macropore_execution_contract.f90'
    missing = dict(now)
    del missing[source]
    extra = 'unreviewed-mod23-file'
    assert extra not in now
    result = {
        'execution_contract_drift_refused': refused({**now, source: fake}),
        'owner_drift_refused': refused({**now, OWNER: fake}),
        'missing_contract_refused': refused(missing),
        'unexpected_path_refused': refused({**now, extra: fake}),
    }
    assert original == now
    return result

def validate(now, read, tree, entry, git, owner_entry, validate20):
    baseline = tree(BASE)
    prior = validate20(baseline, lambda p: git('show', BASE + ':' + p))
    assert prior['proof_method'] == 'literal_ownership19_tree_plus_exact_builder20_postimage'
    composed = tree(POSTIMAGE)
    assert set(composed) - set(baseline) == ADDED
    assert not set(baseline) - set(composed)
    assert {p for p in baseline if baseline[p] != composed[p]} == MODIFIED
    expected = dict(composed)
    assert OWNER not in expected
    expected[OWNER] = owner_entry
    finite(now, expected)
    for path in (OWNER, ENTRY, *sorted(MODIFIED | ADDED)):
        # Preserve executable bits independently from byte identity.
        assert entry(read(path)).split()[-1] == now[path].split()[-1], ('Reader/tree mismatch', path)
    return {
        'status': 'LITERAL_MOD21_23_EXECUTOR_COMPOSITION_SOURCE_BOUND',
        'proof_method': 'literal_ownership20_tree_plus_exact_mod23_postimage',
        'base': BASE,
        'postimage': POSTIMAGE,
        'changed_paths': sorted(MODIFIED),
        'new_paths': sorted(ADDED | {OWNER}),
        'negative_controls': controls(now, expected),
        'inherited20_proof': prior,
        'historical_perf01_changed_or_waived': False,
        'canonical_admission_granted_by_this_source_guard': False,
    }
