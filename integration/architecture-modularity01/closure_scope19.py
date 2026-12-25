"""Finite successor of the qualified Biology14 source boundary for cache ownership.

The original full-season evidence belongs to the exact Biology14 actor, not
this successor. The new provider's normal/foreign-scratch comparison is
separate actual evidence (run 51553671386). This guard grants no physical,
parallel, release or canonical admission.
"""
BASE = 'a9d5d0405686bcc83f35f3b7a942e4970b484831'
IMPLEMENTATION = '8064bd6858bc158874095a938ae75a82366189ba'
PREFIX = 'integration/architecture-modularity01/'
ENTRY = PREFIX + 'verify_scope.py'
OWNER = PREFIX + 'closure_scope19.py'
PROVIDER = 'src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90'


def finite_successor(now, baseline, implementation, owner_entry):
    assert set(implementation) == set(baseline), 'Ownership implementation changed tree inventory'
    changed = {p for p in baseline if baseline[p] != implementation[p]}
    assert changed == {PROVIDER}, ('Ownership implementation changed outside its provider', sorted(changed))
    expected = dict(baseline)
    expected[PROVIDER] = implementation[PROVIDER]
    assert OWNER not in expected
    expected[OWNER] = owner_entry
    assert set(now) == set(expected), ('Unreviewed ownership additions/deletions', sorted(set(now) ^ set(expected)))
    for path, prior in expected.items():
        if path == ENTRY:
            assert now[path].startswith('100644 blob '), 'Invalid current entrypoint mode'
        else:
            assert now[path] == prior, ('Changed inherited or ownership successor blob', path)
    return expected


def validate(now, read, tree, entry, git, owner_entry, validate18):
    baseline = tree(BASE)
    inherited = validate18(baseline, lambda p: git('show', BASE + ':' + p))
    assert inherited['proof_method'] == 'literal_canonical16_tree_plus_exact18_postimage'
    implementation = tree(IMPLEMENTATION)
    finite_successor(now, baseline, implementation, owner_entry)
    relevant = {PROVIDER, ENTRY, OWNER} | set(inherited['changed18_paths']) | set(inherited['new18_paths'])
    for path in relevant:
        assert entry(read(path)) == now[path], ('Current reader differs from literal tree', path)
    return {
        'status': 'LITERAL_BIOLOGY18_AND_FINITE_WORKSPACE19_SOURCE_BOUND',
        'proof_method': 'literal_candidate18_tree_plus_exact19_ownership_postimage',
        'dependency_candidate': BASE,
        'exact19_postimage': IMPLEMENTATION,
        'changed19_paths': [PROVIDER],
        'new19_paths': [OWNER],
        'inherited18_proof': inherited,
        'actual_focused_ownership_run': 51553671386,
        'original_full_season_actor': BASE,
        'historical_inverse_reexecuted': False,
        'HEAD_projected': False,
        'canonical_admission_granted_by_this_source_guard': False,
    }
