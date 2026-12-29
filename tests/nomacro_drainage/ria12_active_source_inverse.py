"""Whole production-source inverse to actual M22, including declared signed-pressure correction."""
from pathlib import Path
import ast,hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='3f06c8bacc5c9bc6d5710cf98fb415b72c19c5d1'
PREFIX='integration/f-ci/nomacro-complete01/'
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
SHA=lambda b:hashlib.sha256(b).hexdigest()


def audit():
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    manifest=json.loads(git('show',head+':'+PREFIX+'RIA12_ACTIVE_CONSTITUTIVE23_PHYSICAL_SOURCE_EDITS_V1.json'))
    assert manifest['admitted_parent']==PARENT and manifest['new_native_semantic_version']==2
    assert manifest['declared_reference_correction']=='NOMACRO-RIA12-SIGNED-PHYSICAL-PRESSURE-VAPOR-01'
    assert manifest['actual_pressure_state_or_inputs_normalized'] is False and manifest['mass_or_nonlinear_limits_relaxed'] is False
    paths=git('diff','--name-only',PARENT,head,'--','app','src','tools','reference').decode().splitlines()
    assert set(paths)==set(manifest['entries']) and len(paths)==13
    physical={}
    for path in paths:
        entry=manifest['entries'][path];raw=git('show',head+':'+path)
        assert SHA(raw)==entry['current_git_sha256']
        working=(R/path).read_bytes();assert working.replace(b'\r\n',b'\n')==raw
        if path.endswith('.py'):ast.parse(raw,filename=path)
        if entry['role']=='complete_literal_parent_inverse':
            restored=raw
            for edit in reversed(entry['literal_context_edits']):
                value=edit['after'].encode();assert restored.count(value)==1
                restored=restored.replace(value,edit['before'].encode(),1)
            assert restored==git('show',PARENT+':'+path) and SHA(restored)==entry['parent_git_sha256']
        else:assert entry['role']=='explicit_new_source' and raw==entry['complete_source'].encode()
        physical[path]=dict(actual_git_sha256=SHA(raw),actual_working_sha256=SHA(working),role=entry['role'])
    record=json.loads(git('show',head+':'+PREFIX+'CI_FSI35_FILTERED_CHECKOUT_CONTRACT_V1.json'))
    workflow=record['path'];before=git('show',PARENT+':'+workflow);after=git('show',head+':'+workflow);restored=after
    delta=record['whole_literal_inverse'];checkout=delta['checkout_insertion'].encode()
    assert restored.count(checkout)==delta['checkout_insertions']==2
    restored=restored.replace(checkout,b'')
    assert restored.count(delta['fetch_after'].encode())==delta['fetch_replacements']==1
    restored=restored.replace(delta['fetch_after'].encode(),delta['fetch_before'].encode())
    assert restored==before and SHA(before)==record['parent_git_sha256'] and SHA(after)==record['current_git_sha256']
    assert git('rev-parse','HEAD').decode().strip()==head
    return dict(status='WHOLE_ACTIVE_RIA_PRODUCTION_AND_CI_TRANSPORT_INVERSE_TO_M22_PASS',actual_head=head,admitted_parent=PARENT,production_files=physical,consistent_original_equations_unchanged=True,declared_reference_correction=manifest['declared_reference_correction'],pressure_state_or_inputs_normalized=False,mass_or_nonlinear_limits_relaxed=False,native_semantic_version=2,whole_CI_authority_and_component_commands_unchanged=True,source_or_HEAD_projected=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(audit(),indent=2))
