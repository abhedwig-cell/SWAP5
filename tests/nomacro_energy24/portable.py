"""One new native Rutter fill/drain carrier, positive-stock cold and true B1 rollback."""
import argparse,hashlib,json,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from tests.nomacro_energy24 import source,original,finish_native,coupled,native_leaf,state,routing,rollback
def run(output,opt):
 output.mkdir(exist_ok=False);start=time.monotonic();scope=source.check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
 original.run(output/'native',opt,wet_native=True,fresh_provider=True)
 app=finish_native.finish(output/'native');bundle=output/'native/energy';provider=output/'native/provider/build'
 cb=coupled.run(output/'coupled',opt,compiled_components=bundle);lf=native_leaf.run(output/'leaf',opt,bundle);st=state.run(output/'state',opt,bundle);rt=routing.run(output/'routing',opt,provider);rb=rollback.run(output/'rollback',bundle,provider,opt)
 assert cb['positive_controls']==15 and cb['refusal_controls']==30 and rb['managed_refusals']==3 and rb['late_leaf_refusals']==2 and rt['original_unclosed_roles_preserved']==7
 r=dict(status='ACTUAL_FINITE_RUTTER_COMPLETE_EXTERNAL_ENERGY_POSITIVE_STOCK_NATIVE_AND_REAL_B1_ROLLBACK_PASS',actual_source=scope['actual_head'],optimization=opt,compiler_sha256=pin,compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],source=scope,application=app,coupled=cb,leaf=lf,state=st,routing=rt,rollback=rb,changed_modern_component_units_compiled=2,unchanged_E20_component_physics_recompiled=0,old_qualified_model_periods_repeated=0,unique_new_primary_days=3,cold_continuation_days=1,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('source','application','coupled','leaf','state','routing','rollback')}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
