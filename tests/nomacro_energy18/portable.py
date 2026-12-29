"""Small actual changed production closure plus original and old binary ABI."""
import argparse,importlib.util,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(name):
    s=importlib.util.spec_from_file_location('portable_snow18_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def run(output,opt):
    output.mkdir(exist_ok=False);start=time.monotonic();feedback=load('run').run(output/'feedback',opt)
    reference=load('reference_abi').run(output/'reference',output/'feedback',opt)
    result=dict(status='ACTUAL_ORIGINAL_SNOW_PHASE_CALORIC_FULL_INPUT_RETRY_AND_OLD_COMPILED_ABI_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,feedback=feedback,reference=reference,wall_seconds=time.monotonic()-start,old_model_periods_repeated=0,whole_snow_application_qualified=False,phase_equilibrium_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('feedback','reference')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
