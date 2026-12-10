"""Composed current source boundary; all admitted old bodies stay literal."""
import hashlib
import os
from pathlib import Path
import subprocess
from tests.nomacro_science54.current_scope import PINS as PAST_PINS

ROOT=Path(__file__).resolve().parents[2]
BASE='4a2af310e923d2db28ae276cb682b9b6022ccd85'
SCI='61664c09ade48b4554aa7c897fe367767a7e06ba'
FCI='.github/workflows/fci-canonical.yml'
PUB='tests/nomacro_drainage/frost_publication_scope.py'
RC1='.github/workflows/joint-rc1-admission.yml'
HOOK='if [[ -f tests/nomacro_science55/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_science55/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-science55.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-science55.json\n'
PUBHOOK="    if (Path(__file__).resolve().parents[2]/'tests/nomacro_science55/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_science55/verify.py'\n        spec=importlib.util.spec_from_file_location('science55_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"
RC1HOOK="if Path('tests/nomacro_science55/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_science55/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_science55/verify.py','--output',str(out/'RESULT.json')]]\n          el"
PHYSICS=['tests/nomacro_science55/build_run.py', 'tests/nomacro_science55/constitutive.py', 'tests/nomacro_science55/CONSTITUTIVE_SELECTION_V1.json', 'tests/nomacro_science55/energy_scope.py', 'tests/nomacro_science55/EQUATION_OBSERVATION_SELECTION_V1.json', 'tests/nomacro_science55/equation_observer.py', 'tests/nomacro_science55/prepare_cache.py', 'tests/nomacro_science55/PROSPECTIVE_ORIGINAL_RETRY_V1.json', 'tests/nomacro_science55/read.py', 'tests/nomacro_science55/read_equations.py', 'tests/nomacro_science55/render.py', 'tests/nomacro_science55/retain.py']
READERS={}

PINS=list(dict.fromkeys([*PAST_PINS,BASE,SCI,
    'a466613c28256106bc8306f53134b0140afc616c',
    '0712366677ae5f4dfd8f17998660683669dcd738',
    '1619152b28bdae769df342612fc89348300a0286',
    'a9417e0097e7b654820ced397e584ad494d1d407',
    '40bba7010ca7f539feb88a8764d1e4546cb335f4',
    '5059f4a33eb76ac5fbe3347ee6d96a3abb4db679',
    'd23de1c43580f3ddc5ff4299023244bce881c47c',
    '16fef8273d466a5098a7922c00e3210163b88d71',
    '5ca5a454483a906f0616bac389a0f50e91895a28',
    '4d8b773e6c7b82dc194c2d8b9bf0473e3cf8cc80',
    '79461f393789cde840dc981792d165caf1664f43',
    '5fbe8c283deb179e20ed4efa021be5fef1e824cd',
    '394348f16678e1729dddfcecae771a3fea68aa87',
    '02af36148c418631abaf3dff953a5196a2541041',
    '66171678fbd6e5f900a282b2180ad0d555a2f957',
    '84532cb68148c191015f85653927dd3f20483570',
    'c0d09d8fee99fe2400a56fda7c66e150a1665f42',
    '0e4349eb53d281b643ee886feb001b955d70140a',
    '3789034ccd6d0e0dcff819b229d78441c3397610',
    '651e3472b06800bda5e5ff7f6e8d9193466dcabe',
    'b182e1ae8085b53a177b86812284b964d6b0be7b',
    'f74da47ad42cc55762247350566f862cfd883db8',
    '77d881dfb03dbe13bc573491efae7fc76c97e8bf',
    'aac46f2517ef313aeabd71f31c5cf1130d0abac2',
    'e9641df4fe799bcd0614ed822e4b9bc78802fbf8',
    'fc7afadb7bacb138e2c51d27c3c1cdff8c93910e',
    '640cac33aae5aa543edebf39a6e396c4457535c0',
    'efb9f017f95f596df89510e9f66706b027d81be8']))


def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def blob(ref,name):return git('cat-file','blob',ref+':'+name)
def tree(ref):
    return {n.decode():h.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0')
            if row for h,n in [row.split(b'\t',1)]}
def row_for(body):return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()


def validate(current,read):
    old=tree(BASE)
    for name,row in old.items():
        if name in [FCI,PUB,RC1]:
            body=read(name);assert current.get(name)==row_for(body)
            hooks=[HOOK,ARTIFACT] if name==FCI else [PUBHOOK if name==PUB else RC1HOOK]
            for hook in hooks:
                assert body.count(hook.encode())==1
                body=body.replace(hook.encode(),b'',1)
            assert body==blob(BASE,name),('Changed admitted dispatch',name)
        else:assert current.get(name)==row,('Changed admitted source/evidence/closed owner',name)
    added=sorted(set(current)-set(old))
    for name in added:
        assert name in [] or name.startswith(('tests/nomacro_science55/','integration/nomacro-science55/')),name
    science=tree(SCI)
    for name in PHYSICS:assert current.get(name)==science[name],('Changed original55 diagnostic dependency',name)
    for name,ref in READERS.items():assert current.get(name)==tree(ref)[name],('Changed qualified independent reader',name)
    return dict(old_entries=len(old),new_paths=added,
                all_old_production_physics_and_closed_owners_literal=True,
                only_three_inverse_exact_shared_dispatch_insertions=True,
                preserved_local_diagnostic_dependencies=len(PHYSICS)+len(READERS))


def check():
    if os.environ.get('GITHUB_ACTIONS')=='true':
        missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,
                 env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
        if missing:
            env=dict(os.environ);env.pop('GIT_NO_LAZY_FETCH',None)
            subprocess.check_call(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,env=env)
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD')
    return dict(status='CURRENT_LOCAL_RETRY_AND_ENERGY_CONTRACT_WITH_ALL_CANONICAL_PHASE11_SOURCE_PRESERVED',
        baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),
        actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),
        **validate(tree('HEAD'),lambda p:blob('HEAD',p)),
        old_closed_owners_executed=False,old_owner_HEAD_projected=False,
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
