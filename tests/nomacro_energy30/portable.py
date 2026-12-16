"""Only new affected native phase/contact application; no old period replay."""
import argparse,contextlib,hashlib,io,json,pathlib,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy30 import source,retained,prepare,emit,build,application,control,qualify
from tests.nomacro_energy30.read_application import read
from tests.nomacro_energy28.reuse import recover as provider_recovery
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt):
 output.mkdir(exist_ok=False);scope=source.check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes())
 previous=retained.recover(output/'retained',pin,opt);provider_recovery(output/'recovered',opt)
 prepare.prepare(output/'retained/previous',output/'pilot-scenario');case=output/'pilot-scenario/case';forcing=output/'pilot-scenario/energy30.dat'
 emit.emit(output/'recovered/provider',case,output/'emitted',opt)
 build.build(output/'retained/previous/build',output/'retained/ancestor/build',output/'recovered/provider',output/'emitted',case,output/'build')
 application.run(output/'build',case,forcing,output/'pilot',4)
 with contextlib.redirect_stdout(io.StringIO()):read(output/'pilot',forcing,output/'PILOT_INDEPENDENT.json')
 control.prepare(output/'pilot',case,forcing,output/'PILOT_INDEPENDENT.json',output/'joint-scenario')
 case=output/'joint-scenario/case';forcing=output/'joint-scenario/energy30.dat'
 application.run(output/'build',case,forcing,output/'full',4)
 result=qualify.qualify(output/'build',case,forcing,output/'pilot',output/'full',output/'suite')
 pilot_result=json.loads((output/'PILOT_INDEPENDENT.json').read_bytes())
 result.update(maximum_pilot_cell_J_cm2=pilot_result['maximum_cell_J_cm2'],maximum_pilot_full_period_J_cm2=pilot_result['maximum_full_period_J_cm2'],maximum_full_period_over_pilot_and_joint_J_cm2=max(float(pilot_result['maximum_full_period_J_cm2']),float(result['maximum_full_period_J_cm2'])))
 result.update(actual_scientific_source=scope['actual_head'],optimization=opt,compiler_sha256=pin,original_E29=previous['original_E29'],original_E28=previous['original_E28'],source_preservation=scope['status'],old_provider_or_kernel_compiled=False)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
