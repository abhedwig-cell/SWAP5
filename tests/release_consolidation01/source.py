"""Actual composed source guard for the bounded joint RC1 admission.

No closed owner is executed at a substituted HEAD. Existing source and science
are inherited only through literal Git identity against their real authorities.
"""
import functools,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='3f34757c7009657a755dd26308cf2104c28be655'
RELEASE='904aa205e1a0b94dbc0c109ff74bf9055f183768'
FCI='.github/workflows/fci-canonical.yml'
PUB='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/release_consolidation01/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/release_consolidation01/verify.py --output "$RUNNER_TEMP/modular-feedback/release-consolidation01.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/release-consolidation01.json\n'
PUBHOOK='''    if (Path(__file__).resolve().parents[2]/'tests/release_consolidation01/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/release_consolidation01/verify.py'
        spec=importlib.util.spec_from_file_location('release_consolidation01_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
DOCS={'docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
DOC_PREFIX='''<!-- SWAP5-JOINT-RC1-BEGIN -->
## Joint two-profile RC1 candidate integration (2026-12-09)

The bounded SWAP5 Water and optional Water + Macro v5 source candidate is
qualified for its recorded applications and Windows/Ubuntu O0/O2 contexts.
Canonical integration is recorded separately from a final general release/tag;
no final release or tag is authorized. The shared transactional/canonical modules
retain distinct admitted donor/FMR physical adapters. The second macro example
is manufactured verification, not a second authentic field validation. Existing
daily/cumulative, energy, historical-equivalence and rollback limits remain.
Current admission/recovery authority: integration/release-consolidation01/
CANONICAL_INTEGRATION.json and CANONICAL_ADMISSION_RECEIPT.json. User scope,
original failed roles, matrices and raw custody: RELEASE_REVIEW.md,
RELEASE_DECISION.json and raw/MANIFEST.json in the same work unit.

<!-- SWAP5-JOINT-RC1-END -->

'''
METADATA_SOURCE={'app/hybrid_water/fortran_build.py','app/hybrid_water/macro_project.py','app/hybrid_water/macro_project08.py','app/hybrid_water/macro_project08_build.py','tests/macro_release06/accepted_output_controls.py'}
MC_FILTER='          filter: blob:none\n'
MC_HOOKS={'.github/workflows/mc-sol01-column-input.yml':'''if [[ -f tests/release_consolidation01/verify.py ]]; then
            python -B tests/release_consolidation01/mc_controls.py --report "$RUNNER_TEMP/solute-column/qualification/rc1-controls.json"
            python -B tests/release_consolidation01/verify.py --output "$RUNNER_TEMP/solute-column/qualification/rc1-admission.json"
          el''', '.github/workflows/mc-sol01-swp-reader.yml':'''if [[ -f tests/release_consolidation01/verify.py ]]; then
            python -B tests/release_consolidation01/mc_controls.py --report "$RUNNER_TEMP/swp-reader/column/rc1-controls.json"
            python -B tests/release_consolidation01/verify.py --output "$RUNNER_TEMP/swp-reader/column/rc1-admission.json"
          el'''}
NEW={'tests/release_consolidation01/source.py','tests/release_consolidation01/verify.py','tests/release_consolidation01/test_source.py','tests/release_consolidation01/mc_controls.py','.github/workflows/joint-rc1-admission.yml','docs/science/SWAP5_JOINT_RC1.md'}
ADMISSION={'CANONICAL_INTEGRATION.json','CANONICAL_ADMISSION_RECEIPT.json','CANONICAL_CI_CUSTODY.json','CANONICAL_LOCAL_RESULT.json','CANONICAL_REVIEW_FINDINGS.json','CANONICAL_GIT_RECOVERY.json'}

def git(*args):
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
    if env.get('GITHUB_ACTIONS')!='true':env['GIT_NO_LAZY_FETCH']='1'
    return subprocess.check_output(['git',*args],cwd=ROOT,env=env)

def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name.decode():header.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for header,name in[row.split(b'\t',1)]}

def validate_mc(name,body):
    hook=MC_HOOKS[name].encode();extra=MC_FILTER.encode()
    assert body.count(hook)==body.count(extra)==1
    assert body.replace(hook,b'',1).replace(extra,b'',1)==blob(BASE,name),('Changed original MC model/test/control workflow',name)

def validate(old,release,current,read):
    for name,row in old.items():
        if name in METADATA_SOURCE:assert current.get(name)==release[name],('Qualified metadata/binding source changed',name)
        elif name in MC_HOOKS:validate_mc(name,read(name))
        elif name in (FCI,PUB):
            body,prior=read(name),blob(BASE,name)
            if name==FCI:
                assert body.count(HOOK.encode())==body.count(ARTIFACT.encode())==1
                assert body.replace(HOOK.encode(),b'',1).replace(ARTIFACT.encode(),b'',1)==prior
            else:assert body.count(PUBHOOK.encode())==1 and body.replace(PUBHOOK.encode(),b'',1)==prior
        elif name in DOCS:
            body=read(name);assert body.count(DOC_PREFIX.encode())==1 and body.replace(DOC_PREFIX.encode(),b'',1)==blob(BASE,name)
        else:assert current.get(name)==row,('Changed admitted canonical dependency',name)
    for name,row in release.items():
        if name not in old:assert current.get(name)==row,('Changed original RC source/evidence',name)
    for name in set(current)-set(old)-set(release):
        assert name in NEW or (name.startswith('integration/release-consolidation01/')and name.split('/')[-1]in ADMISSION and name.count('/')==2),('Unreviewed additional path',name)

@functools.lru_cache(maxsize=1)
def check():
    assert not git('status','--porcelain=v1','--untracked-files=all'), 'Dirty source checkout'
    assert not git('for-each-ref','--format=%(refname)','refs/replace'), 'Replacement refs refused'
    for ref in (BASE,RELEASE):git('merge-base','--is-ancestor',ref,'HEAD')
    old,release,current=tree(BASE),tree(RELEASE),tree('HEAD');validate(old,release,current,lambda n:blob('HEAD',n))
    return dict(status='ACTUAL_COMPOSED_CANONICAL_AND_QUALIFIED_RC_SOURCE_BOUND',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),canonical_predecessor=BASE,original_release_review=RELEASE,canonical_entries=len(old),original_release_entries=len(release),production_Fortran_and_reference_literal=True,old_closed_owner_methods_and_evidence_literal=True,RC_source_and_raw_evidence_literal=True,source_identity_metadata_changes_exact_qualified_bytes=True,old_owner_HEAD_projected=False,old_owner_replayed=False,model_calls=0,compiler_calls=0)
