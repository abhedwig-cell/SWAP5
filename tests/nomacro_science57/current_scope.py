"""Current composed boundary: preserve actual admitted source, add one validator."""
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='1e7dba5121f4b2b24d7e341402865d9930c9755c'
PINS=['1e7dba5121f4b2b24d7e341402865d9930c9755c', 'b58f63dd7e0592e7efe79f07441cc6811f0782b4', 'e68002d88ad00fa8331162461b0dab5e44ddfc50', '3bc8c65cc91c213374a9a0853259baba3b11323b', '5a7448dc5c8730cb7694da093616c05891ed3f33', 'bc721bc4adc4bef70208f40f19e44bb08a5e9272', '2b2577aa217d6ccd42f2e25bc98bbe2e461d631f', '45b3c85bb432f0fa9f8f3f15b0a09be64359e6ff', 'a2d01b04544c928dcf38bf58ad33a769735233fc', 'c2174d7b5b9d2623d5897b0b206da2a3622bb1e0', 'dc899426904e4a304ccc739cc0dab8b43df43aa5', '81b436a11a31e19192a89195b50107d0030a56ee']
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for h,n in[row.split(b'\t',1)]}
def blob(ref,name):return git('show',ref+':'+name)
def validate(current,read):
    contract=json.loads(blob('HEAD','tests/nomacro_science57/CURRENT_SOURCE_CONTRACT_V1.json'));old=tree(BASE);hooks=contract['shared_inverse_insertions']
    for name,row in old.items():
        if name in hooks:
            body=read(name)
            for hook in hooks[name]:
                b=hook.encode();assert body.count(b)==1,('Missing/duplicated actual dispatch',name);body=body.replace(b,b'',1)
            assert body==blob(BASE,name),('Changed old shared admission body',name)
        else:assert current.get(name)==row,('Changed admitted source or closed owner',name)
    added=sorted(set(current)-set(old))
    for name in added:assert name.startswith(('tests/nomacro_science57/','integration/nomacro-science57/'))or name in('src/process/mod_closed_soil_freezing57.f90','.github/workflows/nomacro-science57.yml'),name
    assert 'src/process/mod_closed_soil_freezing57.f90'in added
    return dict(preserved_old_entries=len(old),new_paths=added,all_old_physics_and_closed_owners_literal=True,shared_dispatch_inverse_exact=True)
def check():
    if os.environ.get('GITHUB_ACTIONS')=='true':
        missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
        if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
    assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD')
    return dict(status='CURRENT_GENERIC_WATER_PHASE_BINDING_ALL_OLD_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda name:blob('HEAD',name)),compiler_executions=0,model_executions=0)
