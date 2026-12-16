"""Run actual daily source emitters only, with the exact recovered provider."""
import argparse,hashlib,json,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host,experimental_project
H=lambda b:hashlib.sha256(b).hexdigest()
def emit(provider,case,output):
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    assert not output.exists()
    project=experimental_project.load(case,original_output=True)
    output.mkdir()
    result=daily_host.build(provider,output,budget_retry=True,runtime_checkpoint=True,
        kernel_opt='O0',donor_opt='O0',project=project,source_only=True)
    assert result['compiler_executions']==result['model_executions']==0
    result['input_inventory']=dict(experimental_project.inventory(case))
    result['generated_closure']={p.name:H(p.read_bytes()) for p in output.glob('*.f90')}
    result['excluded_pair_actual_selections']=0
    (output/'EMITTED.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('donor_modules','ttutil_modules','unchanged_donor_objects','input_inventory')}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--provider',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    a=p.parse_args();emit(a.provider.resolve(),a.case.resolve(),a.output.resolve())
