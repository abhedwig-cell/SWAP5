"""Only new actual open-phase application; retained old periods never replayed."""
import argparse,contextlib,hashlib,io,json,pathlib,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy43 import source,retained,prepare,emit,build,application,qualify
from tests.nomacro_energy28.reuse import recover as provider_recovery
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt):
 output.mkdir(exist_ok=False);scope=source.check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes())
 reused=retained.recover(output/'retained',pin,opt);provider_recovery(output/'recovered',opt)
 prepare.prepare(output/'retained/previous',output/'scenario');case=output/'scenario/case';forcing=output/'scenario/energy43.dat'
 emit.emit(output/'recovered/provider',case,output/'emitted',opt)
 build.build(output/'retained/previous',output/'retained/contact',output/'recovered/provider',output/'emitted',case,output/'build',opt)
 application.run(output/'build',case,forcing,output/'full',3)
 result=qualify.qualify(output/'build',case,forcing,output/'full',output/'suite')
 result.update(actual_scientific_source=scope['actual_head'],optimization=opt,compiler_sha256=pin,original_E40_and_E42=reused,source_preservation=scope['status'],old_physical_numerical_units_compiled=False,original_day_kernel_compiled=False,generated_calendar_and_dependent_integral_compiled=False,old_phase_numeric_units_compiled=False)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
