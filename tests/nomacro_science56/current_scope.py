"""Current composed boundary: preserve actual admitted source, add one validator."""
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='33206bed6a5dfee9133dd01490894383ce3cb9c9'
PINS=[BASE,'ac74ba1bcad2dd095d3941af242b336d41dae36e','b5822c0d859fe5c68a25ada6c679c606f5ceb3bb','4db053a5ae5dbc61d986536d9e9e6534a0c86c96','0cba5e461573aa75203a7398b87f8159f8ba8076','b61005482e45694e37757a5ae1de9d8634c55e11','85605f691f85b7a2724e5cb0797fd685fe71961e','8e45149c2c7fbb83645993a8c9f178be8ea05c77','e2a934c35c9d6a6e2e9400b14f932570af63a221','e4078262ec6d9497f9c99e9f8268ed78e1a9fd49','4338c9b388769aeac06e3646a9233db5a7953b46','1f9ac4e42bc0c9506cc84bb6f5b63938ee92ffb7']
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for h,n in[row.split(b'\t',1)]}
def blob(ref,name):return git('show',ref+':'+name)
def validate(current,read):
    contract=json.loads(blob('HEAD','tests/nomacro_science56/CURRENT_SOURCE_CONTRACT_V1.json'));old=tree(BASE);hooks=contract['shared_inverse_insertions']
    for name,row in old.items():
        if name in hooks:
            body=read(name)
            for hook in hooks[name]:
                b=hook.encode();assert body.count(b)==1,('Missing/duplicated actual dispatch',name);body=body.replace(b,b'',1)
            assert body==blob(BASE,name),('Changed old shared admission body',name)
        else:assert current.get(name)==row,('Changed admitted source or closed owner',name)
    added=sorted(set(current)-set(old))
    for name in added:assert name.startswith(('tests/nomacro_science56/','integration/nomacro-science56/'))or name in('src/process/mod_soil_phase_inventory_binding56.f90','.github/workflows/nomacro-science56.yml'),name
    assert 'src/process/mod_soil_phase_inventory_binding56.f90'in added
    return dict(preserved_old_entries=len(old),new_paths=added,all_old_physics_and_closed_owners_literal=True,shared_dispatch_inverse_exact=True)
def check():
    if os.environ.get('GITHUB_ACTIONS')=='true':
        missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
        if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
    assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD')
    return dict(status='CURRENT_GENERIC_WATER_PHASE_BINDING_ALL_OLD_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda name:blob('HEAD',name)),compiler_executions=0,model_executions=0)
