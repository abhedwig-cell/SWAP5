"""Bound the composition of ownership19 and the exact ordinary builder repair.

Only source identity is proven. The separate historical PERF01 owner retains
its original literal assertions; no full-season or portable-physics claim
follows from this composition.
"""
BASE = '5960bb0bee75c26adf62fdd5ed70d91f0050b37e'
CANONICAL = 'a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5'
CANONICAL_CANDIDATE = 'd7b2fe405220ad534052190e7ce8ab37e7433474'
BUILD = '9a64ac78e97bdbf9a46cd1b743d58268e3bf113b'
COMPOSITION = '790cd7ad2e952a9ef4453a9966c0f815e68b3c71'
PREFIX = 'integration/architecture-modularity01/'
OWNER = PREFIX + 'closure_scope20.py'
ENTRY = PREFIX + 'verify_scope.py'
BUILDER = 'tools/solute/build_project.py'
BUILDER_ENTRY = '100644 blob 992fd3252160231b62b81b9728a1b39e9e54a017'


def finite(now, expected):
    assert set(now) == set(expected), ('Unreviewed composition path inventory', sorted(set(now) ^ set(expected)))
    for path, prior in expected.items():
        if path == ENTRY:
            assert now[path].startswith('100644 blob '), 'Invalid reviewed entrypoint mode'
        else:
            assert now[path] == prior, ('Unreviewed composition blob', path)


def controls(now, expected):
    prior = dict(now)
    def refused(altered):
        try:
            finite(altered, expected)
        except AssertionError:
            return True
        raise AssertionError('Composition negative control accepted')
    fake = '100644 blob ' + '0' * 40
    unexpected = 'unreviewed-composition-file'
    assert unexpected not in now
    missing = dict(now); del missing[BUILDER]
    result = {
        'builder_drift_refused': refused({**now, BUILDER: fake}),
        'owner_drift_refused': refused({**now, OWNER: fake}),
        'removed_builder_refused': refused(missing),
        'unexpected_path_refused': refused({**now, unexpected: fake}),
    }
    assert now == prior
    return result


def validate(now, read, tree, entry, git, owner_entry, validate19):
    baseline = tree(BASE)
    inherited = validate19(baseline, lambda p: git('show', BASE + ':' + p))
    assert inherited['proof_method'] == 'literal_candidate18_tree_plus_exact19_ownership_postimage'
    canonical, build = tree(CANONICAL), tree(BUILD)
    # PR2134's actual merge, not its PR label, must preserve the admitted tree.
    assert canonical == tree(CANONICAL_CANDIDATE), 'Actual canonical merge tree differs'
    assert set(build) == set(canonical)
    assert {p for p in canonical if build[p] != canonical[p]} == {BUILDER}
    assert build[BUILDER] == BUILDER_ENTRY
    composed = tree(COMPOSITION)
    assert set(composed) == set(baseline)
    assert {p for p in baseline if composed[p] != baseline[p]} == {BUILDER}
    assert composed[BUILDER] == build[BUILDER]
    expected = dict(composed)
    assert OWNER not in expected
    expected[OWNER] = owner_entry
    finite(now, expected)
    for path in (OWNER, ENTRY, BUILDER):
        assert entry(read(path)) == now[path], ('Current reader differs from literal tree', path)
    return {
        'status': 'LITERAL_OWNERSHIP19_AND_FINITE_BUILDER20_COMPOSITION_SOURCE_BOUND',
        'proof_method': 'literal_ownership19_tree_plus_exact_builder20_postimage',
        'dependency_candidate': BASE,
        'actual_canonical_merge': CANONICAL,
        'builder_only_candidate': BUILD,
        'actual_repaired_composition': COMPOSITION,
        'builder_entry': BUILDER_ENTRY,
        'changed20_paths': [BUILDER],
        'new20_paths': [OWNER],
        'negative_controls': controls(now, expected),
        'inherited19_proof': inherited,
        'historical_perf01_changed_or_waived': False,
        'canonical_admission_granted_by_this_source_guard': False,
    }
