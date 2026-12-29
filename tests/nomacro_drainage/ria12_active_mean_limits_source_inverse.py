"""Whole physical-source and CI transport inverses to actual M23 admission."""
import ast,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
E=R/'integration/f-ci/nomacro-complete01'
PARENT='49ce65ebbba6791eb1a9790295ea7ae28d507e4a'
PREFIX='integration/f-ci/nomacro-complete01/'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)


def audit():
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    manifest=json.loads((E/'HYDRAULIC24_PHYSICAL_SOURCE_EDITS_V1.json').read_bytes())
    assert manifest['admitted_parent']==PARENT
    assert manifest['declared_numerical_correction']=='NOMACRO-RIA12-EXACT-ZERO-MEAN-LIMITS-01'
    for key in ['actual_K_or_pressure_normalized','mass_or_nonlinear_limits_relaxed','native_state_or_codec_changed']:assert manifest[key] is False
    paths=git('diff','--name-only',PARENT,head,'--','app','src','tools','reference').decode().splitlines()
    assert set(paths)==set(manifest['entries']) and len(paths)==4
    observed={}
    for path in paths:
        entry=manifest['entries'][path];raw=git('show',head+':'+path)
        assert SHA(raw)==entry['current_git_sha256']
        working=(R/path).read_bytes();assert working.replace(b'\r\n',b'\n')==raw
        ast.parse(raw,filename=path)
        if entry['role']=='complete_literal_parent_inverse':
            restored=raw
            for edit in reversed(entry['literal_context_edits']):
                after,before=edit['after'].encode(),edit['before'].encode()
                assert restored.count(after)==1
                restored=restored.replace(after,before,1)
            assert restored==git('show',PARENT+':'+path) and SHA(restored)==entry['parent_git_sha256']
        else:
            assert entry['role']=='explicit_new_source' and path=='app/hybrid_water/ria12_active_mean_limits.py'
            assert raw==entry['complete_source'].encode()
        observed[path]=dict(actual_git_sha256=SHA(raw),actual_working_sha256=SHA(working),role=entry['role'])
    contract=json.loads(git('show',head+':'+PREFIX+'CI_HYDRAULIC24_FILTERED_CHECKOUT_CONTRACT_V1.json'))
    assert contract['actual_parent']==PARENT and len(contract['files'])==9
    workflows={}
    for path,entry in contract['files'].items():
        before=git('show',PARENT+':'+path);after=git('show',head+':'+path)
        old,new=bytes.fromhex(entry['before_hex']),bytes.fromhex(entry['after_hex'])
        assert after.count(new)==1 and after.replace(new,old,1)==before
        assert SHA(before)==entry['original_sha256'] and SHA(after)==entry['proposed_sha256']
        assert b'fetch-depth: 0\n' in old and b'fetch-depth: 0\n' in new
        workflows[path]=dict(original_sha256=SHA(before),actual_current_sha256=SHA(after),whole_inverse_exact=True)
    fsi='.github/workflows/fsi-as36-plate-ponded-closed-implicit-cde-reject64-canonical-preservation.yml'
    # The M23 CI inverse remains immutable; inspect its actual declared path.
    record=json.loads(git('show',PARENT+':'+PREFIX+'CI_FSI35_FILTERED_CHECKOUT_CONTRACT_V1.json'))
    fsi=record['path'];assert git('show',head+':'+fsi)==git('show',PARENT+':'+fsi)
    assert git('rev-parse','HEAD').decode().strip()==head
    return dict(status='WHOLE_ACTIVE_RIA_MEAN_LIMIT_SOURCE_AND_NINE_CI_TRANSPORT_INVERSES_PASS',actual_head=head,actual_admitted_parent=PARENT,production_files=observed,workflow_transport=workflows,prior_FSI_transport_literal=True,native_state_or_codec_changed=False,actual_K_or_pressure_normalized=False,mass_or_nonlinear_limits_relaxed=False,source_or_HEAD_projected=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':print(json.dumps(audit(),indent=2))
