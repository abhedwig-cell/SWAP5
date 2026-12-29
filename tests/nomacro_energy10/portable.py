"""Bounded changed boundary; reuse a matching original provider when supplied."""
from pathlib import Path
import argparse,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from app.soil_energy08 import original_project as model
from fixture import create
from application import run as application
from identity import check as identity_check


def run(output,opt,provider=None):
    output.mkdir(exist_ok=False);start=time.monotonic();commands=[]
    def call(script,*args):
        command=[sys.executable,'-B',str(ROOT/script),*map(str,args)];commands.append(command)
        subprocess.run(command,cwd=ROOT,check=True,timeout=900)
    reused=provider is not None
    if provider is None:
        provider=output/'provider';call('tools/solute/run_water.py','--no-macro-release','--prepare-sources','--reference-work',provider)
    else:provider=provider.resolve()
    case,forcing=create(output/'control')
    call('tools/solute/run_original_project.py','--project',case,'--reference-work',provider,'--build-only','--kernel-opt',opt,'--donor-opt',opt,'--output',output/'parent')
    model.preflight(case,forcing);model.build(output/'parent',provider/'build',output/'energy',opt,case)
    result=application(output/'energy',case,forcing,output/'application')
    identity=identity_check(output/'energy',case,forcing,output/'application/transaction/accepted-column-1-day-2.zip',output/'changed-TGS-input')
    report=dict(status='TOP_FLUX_PORTABLE_APPLICATION_AND_FORCING_IDENTITY_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,original_provider_reused=reused,provider=str(provider),original_provider_optimization='O2',generated_parent_kernel_and_new_energy_wrapper_optimization=opt,commands=commands,application=result,active_forcing_identity=identity,wall_seconds=time.monotonic()-start,whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
    (output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider',type=Path);a=p.parse_args();run(a.output.resolve(),a.opt,a.provider)
