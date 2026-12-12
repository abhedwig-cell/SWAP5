"""Success, real post-solve domain refusal, direct retry within one Fortran process."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent))
import run

def qualify(out,opt):
 out.mkdir(exist_ok=False)
 body=(ROOT/'tests/nomacro_energy08/driver.f90').read_text();needle=' call trial_soil_energy08(r,answer)'
 assert body.count(needle)==1
 body=body.replace('type(soil_energy08_result_t)::answer','type(soil_energy08_result_t)::answer,control\n type(soil_energy08_request_t)::saved')
 body=body.replace(needle,''' saved=r
 call trial_soil_energy08(r,control)
 if(.not.control%produced)error stop 'Expected control candidate'
 ! Force a cold candidate only after matrix construction/solution. This is a
 ! deliberately invalid thermal scenario, never an original measured forcing.
 r%contact=1d6;r%contact_t=-1000d0
 call trial_soil_energy08(r,answer)
 if(answer%status/=E08_DOMAIN.or.answer%produced.or.allocated(answer%temperature)) &
  error stop 'Refused thermal solve leaked a candidate'
 r=saved
 call trial_soil_energy08(r,answer)
 if(.not.answer%produced)error stop 'Direct retry refused'
 if(any(answer%temperature/=control%temperature).or. &
    any(answer%cell_residual/=control%cell_residual).or. &
    answer%storage_change/=control%storage_change.or.answer%external_energy/=control%external_energy) &
  error stop 'Refused internal thermal solve changed direct retry'
''')
 source=out/'driver.f90';source.write_text(body,encoding='utf8');compiler=shutil.which('gfortran');exe=out/('internal.exe' if sys.platform=='win32' else 'internal')
 cmd=[compiler,'-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all',*[str(ROOT/p) for p in run.SOURCES[:-1]],str(source),'-o',str(exe)]
 result=subprocess.run(cmd,cwd=out,capture_output=True,timeout=60);(out/'compile.stderr').write_bytes(result.stderr);assert result.returncode==0,result.stderr
 case=run.scenarios()['thermal_contacts'];actual=run.execute(exe,case,out/'trial');reference=run.oracle.solve(case)
 assert actual['status']==0 and max(abs(float(t)-v) for t,v in zip(reference['temperature'],actual['temperature']))<=1e-10
 result=dict(status='PASS',optimization=opt,actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),command=cmd,sources={p:run.H((ROOT/p).read_bytes()) for p in run.SOURCES},generated_source_sha256=run.H(source.read_bytes()),compiler_sha256=run.H(Path(compiler).read_bytes()),executable_sha256=run.H(exe.read_bytes()),real_post_solve_refusal='E08_DOMAIN; cold candidate',same_process_direct_retry_exact=True,whole_SWAP_inner_rollback_qualified=False)
 (out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();print(json.dumps(qualify(a.output.resolve(),a.opt)))
