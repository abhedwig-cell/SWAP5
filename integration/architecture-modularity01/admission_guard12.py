"""Read-only exact candidate / canonical admission; never infer a model rerun."""
import argparse
import json
from pathlib import Path
import subprocess
import urllib.request

P = Path(__file__).resolve().parent
R = P.parents[1]
CANDIDATE = '7b72249fbe555ad31216d24123166cd4d71791c8'
BASE = 'beac63c43d9eb4399a36611af2f9ab453190562c'
BRANCH = 'codex/architecture-active-macro-seasons12'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--postmerge', action='store_true')
    a = ap.parse_args()
    cred = dict(x.split('=', 1) for x in subprocess.check_output(
        ['git', 'credential', 'fill'], cwd=R,
        input=b'protocol=https\nhost=github.com\n\n').decode().splitlines() if '=' in x)
    def get(path):
        q = urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/' + path,
            headers={'Authorization': 'Bearer ' + cred['password'], 'Accept': 'application/vnd.github+json'})
        with urllib.request.urlopen(q, timeout=30) as reply:
            return json.load(reply)
    pr = get('pulls/2128')
    assert pr['head']['ref'] == BRANCH and pr['head']['sha'] == CANDIDATE
    assert pr['base']['ref'] == 'integration/f-ci-canonical'
    remote = get('git/ref/heads/integration/f-ci-canonical')['object']['sha']
    b2 = get('pulls/2122')
    assert b2['head']['sha'] == '9031001207c28010177f1f5955f2cd6692d3f35d'
    assert not b2['merged']
    tag = get('git/ref/tags/swap5-water-profiles-2026.12.11')['object']
    target = get('git/tags/' + tag['sha'])['object']['sha'] if tag['type'] == 'tag' else tag['sha']
    assert target == '63ca89974a4b2d0552c462d410a18ea977a0eaed'
    tree = {line.split('\t', 1)[1]: line.split()[2] for line in subprocess.check_output(
        ['git', 'ls-tree', '-r', CANDIDATE], cwd=R, text=True).splitlines()}
    closure = json.loads((P/'MACRO_EXECUTION_CLOSURE12.json').read_text())
    for group in ('model_execution_inputs', 'observation_and_oracle_inputs', 'source_gate_inputs', 'workflow'):
        for path, blob in closure[group].items():
            assert tree.get(path) == blob, (group, path)
    changed = subprocess.check_output(['git', 'diff', '--name-only', BASE, CANDIDATE], cwd=R, text=True).splitlines()
    assert not any(path.startswith(('src/', 'app/', 'tests/', 'tools/', 'reference/')) for path in changed)
    runs = [get('actions/runs/' + str(rid)) for rid in (49794749059, 49805857062, 49805856806, 49805944150)]
    for run in runs:
        assert run['head_sha'] == (closure['actual_Linux_actor'] if run['id'] == 49794749059 else CANDIDATE)
    reviews = get('pulls/2128/reviews?per_page=100')
    result = dict(candidate=CANDIDATE, base=BASE, remote_canonical=remote,
        execution_closure_literal=True, production_delta=[], reviews=reviews,
        independent_review_approval_claim=False, B2_head=b2['head']['sha'], release_tag=target,
        runs=[{k:r[k] for k in ('id','name','head_sha','event','status','conclusion')} for r in runs],
        full_fci='Not triggered: no production/test/canonical-workflow path changed. Impact selector BLOCKED_OWNER_SELECTION is resolved by explicit source19, actual macro12 matrix, actual annual11 matrix and RC1 owners; no broad FCI PASS claimed.')
    if a.postmerge:
        assert pr['merged'] and remote == pr['merge_commit_sha']
        commit = get('git/commits/' + remote)
        assert [x['sha'] for x in commit['parents']] == [BASE, CANDIDATE]
        expected = subprocess.check_output(['git','rev-parse',CANDIDATE+'^{tree}'],cwd=R,text=True).strip()
        assert commit['tree']['sha'] == expected
        result.update(canonical_merge=remote, exact_parents=True, exact_qualified_tree=True, git_commit=commit)
    else:
        assert not pr['merged'] and remote == BASE
    complete = all(r['status']=='completed' and r['conclusion']=='success' for r in runs)
    result['all_selected_success'] = complete
    (P/('POSTMERGE_GUARD12.json' if a.postmerge else 'PREMERGE_GUARD12.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('git_commit','reviews')}))
    assert complete, 'Selected admission still pending or failed; do not merge'


if __name__ == '__main__':
    main()
