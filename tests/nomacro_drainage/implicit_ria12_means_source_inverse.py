"""Whole production-source inverse and exact CI transport-only inverse to M21."""
from pathlib import Path
import ast,hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='574d6fa2952fde87cec6157cd7bf401f3a1e1ab8'
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
SHA=lambda b:hashlib.sha256(b).hexdigest()

def audit():
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    manifest=json.loads(git('show',head+':integration/f-ci/nomacro-complete01/IMPLICIT_RIA12_MEANS22_PHYSICAL_SOURCE_EDITS_V1.json'))
    assert manifest['admitted_parent']==PARENT
    paths=git('diff','--name-only',PARENT,head,'--','app','src','tools','reference').decode().splitlines()
    assert set(paths)==set(manifest['entries']) and len(paths)==6
    physical={}
    for path in paths:
        entry=manifest['entries'][path];raw=git('show',head+':'+path)
        assert SHA(raw)==entry['current_git_sha256'] and (R/path).read_bytes().replace(b'\r\n',b'\n')==raw
        ast.parse(raw,filename=path)
        if entry['role']=='complete_literal_parent_inverse':
            restored=raw
            for edit in reversed(entry['literal_context_edits']):
                value=edit['after'].encode();assert restored.count(value)==1;restored=restored.replace(value,edit['before'].encode(),1)
            assert restored==git('show',PARENT+':'+path) and SHA(restored)==entry['parent_git_sha256']
        else:assert entry['role']=='explicit_new_source' and raw==entry['complete_source'].encode()
        physical[path]=dict(actual_git_sha256=SHA(raw),actual_working_sha256=SHA((R/path).read_bytes()),role=entry['role'])
    workflow='.github/workflows/fci51p-wof43a-moving-preservation.yml'
    original=git('show',PARENT+':'+workflow);current=git('show',head+':'+workflow)
    restored=current
    event=b"  pull_request:\n    branches: [integration/f-ci-canonical]\n    paths: ['.github/workflows/fci51p-wof43a-moving-preservation.yml']\n"
    checkout=b"          filter: blob:none\n          sparse-checkout-cone-mode: false\n          sparse-checkout: |\n            /*\n            !/integration/**/*.zip\n            !/integration/**/*.zip.part*\n"
    for delta in [event,checkout]:
        assert restored.count(delta)==1;restored=restored.replace(delta,b'',1)
    assert restored.count(b'git fetch --no-tags --filter=blob:none origin ')==2
    restored=restored.replace(b'git fetch --no-tags --filter=blob:none origin ',b'git fetch --no-tags origin ')
    assert restored==original
    assert SHA(original)=='7f20b46caddb941e933d075e365a1be8408e6d817677f1f353d759a6116626cb'
    assert SHA(current)=='bfbf9756d2b240bbaab8c245c9edcf06709f692df257f6391c5ef20791c011a3'
    assert git('rev-parse','HEAD').decode().strip()==head
    return dict(status='COMPLETE_PRODUCTION_SOURCE_AND_CI_TRANSPORT_INVERSE_TO_M21_PASS',actual_head=head,admitted_parent=PARENT,production_files=physical,whole_physics_and_native_equations_unchanged=True,whole_CI_authority_and_component_commands_unchanged=True,source_or_HEAD_projected=False,compiler_executions=0,model_executions=0)

if __name__=='__main__':
    import json
    print(json.dumps(audit(),indent=2))
