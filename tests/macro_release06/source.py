"""Actual predecessor preservation for the optional public macro successor."""
import functools,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='ea434fb4c107e5c4c4556e8847ca5a7feaa212d2'
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/macro_release06/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_release06/verify.py --output "$RUNNER_TEMP/modular-feedback/macro-release06.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-release06.json\n'
PUBHOOK='''    if (Path(__file__).resolve().parents[2]/'tests/macro_release06/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_release06/verify.py'
        spec=importlib.util.spec_from_file_location('macro_release06_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
STATUS={'docs/status-a/'+n for n in('CURRENT_STATUS.md','CURRENT_ARCHITECTURE.md','TRACEABILITY.md')}
PRODUCTION={'app/hybrid_water/fortran_build.py','app/hybrid_water/macro_project.py','app/hybrid_water/native_inventory.py','app/hybrid_water/project_window.f90','src/adapter/mod_fmr_project_sources.f90'}
def git(*args):
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*args],cwd=ROOT,env=env)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name.decode():header.decode()for row in git('ls-tree','-r','-z',ref).split(b'\0')if row for header,name in[row.split(b'\t',1)]}
@functools.lru_cache(maxsize=1)
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD');head=git('rev-parse','HEAD').decode().strip()
 inverse=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'tests/macro_release06/preservation_inverse.py')],cwd=ROOT))
 assert inverse['actual_head']==head and inverse['runtime_exact_three_chunk_inverse']and inverse['normal_launcher_exact_three_line_inverse']
 for name,row in old.items():
  if name in{'src/runtime/mod_fmr_serialized_multiswap_runtime.f90','tools/solute/run_water.py'}:continue
  if name in{FCI,PUB}:
   body=blob(head,name);prior=blob(BASE,name)
   if body==prior:continue
   if name==FCI:
    hook=HOOK.encode();artifact=ARTIFACT.encode();assert body.count(hook)==body.count(artifact)==1 and body.replace(hook,b'',1).replace(artifact,b'',1)==prior
   else:
    hook=PUBHOOK.encode();assert body.count(hook)==1 and body.replace(hook,b'',1)==prior
  elif name in STATUS:
   body=blob(head,name);prior=blob(BASE,name)
   if body==prior:continue
   begin=b'<!-- MACRO-RELEASE06-STATUS-BEGIN -->\n';end=b'<!-- MACRO-RELEASE06-STATUS-END -->\n'
   assert body.count(begin)==body.count(end)==1
   left=body.index(begin);right=body.index(end)+len(end);assert body[:left]+body[right:]==prior
  else:assert current.get(name)==row,('Changed admitted predecessor dependency',name)
 for name in set(current)-set(old):
  assert name in PRODUCTION or name in{'.github/workflows/macro-release06.yml','docs/science/MACRO_V5_PUBLIC_PROJECT06.md'}or name.startswith(('tests/macro_release06/','integration/macro-release06/')),name
 assert all(current.get(p)==old[p]for p in old if p.startswith('tests/nomacro_energy25/'))
 return dict(scope='Whole actual admitted Energy25predecessor preserved except exact new dispatch, read-only accepted-output/launcher inverse and owned status prefixes; old owners never replayed/projected.',admission_parent=BASE,actual_head=head,existing_predecessor_paths=len(old),all_old_physical_numerical_expressions_literal=True,normal_nonmacro_entry_literal=True,all_closed_science_owner_bodies_literal=True,inverse=inverse,compiler_compilations=0,model_calls=0)
if __name__=='__main__':print(json.dumps(check()))
