"""Prepare only the qualified ARCH-MOD03 CI successor in Git objects, without a second checkout."""
import argparse
import json
import os
from pathlib import Path
import subprocess

R = Path(__file__).resolve().parents[2]
PARENT = '515884d155ecee14b0eabc433363ea1abeff5cf0'
WORKFLOW = '.github/workflows/fci58p-fsi35-postimage-reconciliation.yml'
PREFIX = 'integration/architecture-modularity01/'
SPARSE = '            # ARCH-MOD03-BEGIN\n            /integration/architecture-modularity01/*.py\n            /integration/architecture-modularity01/*.json\n            # ARCH-MOD03-END\n'
RUN = '          # ARCH-MOD03-BEGIN\n          if [[ -f integration/architecture-modularity01/fsi35_replay.py ]]; then\n            python3 -B integration/architecture-modularity01/fsi35_replay.py --output "$RUNNER_TEMP/architecture-fsi35"\n            exit 0\n          fi\n          # ARCH-MOD03-END\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    out = a.output.resolve()
    assert out.is_dir() and R not in out.parents
    def git(*args, data=None, env=None):
        return subprocess.check_output(['git', *args], input=data, cwd=R, env=env)
    def old(path):
        return git('show', PARENT+':'+path).decode()
    workflow = old(WORKFLOW)
    needle = '            /src/\n'
    assert workflow.count(needle)==1
    workflow = workflow.replace(needle, needle+SPARSE,1)
    needle = '        run: bash tests/fci/run_fci93_fsi35_semantic_successor_preservation.sh\n'
    assert workflow.count(needle)==1
    workflow = workflow.replace(needle, '        run: |\n'+RUN+'          bash tests/fci/run_fci93_fsi35_semantic_successor_preservation.sh\n',1)
    # Register exact inverse: the historical dispatch is otherwise literal.
    inverse = workflow.replace(SPARSE,'').replace('        run: |\n'+RUN+'          bash tests/fci/run_fci93_fsi35_semantic_successor_preservation.sh\n',needle)
    assert inverse==old(WORKFLOW)
    guard = old(PREFIX+'verify_scope.py')
    needle = "DISPATCH = {"
    assert guard.count(needle)==1
    guard = guard.replace(needle, 'DISPATCH = {'+repr(WORKFLOW)+', ',1)
    # Inversion includes the YAML scalar conversion, preserving all old bytes.
    block = ('        run: |\n'+RUN+'          bash tests/fci/run_fci93_fsi35_semantic_successor_preservation.sh\n')
    # inverse_hooks only removes additions. Represent conversion separately
    # below instead of weakening the old owner contract.
    needle = 'def inverse_hooks(body, path):\n'
    special = ('    if path == '+repr(WORKFLOW)+':\n'
       '        assert body.count('+repr(SPARSE.encode())+') == 1\n'
       '        assert body.count('+repr(block.encode())+') == 1\n'
       '        return body.replace('+repr(SPARSE.encode())+", b'', 1).replace("+repr(block.encode())+', '+repr(('        run: bash tests/fci/run_fci93_fsi35_semantic_successor_preservation.sh\n').encode())+', 1)\n')
    guard = guard.replace(needle,needle+special,1)
    paths = {WORKFLOW:workflow.encode(), PREFIX+'verify_scope.py':guard.encode(),
             PREFIX+'fsi35_replay.py':(R/PREFIX/'fsi35_replay.py').read_bytes()}
    env = {**os.environ,'GIT_INDEX_FILE':str(out/'index')}
    git('read-tree',PARENT,env=env)
    for path,body in paths.items():
        blob = git('hash-object','-w','--stdin',data=body).decode().strip()
        git('update-index','--add','--cacheinfo','100644,'+blob+','+path,env=env)
    tree = git('write-tree',env=env).decode().strip()
    commit = git('commit-tree',tree,'-p',PARENT,data=b'ARCH-MOD03 select exact successor and replay immutable F-SI35 native matrix\n').decode().strip()
    delta = git('diff','--name-only',PARENT,commit).decode().splitlines()
    assert set(delta)==set(paths)
    assert git('rev-parse',PARENT+':src')==git('rev-parse',commit+':src')
    record = dict(parent=PARENT,commit=commit,tree=tree,changed_paths=delta,production_src_unchanged=True,
        source_guard_and_fsi35_native_pass=False, no_release_or_tag=True)
    (out/'CANDIDATE.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record))


if __name__ == '__main__':
    main()
