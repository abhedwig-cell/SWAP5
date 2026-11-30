"""Verify the complete literal physical-source inverse to genuine admitted M18."""
import argparse,ast,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
PARENT='443be49a250a0c80f7a2b38220267d2ac4429cf7'
MANIFEST='integration/f-ci/nomacro-complete01/HISTORICAL_TABULAR_IMPLICIT_STATE19_PHYSICAL_SOURCE_EDITS_V1.json'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)


def audit():
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    manifest=json.loads(git('show',head+':'+MANIFEST));assert manifest['admitted_parent']==PARENT
    changed=git('diff','--name-only',PARENT,head,'--','app','src','tools','reference').decode().splitlines()
    assert set(changed)==set(manifest['entries']) and len(changed)==9
    observations={}
    for path in changed:
        entry=manifest['entries'][path];raw=git('show',head+':'+path)
        assert SHA(raw)==entry['current_git_sha256']
        actual=(R/path).read_bytes();assert actual.replace(b'\r\n',b'\n')==raw
        if path.endswith('.py'):ast.parse(raw,filename=path)
        if 'literal_context_edits' in entry:
            restored=raw
            for edit in entry['literal_context_edits']:
                after,before=edit['after'].encode(),edit['before'].encode()
                assert restored.count(after)==1
                restored=restored.replace(after,before,1)
            assert restored==git('show',PARENT+':'+path)
            assert SHA(restored)==entry['parent_git_sha256']
        else:assert entry['role']=='explicit_new_source'
        observations[path]=dict(actual_working_sha256=SHA(actual),git_sha256=SHA(raw),
                                complete_literal_parent_inverse='literal_context_edits' in entry,
                                explicit_new_source='literal_context_edits' not in entry)
    assert git('rev-parse','HEAD').decode().strip()==head
    return dict(status='COMPLETE_CURRENT_PHYSICAL_SOURCE_INVERSE_TO_ADMITTED_M18_PASS',actual_observer=head,
                admitted_parent=PARENT,changed_physical_files=observations,other_physical_sources_exact_to_parent=True,
                actual_current_source_emissions_for_old_full_water_separately_proven=True,
                old_BUILD_identity_rebound=False,old_scientific_producer_rebound=False,compiler_executions=0,
                model_executions=0,canonical_admission=False,whole_completion='PARTIAL',whole_equivalence='NOT_QUALIFIED')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit()
    with a.output.open('x',encoding='utf8') as f:json.dump(q,f,indent=2);f.write('\n')
    print(q['status'],len(q['changed_physical_files']),flush=True)
