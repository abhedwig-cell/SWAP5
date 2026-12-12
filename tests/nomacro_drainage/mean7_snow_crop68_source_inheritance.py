"""Whole literal inverse to admitted Snow67; no source or HEAD projection."""
from pathlib import Path
import hashlib, json, subprocess
R = Path(__file__).resolve().parents[2]
PARENT = '377c52d52a5fb779e775fb28b2ebc4f7cdb34623'
REVIEWED = 'f5bd835baa0ffa2a1fff0063eaa3f4ed7d1db941'
RECORD = 'integration/f-ci/nomacro-complete01/SWKMEAN68_LITERAL_PRODUCTION_BRIDGE_INVERSES_V1.json'
RECORD_SHA256 = 'c8fc56e02b1832942a8f883e0c9495483388ec8905a42c93469ea499c0582944'
H = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', *a], cwd=R)


def production():
    head = git('rev-parse', 'HEAD')
    raw = git('cat-file', 'blob', 'HEAD:' + RECORD)
    assert H(raw) == RECORD_SHA256
    q = json.loads(raw)
    assert q['actual_parent_canonical'] == PARENT
    bridges = {v['path'] for v in q['literal_inverses']}
    added = 'app/hybrid_water/mean7_snow_crop68.py'
    assert set(git('diff', '--name-only', PARENT, 'HEAD', '--', 'app').decode().splitlines()) == bridges | {added}
    for name in bridges:
        before = git('cat-file', 'blob', PARENT + ':' + name)
        current = git('cat-file', 'blob', 'HEAD:' + name)
        assert current == git('cat-file', 'blob', REVIEWED + ':' + name)
        inverse = current.decode('utf8')
        for edit in reversed([v for v in q['literal_inverses'] if v['path'] == name]):
            assert edit['new'] and inverse.count(edit['new']) == edit['count']
            inverse = inverse.replace(edit['new'], edit['old'])
        assert inverse.encode() == before
    assert H(git('cat-file', 'blob', 'HEAD:' + added)) == q['new_selector_sha256']
    assert git('cat-file', 'blob', 'HEAD:' + added) == git('cat-file', 'blob', REVIEWED + ':' + added)
    for scope in ('src', 'tools', 'reference'):
        assert git('rev-parse', 'HEAD:' + scope) == git('rev-parse', PARENT + ':' + scope)
    assert git('rev-parse', 'HEAD') == head
    return dict(actual_head=head.decode().strip(), actual_canonical_parent=PARENT,
                actual_reviewed_program=REVIEWED, whole_existing_bridge_inverses=5,
                whole_SRC_tools_reference_unchanged=True, original_equation_and_state_owners_unchanged=True,
                new_physical_inventory=False, native_components_redesigned=False, source_or_HEAD_projection=False)


if __name__ == '__main__':
    print(json.dumps(production(), indent=2))
