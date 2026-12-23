"""Candidate71 source boundary; never execute or project a sealed older owner."""
import hashlib,json,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import blobs,git
from tests.nomacro_science71.source_inverse import inverse

ROOT=Path(__file__).resolve().parents[2]
BASE='392723bf2973d6a72c8fe9c3d1bf4e4621d4551e'
H=lambda b:hashlib.sha256(b).hexdigest()

def tree(ref):
    return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}

def check():
    actual=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    subprocess.run(['git','merge-base','--is-ancestor',BASE,actual],cwd=ROOT,check=True)
    contract=json.loads(blobs(actual,['tests/nomacro_science71/CANDIDATE_SOURCE_CONTRACT_V1.json'])['tests/nomacro_science71/CANDIDATE_SOURCE_CONTRACT_V1.json'])
    old,now=tree(BASE),tree(actual)
    changed=json.loads(blobs(actual,['tests/nomacro_science71/SOURCE_DERIVATION_V1.json'])['tests/nomacro_science71/SOURCE_DERIVATION_V1.json'])['files']
    before=blobs(BASE,changed);after=blobs(actual,changed)
    for path,entry in old.items():
        if path in changed:
            assert inverse(path,after[path])==before[path],('Changed old source outside explicit optional route',path)
        else:assert now.get(path)==entry,('Changed admitted source/application/closed owner',path)
    added=sorted(set(now)-set(old))
    for path in added:
        assert path.startswith(('tests/nomacro_science71/','integration/nomacro-science71/')) or path in contract['new_production_modules']+contract['native_workflows'],path
    compiled=blobs(actual,contract['qualified_compilation_sources'])
    for path,sha in contract['qualified_compilation_sources'].items():
        assert H(compiled[path])==sha,('Changed actual compiled scientific dependency',path)
    for path in ['app','reference']:
        assert git('rev-parse',actual+':'+path)==git('rev-parse',BASE+':'+path)
    assert actual==git('rev-parse','HEAD').decode().strip()
    return dict(actual_head=actual,baseline=BASE,three_old_source_inverses_exact=True,
                all_other_baseline_entries_literal=True,all_app_reference_and_closed_owners_literal=True,
                actual_compilation_sources_unchanged=len(compiled),new_paths=added,
                compiler_executions=0,model_executions=0)
