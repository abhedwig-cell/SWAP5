"""Actual-source successor guard; never project or replay a closed owner."""
import functools,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='ccfa5f31826ff35d645fac2b7c83089ca9a1a75c'
PRODUCTION_SEAL='440eafc4d9f15c7aebf9ebfc9a1717508167209d'
PRODUCTION={'app/hybrid_water/macro_project08.f90','app/hybrid_water/macro_project08.py','app/hybrid_water/macro_project08_build.py'}
LAUNCH='tools/solute/run_water.py';FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py'
LAUNCH_HOOK="""if __name__ == '__main__' and '--macro-v5-project' in sys.argv:
    from macro_project08 import main as macro_project08_main
    raise SystemExit(macro_project08_main(sys.argv[1:]))
"""
FCI_OLD='          if [[ -f tests/nomacro_energy45/verify.py ]]; then'
FCI_HOOK='''          if [[ -f tests/macro_project08/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_project08/verify.py --output "$RUNNER_TEMP/modular-feedback/macro-project08.json"
          el'''
FCI_ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-project08.json\n'
PUB_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/macro_project08/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_project08/verify.py'
        spec=importlib.util.spec_from_file_location('macro_project08_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''


def git(*args):
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*args],cwd=ROOT,env=env)


def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return{n.decode():h.decode()for r in git('ls-tree','-r','-z',ref).split(b'\0')if r for h,n in[r.split(b'\t',1)]}


@functools.lru_cache(maxsize=1)
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
 for name,row in old.items():
  if name==LAUNCH:
   body=blob('HEAD',name);assert body.count(LAUNCH_HOOK.encode())==1 and body.replace(LAUNCH_HOOK.encode(),b'',1)==blob(BASE,name)
  elif name==FCI:
   body,prior=blob('HEAD',name),blob(BASE,name)
   if body==prior:continue
   new=FCI_HOOK.encode()+FCI_OLD.encode()[10:];assert body.count(new)==1 and body.count(FCI_ARTIFACT.encode())==1
   assert body.replace(new,FCI_OLD.encode(),1).replace(FCI_ARTIFACT.encode(),b'',1)==prior
  elif name==PUB:
   body,prior=blob('HEAD',name),blob(BASE,name)
   if body==prior:continue
   assert body.count(PUB_HOOK.encode())==1 and body.replace(PUB_HOOK.encode(),b'',1)==prior
  else:assert current.get(name)==row,('Changed actual admitted predecessor dependency',name)
 for name in set(current)-set(old):
  assert name in PRODUCTION or name in{'.github/workflows/macro-project08.yml','docs/science/MACRO_V5_SOURCE_PROJECT08.md'}or name.startswith(('tests/macro_project08/','integration/macro-project08/')),name
 for name in PRODUCTION:assert blob('HEAD',name)==blob(PRODUCTION_SEAL,name),('Changed sealed project implementation',name)
 return dict(scope='Actual optional normalized project successor. Every admitted physical/default/closed-owner dependency literal under exact reversible launcher and successor insertions; no old-owner replay.',actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),admission_parent=BASE,production_seal=PRODUCTION_SEAL,predecessor_paths_preserved=len(old),entire_src_tree_literal=True,all_closed_science_owners_literal=True,default_launcher_inverse_exact=True,native_calls=0,compiler_calls=0)
