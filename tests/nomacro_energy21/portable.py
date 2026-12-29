"""Only new original E21 application/transaction; admitted E20 bytes reused."""
import argparse,hashlib,importlib.util,json,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy21 import original_project as model
from app.soil_energy21.components import recover
H=lambda b:hashlib.sha256(b).hexdigest()

def load(name):
    spec=importlib.util.spec_from_file_location('energy21_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def run(output,opt):
    output.mkdir(exist_ok=False);start=time.monotonic();source=load('source').check();(output/'SOURCE.json').write_text(json.dumps(source,indent=2)+'\n',encoding='utf8')
    compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
    original_components=recover(output/'reused-components',opt,pin,model.COMPONENT_PATHS)
    application=load('native').run(output/'native',opt,components=output/'reused-components',fresh_provider=True)
    rollback=load('rollback').run(output/'rollback',output/'native/energy',output/'native/provider/build',opt)
    assert application['observations']['full']['actual_positive_root_frames']>0 and rollback['managed_refusals']==10 and rollback['late_leaf_refusals']==2
    result=dict(status='ACTUAL_ORIGINAL_DRY_SIMPLE_CROP_COMPLETE_ENERGY_AND_POST_B1_THERMAL_ROLLBACK_NATIVE_PASS',actual_source=source['actual_head'],optimization=opt,compiler_sha256=pin,compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],source=source,original_E20_components=original_components,application=application,rollback=rollback,unchanged_E20_component_physics_recompiled=0,old_model_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();r=run(a.output.resolve(),a.opt);print(json.dumps({k:v for k,v in r.items() if k not in ('source','application','rollback')}))
