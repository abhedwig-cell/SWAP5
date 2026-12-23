"""Finite ARCH15 exceptions over every literal accepted canonical tree entry.

The reviewed entrypoint authenticates this owner before executing it. No prefix
or filename extension grants permission; old inverse code/receipts stay in Git.
"""
BASE = '2478f7a770519604740b775ba6b7552ca31294d7'
BASE_TREE = '0aa69f9ef0afbdd4a66823c86ad47121e198273f'
IMPLEMENTATION = 'd44e2554f15f408c763a551cdb08058917052af5'
PREFIX = 'integration/architecture-modularity01/'
ENTRYPOINT = PREFIX + 'verify_scope.py'
OWNER = PREFIX + 'closure_scope15.py'
CONTROL_TEST = PREFIX + 'test_literal_scope15.py'
MODIFIED = {
    '.github/workflows/f-pe-multi06.yml',
    '.github/workflows/f-perf-canon01-b1.yml',
    '.github/workflows/f-perf-canon01-d-ahl50.yml',
    '.github/workflows/pub-p2e01-e0-paired-pilot.yml',
    '.github/workflows/reference-drainage-build.yml',
    'tests/fpe/run_fpe_multi06_mode7_generated_worker_pool.sh',
    'tests/publication/run_pub_p2e02_reference_uncertainty_pilot.sh',
    'tests/publication/run_pub_p2e04_reference_bc_sweeps.sh',
    'tests/publication/run_pub_p2e04_reference_failure_census.sh',
    '.github/workflows/f-pe-multi01.yml',
    '.github/workflows/pub-p1e02-postsolver-rollback.yml',
    '.github/workflows/pub-p2e02-reference-uncertainty.yml',
    '.github/workflows/pub-p2e04-reference-bc-sweeps.yml',
    '.github/workflows/pub-p2e04-reference-failure-census.yml',
    '.github/workflows/swap431-crop-co2.yml',
    '.github/workflows/swap5-perf01.yml',
    '.github/workflows/reference-uncertainty-build.yml',
    'src/runtime/mod_fmr_parallel_worker_pool.f90',
    'src/runtime/mod_fmr_parallel_root_uptake_pool.f90',
    'src/adapter/mod_wofost_crop_native_codec.f90',
    'src/adapter/mod_crop_soil_n_joint_restart_file.f90',
    'tests/support/augment_bartholomeus_backend_sources.py',
    'tests/fpe/run_fpe_multi01_p0_scaling.sh',
    'tests/fpe/run_fpe_multi01_p1_groundwater_scaling.sh',
    '.github/workflows/hupsel-production-crop-logical.yml',
    PREFIX + 'archive_compact14.py',
    PREFIX + 'audit_compact14.py',
    PREFIX + 'verify_season_emission11.py',
    PREFIX + 'test_season_emission_scope13.py',
}
NEW = {
    'tests/performance/perf01_canonical_bridge15.py',
    'tests/publication/observe_reference_convergence15.py',
    'tests/dataqual15_hupsel/hupsel_canonical_bridge15.py',
    'src/runtime/mod_fmr_parallel_pool_publication.f90',
    '.github/workflows/architecture-biology-recovery15.yml',
    '.github/workflows/architecture-generic-closure15.yml',
    PREFIX + 'crop15_codec_driver.F90',
}
QUALIFICATION = {
    PREFIX + name for name in (
        'worker15_prepare.py', 'worker15_run.py',
        'crop15_codec_qualification.py', 'crop15_joint_prepare.py',
        'crop15_joint_qualification.py', 'crop15_joint_seal.py',
        'recover_linux_biology15.py', 'recover_cancelled_biology15.py',
        'test_recover_cancelled_biology15.py', 'test_closure_scope15.py',
        'BIOLOGY14_CANCELLED_O0_API.json', 'BIOLOGY14_CANCELLED_O0_ORIGINAL.zip')
}
EVIDENCE = {
    PREFIX + name for name in (
        'CLOSURE15_ADMISSION_RAW.json', 'CLOSURE15_ADMISSION_RAW_001.zip',
        'CLOSURE15_CONTRACT.md', 'CLOSURE15_NATIVE_RAW.json',
        'CLOSURE15_NATIVE_RAW_001.zip', 'CLOSURE15_NATIVE_RAW_002.zip',
        'CLOSURE15_STATUS.json', 'CLOSURE15_THERMAL_INTEGRATION.json',
        'PREMERGE_API15.json', 'PREMERGE_REVIEW15.json', 'ROOT_OWNER_NEXT15.md')
}


def validate(now, read, tree, entry, git, controls):
    baseline, accepted = tree(BASE), tree(IMPLEMENTATION)
    assert git('rev-parse', BASE + '^{tree}').decode().strip() == BASE_TREE
    assert set(controls) == {OWNER, CONTROL_TEST}, 'Incomplete independently pinned controls'
    assert len(MODIFIED | NEW | QUALIFICATION | EVIDENCE) == sum(map(len, (MODIFIED, NEW, QUALIFICATION, EVIDENCE)))
    assert MODIFIED <= baseline.keys()
    additions = NEW | QUALIFICATION | EVIDENCE
    assert not additions.intersection(baseline), 'Declared addition already in canonical baseline'
    expected = dict(baseline)
    for path in MODIFIED | additions:
        expected[path] = accepted[path]
    expected.update(controls)
    assert set(now) == set(expected), ('Uncontracted addition or missing path', sorted(set(now) ^ set(expected)))
    for path, old in expected.items():
        if path == ENTRYPOINT:
            # This is the explicitly reviewed trusted executable, not a
            # self-pinning claim. Deletion/type/mode changes remain forbidden.
            assert now[path].startswith('100644 blob '), 'Invalid trusted guard entrypoint'
        else:
            assert now[path] == old, ('Changed literal canonical or pinned ARCH15 entry', path)
    # Confirm the actual byte reader for all operational exceptions and pinned
    # controls. Literal baseline objects need no repeated huge evidence reads.
    for path in sorted(MODIFIED | NEW | QUALIFICATION | set(controls)):
        assert entry(read(path)) == now[path], ('Reader/tree postimage mismatch', path)
    import json
    receipt_path = PREFIX + 'CLOSURE15_THERMAL_INTEGRATION.json'
    body = read(receipt_path)
    assert entry(body) == now[receipt_path]
    receipt = json.loads(body)
    assert receipt['merge'] == BASE and receipt['tree'] == BASE_TREE
    assert receipt['candidate'] == '427adbc6404fa700d66db03654869ef0a59f44ca'
    assert receipt['selected_exact_head_ci_successes'] == 17 and receipt['open_review_threads'] == 0
    assert receipt['no_release_or_tag'] is True
    return dict(canonical_baseline=BASE, canonical_tree=BASE_TREE,
                canonical_entries=len(baseline), exact_postimage=IMPLEMENTATION,
                changed_source=sorted(MODIFIED), new_paths=sorted(additions),
                qualification_recipes_pinned=sorted(QUALIFICATION),
                baseline_acceptance_receipt=receipt_path,
                accepted_candidate=receipt['candidate'],
                accepted_candidate_ci_successes=17,
                historical_inverse_reexecuted=False,
                trusted_entrypoint=ENTRYPOINT,
                independently_pinned_controls=sorted(controls))
