"""Only new wet app/transaction; compiler-coherent original evidence reused."""
import argparse,hashlib,json,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy22 import source,native,rollback,coupled
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt):
 output.mkdir(exist_ok=False);start=time.monotonic();scope=source.check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
 app=native.run(output/'native',opt,fresh_provider=True)
 cb=coupled.run(output/'coupled',opt,compiled_components=output/'native/energy')
 rb=rollback.run(output/'rollback',output/'native/energy',output/'native/provider/build',opt)
 assert app['observations']['full']['actual_wet_frames']>0 and cb['positive_controls']==9 and cb['refusal_controls']==24 and rb['managed_refusals']==10 and rb['late_leaf_refusals']==2
 result=dict(status='ACTUAL_INSTANTANEOUS_WET_ORIGINAL_CROP_COMPLETE_ENERGY_AND_POST_B1_ROLLBACK_NATIVE_PASS',actual_source=scope['actual_head'],optimization=opt,compiler_sha256=pin,compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],source=scope,application=app,coupled=cb,rollback=rb,unchanged_E20_component_physics_recompiled=0,old_model_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('source','application','coupled','rollback')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
