"""Preserve ten existing data controls and replace only stale workflow-body scope.

The legacy source owner remains literal. Its old workflow expectation is
superseded by the new exact-current workflow inverse and mutation controls.
No scientific criterion, native refusal or numerical test is removed.
"""
import argparse,hashlib,importlib.util,io,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 legacy=load('release06_original_hupsel_controls','tests/hupsel51/test_successor.py');current=load('release06_current_mc_source_owner','tests/nomacro_release06/verify.py')
 names=unittest.defaultTestLoader.getTestCaseNames(legacy.Boundaries);replaced='test_original_workflow_body_cannot_be_rewritten';assert len(names)==11 and names.count(replaced)==1
 selected=[name for name in names if name!=replaced];assert len(selected)==10
 output=io.StringIO();result=unittest.TextTestRunner(stream=output,verbosity=2).run(unittest.TestSuite(legacy.Boundaries(name) for name in selected))
 assert result.wasSuccessful(),output.getvalue()
 checks=[]
 for path in current.MC_HOOKS:
  actual=(ROOT/path).read_text(encoding='utf8');prior=current.blob(current.PARENT,path).decode();current.validate_mc_workflow(path,actual,prior)
  for name,changed in [('rewritten-command',actual.replace('python','echo',1)),('changed-optimization',actual.replace('--optimization O0','--optimization O2',1)),('omitted-current-control',actual.replace('            python -B tests/nomacro_release06/mc_controls.py','            echo',1))]:
   assert changed!=actual
   try:current.validate_mc_workflow(path,changed,prior)
   except AssertionError:checks.append(dict(workflow=path,attack=name,refused=True))
   else:raise AssertionError('Changed current MC workflow accepted: '+path+' '+name)
 q=dict(status='TEN_UNCHANGED_LEGACY_DATA_CONTROLS_AND_SIX_CURRENT_EXACT_WORKFLOW_MUTATION_REFUSALS_PASS',original_control_module='tests/hupsel51/test_successor.py',original_control_module_sha256=hashlib.sha256((ROOT/'tests/hupsel51/test_successor.py').read_bytes()).hexdigest(),unchanged_legacy_methods=selected,legacy_output=output.getvalue(),superseded_legacy_method=replaced,replacement='Current exact workflow inverse preserves every original model/test/negative command and rejects rewrites; nine current source-tree controls run in the current owner',current_workflow_controls=checks,compiler_executions=0,model_executions=0,original_legacy_owner_or_control_body_changed=False)
 a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])
if __name__=='__main__':main()
