"""Complete current physical-source inverse to genuine admitted M20."""
import ast,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
PARENT='ac6721b1c9b1303e2e7643352400415ff8489cc6'
MANIFEST='integration/f-ci/nomacro-complete01/IMPLICIT_RIA12_NOHEAT_STATE21_PHYSICAL_SOURCE_EDITS_V1.json'
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
SHA=lambda b:hashlib.sha256(b).hexdigest()


def audit():
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    manifest=json.loads(git('show',head+':'+MANIFEST));assert manifest['admitted_parent']==PARENT
    paths=git('diff','--name-only',PARENT,head,'--','app','src','tools','reference').decode().splitlines()
    assert set(paths)==set(manifest['entries']) and len(paths)==9
    reports={}
    for path in paths:
        raw=git('show',head+':'+path);entry=manifest['entries'][path]
        assert SHA(raw)==entry['current_git_sha256'] and (R/path).read_bytes().replace(b'\r\n',b'\n')==raw
        if path.endswith('.py'):ast.parse(raw,filename=path)
        restored=raw
        if entry['role']=='complete_literal_parent_inverse':
            for edit in reversed(entry['literal_context_edits']):
                after=edit['after'].encode();assert restored.count(after)==1;restored=restored.replace(after,edit['before'].encode(),1)
            assert restored==git('show',PARENT+':'+path) and SHA(restored)==entry['parent_git_sha256']
        else:assert entry['role']=='explicit_new_source'
        reports[path]=dict(actual_git_sha256=SHA(raw),actual_working_sha256=SHA((R/path).read_bytes()),role=entry['role'])
    assert git('rev-parse','HEAD').decode().strip()==head
    return dict(status='COMPLETE_CURRENT_PHYSICAL_SOURCE_INVERSE_TO_GENUINE_M20_PASS',actual_head=head,admitted_parent=PARENT,files=reports,compiler_executions=0,model_executions=0,HEAD_or_scientific_identity_projected=False)
