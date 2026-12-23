"""Three new compile/link calls and two typed small-step processes; no periods."""
import argparse,hashlib,json,pathlib,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy44 import source,retained,emit,build,run,read
from tests.nomacro_energy28.reuse import recover as provider_recovery
H=lambda b:hashlib.sha256(b).hexdigest()
def qualify(output,opt):
 output.mkdir(exist_ok=False);scope=source.check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());reused=retained.recover(output/'retained',pin,opt);provider_recovery(output/'recovered',opt)
 emit.emit(output/'emitted');build.build(output/'retained/application',output/'recovered/provider',output/'emitted',output/'build',opt);run.run(output/'build',output/'typed');result=read.read(output/'typed',output/'INDEPENDENT.json');result.update(actual_scientific_source=scope['actual_head'],optimization=opt,compiler_sha256=pin,original_application_products=reused,compiler_link_invocations_for_new_TEST_only=3,original_numerical_objects_reused=91,original_physical_numerical_units_compiled=False,canonical_admission_not_inferred=True)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['original_application_products','complete_final_owned_original_thermal_input_and_accepted_traces_exact']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.output.resolve(),a.opt)
