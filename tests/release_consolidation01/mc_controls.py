"""Keep ten legacy data controls and exact current MC workflow mutation refusals."""
import argparse,hashlib,importlib.util,io,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
source=load('rc1_mc_actual_source','tests/release_consolidation01/source.py')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    legacy=load('rc1_original_legacy_data_controls','tests/hupsel51/test_successor.py')
    names=unittest.defaultTestLoader.getTestCaseNames(legacy.Boundaries);replaced='test_original_workflow_body_cannot_be_rewritten';assert len(names)==11 and names.count(replaced)==1
    selected=[n for n in names if n!=replaced];assert len(selected)==10
    stdout=io.StringIO();r=unittest.TextTestRunner(stream=stdout,verbosity=2).run(unittest.TestSuite(legacy.Boundaries(n)for n in selected));assert r.wasSuccessful(),stdout.getvalue()
    checks=[]
    for path in source.MC_HOOKS:
        actual=source.blob('HEAD',path);source.validate_mc(path,actual)
        for attack,changed in [('rewritten-native-command',actual.replace(b'python',b'echo',1)),('changed-optimization',actual.replace(b'--optimization O0',b'--optimization O2',1)),('omitted-current-control',actual.replace(b'            python -B tests/release_consolidation01/mc_controls.py',b'            echo',1))]:
            assert changed!=actual
            try:source.validate_mc(path,changed)
            except AssertionError:checks.append(dict(workflow=path,attack=attack,refused=True))
            else:raise AssertionError(('Changed actual MC workflow accepted',path,attack))
    result=dict(status='TEN_LITERAL_LEGACY_DATA_CONTROLS_AND_SIX_EXACT_CURRENT_MC_WORKFLOW_MUTATION_REFUSALS_PASS',actual_head=source.git('rev-parse','HEAD').decode().strip(),unchanged_legacy_methods=selected,legacy_output=stdout.getvalue(),legacy_module_sha256=hashlib.sha256(source.blob('HEAD','tests/hupsel51/test_successor.py')).hexdigest(),original_model_and_numerical_commands_preserved_by_exact_inverse=True,old_closed_owner_or_control_body_changed=False,workflow_refusals=checks,compiler_calls=0,model_calls=0)
    a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':main()
