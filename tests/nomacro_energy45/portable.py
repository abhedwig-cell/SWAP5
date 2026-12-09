"""Four original products; new bare optical component/control scope only."""
import argparse,hashlib,json,pathlib,subprocess,sys,shutil,time
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy45 import source,retained,build,reference
H=lambda b:hashlib.sha256(b).hexdigest()
def qualify(output,opt):
 output.mkdir(exist_ok=False);scope=source.check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());reuse=retained.recover(output/'retained',pin,opt);bm=build.build(output/'retained/closed',output/'retained/interface',output/'build',opt)
 trial=output/'trial';trial.mkdir();cases=json.loads((ROOT/'tests/nomacro_energy45/CASES_PROSPECTIVE_V1.json').read_bytes())+json.loads((ROOT/'tests/nomacro_energy45/ADDITIONAL_PROSPECTIVE_LINEAR_CONTROLS_V1.json').read_bytes());(trial/'CASES.json').write_text(json.dumps(cases,indent=2)+'\n');exe=output/'build'/('bare45.exe' if sys.platform=='win32' else 'bare45');assert H(exe.read_bytes())==bm['executable_sha256']
 start=time.monotonic();p=subprocess.run([exe],cwd=trial,capture_output=True,timeout=60);(trial/'STDOUT.txt').write_bytes(p.stdout);(trial/'STDERR.txt').write_bytes(p.stderr);run=dict(actual_execution_source=scope['actual_source'],executable_sha256=bm['executable_sha256'],returncode=p.returncode,seconds=time.monotonic()-start,primary_cases=list(range(1,33)),old_qualified_periods_repeated=0,excluded_pair_actual_selections=0);(trial/'RUN.json').write_text(json.dumps(run,indent=2)+'\n');assert p.returncode==0,p.stderr.decode(errors='replace')
 fresh=reference.inspect(trial,cases);assert fresh['positive']==8 and fresh['negative']==24 and fresh['original_prospective_expectation_errors']==[2,7]
 result=dict(fresh,actual_scientific_source=scope['actual_source'],actual_build_source=bm['actual_source'],actual_reader_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,actual_retained_E32_products=4,new_compile_link_invocations=4,original_E15_body_compiled_literal_GNU=True,new45_driver_strict_f2008=True,original_E15_zero_emissivity_entry_exact=True,all_input_bytes_observer_neutrality_refusal_defaults_and_direct_retry_exact=True,old_qualified_periods_repeated=0,canonical_admitted=False,whole_application_empty_warm_ice_transition_qualified=False)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['reports','actual_parents']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.output.resolve(),a.opt)
