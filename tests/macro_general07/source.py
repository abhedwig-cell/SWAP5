"""Actual successor dependency guard; never replay a closed owner at a projected HEAD."""
import functools,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='f5cd75edf5a3cf84bffdae7a7c344887e01abf2d'
PRODUCTION_SEAL='40dba202d36'
MAPPING='src/adapter/mod_fmr_macropore_v5_input_mapping.f90'
NEW_PRODUCTION={'app/hybrid_water/macro_inventory_general07.py','app/hybrid_water/macro_material_general07.py'}
FCI='.github/workflows/fci-canonical.yml'
PUB='tests/nomacro_drainage/frost_publication_scope.py'
FCI_HOOK='''          if [[ -f tests/macro_general07/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_general07/verify.py --output "$RUNNER_TEMP/modular-feedback/macro-general07.json"
          el'''
FCI_OLD='''          if [[ -f tests/nomacro_energy43/verify.py ]]; then'''
FCI_ARTIFACT='              ${{ runner.temp }}/modular-feedback/macro-general07.json\n'
PUB_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/macro_general07/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_general07/verify.py'
        spec=importlib.util.spec_from_file_location('macro_general07_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''


def git(*args):
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*args],cwd=ROOT,env=env)


def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name.decode():header.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for header,name in[row.split(b'\t',1)]}


@functools.lru_cache(maxsize=1)
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
 for name,row in old.items():
  if name==MAPPING:
   body,prior=blob('HEAD',name),blob(BASE,name)
   assert body==blob(PRODUCTION_SEAL,name)
   assert body.split(b'  status=20\n',1)[1]==prior.split(b'  status=20\n',1)[1], 'Changed material/physical normalization expression'
  elif name==FCI:
   body,prior=blob('HEAD',name),blob(BASE,name)
   if body==prior:continue
   new=FCI_HOOK.encode()+FCI_OLD.encode()[10:]
   assert body.count(new)==1 and body.count(FCI_ARTIFACT.encode())==1
   assert body.replace(new,FCI_OLD.encode(),1).replace(FCI_ARTIFACT.encode(),b'',1)==prior
  elif name==PUB:
   body,prior=blob('HEAD',name),blob(BASE,name)
   if body==prior:continue
   assert body.count(PUB_HOOK.encode())==1 and body.replace(PUB_HOOK.encode(),b'',1)==prior
  else:assert current.get(name)==row,('Changed actual admitted predecessor dependency',name)
 for name in set(current)-set(old):
  assert name in NEW_PRODUCTION or name in{'.github/workflows/macro-general07.yml','docs/science/MACRO_V5_DIMENSIONED_MATERIAL07.md'}or name.startswith(('tests/macro_general07/','integration/macro-general07/')),name
 for name in NEW_PRODUCTION:assert blob('HEAD',name)==blob(PRODUCTION_SEAL,name),'Changed sealed production helper'
 return dict(scope='Actual dimensioned material successor: whole admitted predecessor preserved except sealed material input dimensions and exact optional successor hooks. Old owners never projected or replayed.',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),admission_parent=BASE,production_seal=git('rev-parse',PRODUCTION_SEAL).decode().strip(),old_paths_preserved=len(old),all_existing_normalization_expressions_literal=True,normal_Andelst_and_nonmacro_dispatch_literal=True,all_closed_science_owners_literal=True,native_calls=0,compiler_calls=0)


if __name__=='__main__':print(json.dumps(check()))
