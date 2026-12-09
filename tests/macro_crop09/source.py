"""Current-source successor guard; literal predecessor owners, no projections."""
import functools,importlib.util,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='458cfb47f9f6216e896d106b9de1db6ba011d61e';PRODUCTION_SEAL='18d65fa6a028dd2b676561f5f4fa8dafbced4231'
PRODUCTION={'app/hybrid_water/macro_crop09.f90','app/hybrid_water/macro_crop09.py','app/hybrid_water/macro_crop09_run.py','app/hybrid_water/macro_crop09_build.py','src/adapter/mod_fmr_macropore_public_input08.f90'}
LAUNCH='tools/solute/run_water.py';FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py'
LAUNCH_HOOK="""if __name__ == '__main__' and '--macro-v5-crop-project' in sys.argv:
    from macro_crop09 import main as macro_crop09_main
    raise SystemExit(macro_crop09_main(sys.argv[1:]))
"""
FCI_OLD='          if [[ -f tests/release_consolidation01/verify.py ]]; then'
FCI_HOOK='''          if [[ -f tests/macro_crop09/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_crop09/verify.py --output "$RUNNER_TEMP/modular-feedback/macro-crop09.json"
          el'''
FCI_ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-crop09.json\n'
PUB_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/macro_crop09/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_crop09/verify.py'
        spec=importlib.util.spec_from_file_location('macro_crop09_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''

FCI_INPUT='''      bounded_macro_crop_input:
        description: Only the selected active macro input source/raw custody gate; no model campaign
        default: false
        type: boolean
'''
FCI_ENV='          MACRO_CROP_INPUT: ${{ inputs.bounded_macro_crop_input }}\n'
FCI_PREFLIGHT_OLD='            if [[ "$THERMAL_POLICY" == true ]]; then'
FCI_PREFLIGHT_NEW='''            if [[ "$MACRO_CROP_INPUT" == true ]]; then
              python3 -B tests/macro_crop09/selection_gate.py "$SWAP5_TEST_SELECTION_RECORD"
            elif [[ "$THERMAL_POLICY" == true ]]; then'''

def unhook_fci(body):
 assert body.count(FCI_INPUT)==1 and body.count(FCI_ENV)==1 and body.count(FCI_PREFLIGHT_NEW)==1
 body=body.replace(FCI_INPUT,'',1).replace(FCI_ENV,'',1).replace(FCI_PREFLIGHT_NEW,FCI_PREFLIGHT_OLD,1)
 assert body.count('!inputs.bounded_thermal_policy && !inputs.bounded_macro_crop_input')>0
 body=body.replace('!inputs.bounded_thermal_policy && !inputs.bounded_macro_crop_input','!inputs.bounded_thermal_policy')
 assert body.count('|| inputs.bounded_thermal_policy || inputs.bounded_macro_crop_input')==1
 return body.replace('|| inputs.bounded_thermal_policy || inputs.bounded_macro_crop_input','|| inputs.bounded_thermal_policy',1)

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
 spec=importlib.util.spec_from_file_location('crop09_literal_composition',ROOT/'tests/macro_crop09/source_guard.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);literal=module.guard()
 for name,row in old.items():
  if name.startswith('docs/')or name=='mkdocs.yml':continue # Documentation reconciliation has no physical-source authority.
  if name=='src/adapter/mod_fmr_macropore_public_input08.f90':continue # Exact literal extraction independently checked above.
  if name==LAUNCH:
   body=blob('HEAD',name);assert body.count(LAUNCH_HOOK.encode())==1 and body.replace(LAUNCH_HOOK.encode(),b'',1)==blob(BASE,name)
  elif name==FCI:
   body,prior=unhook_fci(blob('HEAD',name).decode()).encode(),blob(BASE,name);new=FCI_HOOK.encode()+FCI_OLD.encode()[10:]
   assert body.count(new)==1 and body.count(FCI_ARTIFACT.encode())==1
   assert body.replace(new,FCI_OLD.encode(),1).replace(FCI_ARTIFACT.encode(),b'',1)==prior
  elif name==PUB:
   body=blob('HEAD',name);assert body.count(PUB_HOOK.encode())==1 and body.replace(PUB_HOOK.encode(),b'',1)==blob(BASE,name)
  else:assert current.get(name)==row,('Changed admitted predecessor dependency',name)
 for name in set(current)-set(old):
  assert name in PRODUCTION or name=='.github/workflows/macro-crop09.yml'or name.startswith(('tests/macro_crop09/','integration/macro-crop09/','docs/')),name
 for name in PRODUCTION:assert blob('HEAD',name)==blob(PRODUCTION_SEAL,name),('Changed sealed active crop implementation',name)
 return dict(actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,production_seal=PRODUCTION_SEAL,literal_composition=literal,all_other_physical_sources_and_closed_owners_literal=True,default_dispatch_inverse_exact=True,successor_hooks_exact=True,native_calls=0,compiler_calls=0)
