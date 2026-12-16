"""Four selected current native contexts; reuse original products, never old periods."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy47 import source,fixtures,prepare,emit,build_owner,run_owner,read_owner,build_codec,emit_codec,read_codec,build,application,read_application,qualify,abi,policy
from tests.nomacro_energy44.retained import recover as application_recovery
from tests.nomacro_energy46.retained import recover as numeric_recovery
from tests.nomacro_energy28.reuse import recover as provider_recovery
H=lambda b:hashlib.sha256(b).hexdigest()

def codec_trial(build,fixture,output):
 output.mkdir(exist_ok=False)
 for f in fixture.iterdir():
  if f.is_file():shutil.copyfile(f,output/f.name)
 cases=json.loads((output/'CASES.json').read_bytes());bm=json.loads((build/'BUILD.json').read_bytes());exe=build/('codec_probe47.exe' if sys.platform=='win32' else 'codec_probe47');assert H(exe.read_bytes())==bm['executable_sha256'];p=subprocess.run([str(exe),cases['context_identity']],cwd=output,capture_output=True,timeout=60);(output/'STDOUT.txt').write_bytes(p.stdout);(output/'STDERR.txt').write_bytes(p.stderr);record=dict(actual_source=source.git('rev-parse','HEAD').decode().strip(),returncode=p.returncode,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr),executable_sha256=H(exe.read_bytes()),compiler_executions=0,numerical_model_executions=0);(output/'EXECUTION.json').write_text(json.dumps(record,indent=2)+'\n');assert p.returncode==0,p.stderr;return record

def run(output,opt):
 scope=source.check();output.mkdir(exist_ok=False);(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());assert (pin,opt) in fixtures.PINS
 application_recovery(output/'retained43',pin,opt);previous=output/'retained43/application';numeric_recovery(output/'retained45',pin,opt);fixtures.recover(output/'fixture46',pin,opt);provider_recovery(output/'recovered',opt)
 build_owner.build(output/'retained45',output/'owner',opt);policy_proof=policy.run(output/'owner',output/'policy',opt);run_owner.run(output/'owner',output/'fixture46',output/'owner-probe');preservation=read_owner.read(output/'owner-probe',output/'fixture46',output/'owner-probe/INDEPENDENT.json')
 build_codec.build(output/'owner',output/'codec',opt);emit_codec.emit(output/'owner-probe',output/'fixture46',output/'codec-inputs');codec_trial(output/'codec',output/'codec-inputs',output/'codec-trial');codec_proof=read_codec.read(output/'codec-trial',output/'owner-probe',output/'codec',output/'CODEC_INDEPENDENT.json')
 case,forcing=prepare.prepare(previous,output/'scenario');provider=output/'recovered/provider';emit.emit(provider,case,output/'emitted',opt);build.build(previous,output/'codec',output/'owner',provider,output/'emitted',case,output/'build',opt);imports=abi.check(output/'build',output/'E45_ABI_IMPORTS.json')
 application.run(output/'build',case,forcing,output/'full',2);energy=read_application.inspect(output/'full',output/'FULL_INDEPENDENT.json')
 application.run(output/'build',case,forcing,output/'cold',2,output/'full/accepted-column-1-day-1.zip',1)
 application.run(output/'build',case,forcing,output/'probe',1,probe_step=2)
 result=qualify.qualify(output/'build',case,forcing,output/'full',output/'FULL_INDEPENDENT.json',output/'cold',output/'probe',output/'suite');result.update(actual_scientific_source=scope['actual_source'],optimization=opt,compiler_sha256=pin,actual_owner_default_preservation=preservation,actual_codec_proof=codec_proof,actual_optical_policy_negatives=policy_proof,actual_optional_ABI_imports=imports,actual_full_energy_proof=energy,unchanged_first5_numeric_optimization=opt,old_original_periods_executed=0,original_B1_and_water_numerical_bodies_recompiled=False,default_mode_preserved=True);(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
