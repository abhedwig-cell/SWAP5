"""Verify the finite biology postimage over the qualified canonical root state."""

# Integration requires PR #2134's actual canonical merge tree to equal
# this exact candidate tree. This validator checks source scope only.
BASE = 'd7b2fe405220ad534052190e7ce8ab37e7433474'
BASE_TREE = 'b63f6928d78b9df6a4939fab7758e600b0ea8117'
IMPLEMENTATION = '87725e1614e49b9e264f29e4c7e96f6e86e72f8d'
PREFIX = 'integration/architecture-modularity01/'
ENTRY = PREFIX + 'verify_scope.py'
OWNER = PREFIX + 'closure_scope18.py'
MODIFIED = {
    '.github/workflows/architecture-shared-slice16.yml',
    PREFIX + 'test_season_emission_scope13.py',
    PREFIX + 'verify_season_emission11.py',
    'src/adapter/mod_fmr_project_sources.f90',
    'src/process/macropore/mod_macropore_hydraulic_wall_exchange.f90',
    'src/process/macropore/mod_macropore_hydraulic_wall_rates.f90',
    'src/process/macropore/mod_ppa_wu05a6_sorptivity_rate.f90',
    'src/runtime/mod_macropore_single_column_runtime.f90',
    'src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90',
    'tools/solute/run_water.py',
}
NEW = {
    '.github/workflows/architecture-biology-focused14.yml',
    'app/hybrid_water/biology_native14.py',
    'app/hybrid_water/macro_biology14.f90',
    'app/hybrid_water/macro_biology14.py',
    'app/hybrid_water/macro_biology14_build.py',
    PREFIX + 'focus_biology14.py',
    PREFIX + 'preflight_biology14.py',
    PREFIX + 'prepare_biology_case14.py',
    'src/adapter/mod_fmr_macro_biology14_application.f90',
}


def validate(now, read, tree, entry, git, owner_entry, validate16):
    assert git('rev-parse', BASE + '^{tree}').decode().strip() == BASE_TREE
    baseline = tree(BASE)
    inherited = validate16(baseline, lambda path: git('show', BASE + ':' + path))
    assert inherited['proof_method'] == 'literal_candidate15_tree_plus_exact16_postimage'
    assert MODIFIED <= baseline.keys() and not (NEW & baseline.keys())
    implementation = tree(IMPLEMENTATION)
    changed = MODIFIED | NEW
    expected = dict(baseline)
    expected.update({path: implementation[path] for path in changed})
    expected[OWNER] = owner_entry
    assert set(now) == set(expected), ('Unreviewed biology additions or deletions', sorted(set(now) ^ set(expected)))
    for path, prior in expected.items():
        if path == ENTRY:
            assert now[path].startswith('100644 blob '), 'Invalid current entrypoint mode'
        else:
            assert now[path] == prior, ('Changed canonical entry or reviewed biology postimage', path)
    inherited_operational = set(inherited['changed16_paths']) | set(inherited['new16_paths'])
    inherited_operational |= set(inherited['inherited15_proof']['closure15_changed_source'])
    inherited_operational |= set(inherited['inherited15_proof']['closure15_new_paths'])
    inherited_operational |= {
        PREFIX + 'closure_scope15.py', PREFIX + 'test_literal_scope15.py',
        PREFIX + 'closure_scope16.py', PREFIX + 'test_literal_scope16.py',
        'src/legacy/b1_10_port/headcalc.f90',
        'src/adapter/mod_reference_richards_legacy_binding.f90',
        'src/adapter/mod_b110_production_soil_water_task2.f90',
    }
    for path in changed | inherited_operational | {OWNER, ENTRY}:
        assert entry(read(path)) == now[path], ('Current reader differs from the accepted blob', path)
    return {
        'status': 'LITERAL_CANONICAL16_AND_FINITE_REVIEWED18_SOURCE_BOUND',
        'proof_method': 'literal_canonical16_tree_plus_exact18_postimage',
        'dependency_candidate': BASE,
        'dependency_tree': BASE_TREE,
        'inherited16_proof': inherited,
        'exact18_postimage': IMPLEMENTATION,
        'changed18_paths': sorted(MODIFIED),
        'new18_paths': sorted(NEW),
        'historical_inverse_reexecuted': False,
        'HEAD_projected': False,
        'canonical_admission_granted_by_this_source_guard': False,
    }
