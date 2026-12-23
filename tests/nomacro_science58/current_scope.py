"""Current composed open thermal boundary; preserve actual admitted source and scopes."""
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='2f3bebe640462401bc34a7b05c2f8881a021b61c'
PINS=['2f3bebe640462401bc34a7b05c2f8881a021b61c', 'c1b8198be4c99c57326495e7c61fc3f118a911f9', '9d50bb9e7e1f835dc236023bb9306516f0387be8', '4078d537bfd6e510b8120eeb79b8e77024b17b2b', 'b08a531e2b8b025e5e66ebfc6f80391cd5d47a06', 'cf16dc55ada061367bb24e0d2468f61e8f2f1b4d', '743f0be0966e96110e4ffbedd38ad574bfa851ec', '6b90e0e811fb1ec52a431e1925982bf9d8a1c443', 'a6b3a2d453da5c650e90f2480911b0ec04628a63', '273d74f02bff166ecf7b950fb9720aa97b6554e8', 'fb95322bc03cf028c8ae531177f828640dc985df', '4dadb5a1a68ecf41adb0810435f6f690f519585e', 'f50dcf99a73c92411352790b8ce780499ac90528', 'f4db2b2688340634f4d2e998b9eb1452d08f8d9a', '7deab37459d9bc7a64815f213d99c9a205705969', 'f2515ae8ad68cbe53cc2aff0fa68385889839a60', '3efe1dda667e0f0201f94eec78122810e25e3da1', '21d9022d4984203d9f5dc87c319d693752b6f395']
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for h,n in[row.split(b'\t',1)]}
def blob(ref,name):return git('show',ref+':'+name)
def validate(current,read):
    contract=json.loads(blob('HEAD','tests/nomacro_science58/CURRENT_SOURCE_CONTRACT_V1.json'));old=tree(BASE);hooks=contract['shared_inverse_insertions']
    for name,row in old.items():
        if name in hooks:
            body=read(name)
            for hook in hooks[name]:
                b=hook.encode();assert body.count(b)==1,('Missing/duplicated actual dispatch',name);body=body.replace(b,b'',1)
            assert body==blob(BASE,name),('Changed old shared admission body',name)
        else:assert current.get(name)==row,('Changed admitted source or closed owner',name)
    added=sorted(set(current)-set(old))
    for name in added:assert name.startswith(('tests/nomacro_science58/','integration/nomacro-science58/'))or name in('src/process/mod_open_soil_energy58.f90','.github/workflows/nomacro-science58.yml'),name
    assert 'src/process/mod_open_soil_energy58.f90'in added
    return dict(preserved_old_entries=len(old),new_paths=added,all_old_physics_and_closed_owners_literal=True,shared_dispatch_inverse_exact=True)
def check():
    if os.environ.get('GITHUB_ACTIONS')=='true':
        missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
        if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
    assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD')
    return dict(status='CURRENT_OPEN_SOIL_FULL_ENERGY_MACRO_TABLE12_AND_ALL_OLD_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda name:blob('HEAD',name)),compiler_executions=0,model_executions=0)
