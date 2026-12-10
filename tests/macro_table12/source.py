"""Literal production/input/closed-owner guard for a tests-only qualification."""
import json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='273d74f02bff166ecf7b950fb9720aa97b6554e8'
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py';JOINT='.github/workflows/joint-rc1-admission.yml'
FCI_OLD='          if [[ -f tests/nomacro_science57/verify.py ]]; then'
FCI_HOOK='''          if [[ -f tests/macro_table12/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_table12/verify.py --output "$RUNNER_TEMP/modular-feedback/macro-table12.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-table12.json\n'
PRE_OLD='              python3 -B tests/macro_phase11/selection_gate.py "$SWAP5_TEST_SELECTION_RECORD"'
PRE_NEW='              python3 -B tests/macro_table12/selection_gate.py "$SWAP5_TEST_SELECTION_RECORD"'
PUB_HOOK='''    if (Path(__file__).resolve().parents[2]/'tests/macro_table12/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/macro_table12/verify.py'
        spec=importlib.util.spec_from_file_location('macro_table12_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
JOINT_OLD="          if Path('tests/nomacro_science57/verify.py').is_file():"
JOINT_HOOK='''          if Path('tests/macro_table12/verify.py').is_file():
              commands=[['tools/solute/test_release_source_identity.py'],['tests/macro_table12/source.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/macro_table12/verify.py','--output',str(out/'RESULT.json')]]
          el'''
def git(*args):
 env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 return subprocess.check_output(['git',*args],cwd=ROOT,env=env)
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')
 assert not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD')
 names=git('diff','--name-only',BASE,'HEAD').decode().splitlines()
 for name in names:assert name.startswith(('tests/macro_table12/','integration/macro-table12/','docs/'))or name in(FCI,PUB,JOINT,'.github/workflows/macro-table12.yml'),name
 for name in (FCI,PUB,JOINT):
  body=git('cat-file','blob','HEAD:'+name).decode();old=git('cat-file','blob',BASE+':'+name)
  if body.encode()==old:continue
  if name==FCI:
   hook=FCI_HOOK+FCI_OLD[10:];assert body.count(hook)==1 and body.count(ARTIFACT)==1 and body.count(PRE_NEW)==1;body=body.replace(hook,FCI_OLD,1).replace(ARTIFACT,'',1).replace(PRE_NEW,PRE_OLD,1)
  elif name==PUB:assert body.count(PUB_HOOK)==1;body=body.replace(PUB_HOOK,'',1)
  else:
   hook=JOINT_HOOK+JOINT_OLD[10:];assert body.count(hook)==1;body=body.replace(hook,JOINT_OLD,1)
  assert body.encode()==old,('Changed existing closed owner',name)
 assert not git('diff',BASE,'HEAD','--','src','app','tools','reference')
 return dict(actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,all_production_inputs_and_existing_owners_literal=True,native_calls=0,compiler_calls=0)
if __name__=='__main__':print(json.dumps(check()))
