"""Whole production adapter inverse; unchanged original and kernel authority."""
import ast,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
PARENT='03ed8c1158115a7d949c5b9ab1abb551bd438af3'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def inverse():
    q=json.loads(git('show','HEAD:integration/f-ci/nomacro-complete01/ROOT_CONCENTRATION28_SOURCE_EDITS_V1.json'))
    assert q['parent_canonical']==PARENT and len(q['files'])==4 and len(q['new_files'])==3
    changed=set(git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())
    assert changed==set(q['files'])|set(q['new_files'])
    assert not git('diff','--name-only',PARENT,'HEAD','--','src')
    def bodies(raw):
        lines=raw.decode().splitlines(keepends=True)
        return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    observed={}
    for path,item in q['files'].items():
        old=git('show',PARENT+':'+path);new=git('show','HEAD:'+path)
        assert SHA(old)==item['parent_sha256'] and SHA(new)==item['actual_sha256']
        assert old.decode()==item['whole_parent_text'] and new.decode()==item['whole_current_text']
        a,b=bodies(old),bodies(new);assert a.keys()==b.keys()
        assert {k for k in a if a[k]!=b[k]}==set(item['allowed_changed_functions'])
        observed[path]=dict(parent_sha256=SHA(old),actual_sha256=SHA(new),all_other_function_bodies_literal=True)
    for path,digest in q['new_files'].items():assert SHA(git('show','HEAD:'+path))==digest
    root='reference/swap-4.3.1/patches/NOMACRO-ROOT-MASS-CONCENTRATION-01/'
    manifest=json.loads(git('show','HEAD:'+root+'manifest.json'))
    assert manifest['original_archive_sha256']=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    assert manifest['evidence_commit']=='6390d5f467562b56dfe51cd3eb5a441d167e3476'
    assert manifest['raw_sha256']=='8036d6d21cd8ebe41dc20d4ee585855352cdeb42f69a8388233344ec92f2f799'
    assert not git('diff','--name-only',PARENT,'HEAD','--','reference/swap-4.3.1/source-archives','reference/swap-4.3.1/projects','reference/swap-4.3.1/b0','reference/swap-4.3.1/b1-manifest.yml')
    return dict(status='WHOLE_FOUR_ADAPTER_FILES_EXPLICIT_TWO_EXPRESSION_REFERENCE_AND_NATIVE_IDENTITY_BOUND',
        files=observed,new_files=q['new_files'],kernel_and_original_B0_archives_inputs_and_B1_lineage_literal=True,
        correction_is_explicit_reference_not_kernel_compatibility_switch=True,
        original_literal_execution_and_corrected_reference_separate=True,whole_science='NOT_QUALIFIED',compiler_executions=0,model_executions=0)
