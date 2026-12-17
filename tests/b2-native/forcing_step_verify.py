"""Focused numerical-controller proof; callers supply registered build dirs."""
import argparse,hashlib,importlib.util,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(out,opt):
 out=out.resolve();assert ROOT not in out.parents and out.is_dir()
 exe=out/'controller.exe';assert not exe.exists(),'Preserve prior controller image; use new registered directory'
 paths=[ROOT/'src/runtime/mod_b2_forcing_step_controller.f90',ROOT/'tests/b2-native/forcing_step_driver.f90']
 compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe')
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-I'+str(out),'-J'+str(out)]
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PATH=str(compiler.parent)+os.pathsep+os.environ.get('PATH',''))
 args=[str(compiler),*flags,*map(str,paths),'-o',str(exe)]
 c=subprocess.run(args,cwd=out,env=env,capture_output=True,text=True)
 (out/'compile.stdout.txt').write_text(c.stdout);(out/'compile.stderr.txt').write_text(c.stderr)
 assert c.returncode==0,c.stderr
 r=subprocess.run([str(exe)],cwd=out,env=env,capture_output=True,text=True)
 (out/'stdout.txt').write_text(r.stdout);(out/'stderr.txt').write_text(r.stderr)
 assert r.returncode==0 and 'FORCING_STEP_CONTROLLER_BOUNDS_AND_NO_HIDDEN_STATE_PASS' in r.stdout
 old=subprocess.check_output(['git','show','0530d4425c78709c758326acaec7410d64cd582c:app/b2_native/vegetation_column.f90'],cwd=ROOT).decode().replace('\r\n','\n')
 new=(ROOT/'app/b2_native/vegetation_column.f90').read_text()
 # Retry/halving/minimum/conservation mutation guards are literal baseline.
 start='   retries=0\n';end='   call stage_b2_interval_candidate'
 a=old[old.index(start):old.index(end)];b=new[new.index(start):new.index(end)]
 # Only the opt-in omission of the optional trace unit is new in this block.
 for line in ['if(result%produced)exit','if(seconds/2<5)then','seconds=seconds/2',"error stop 'trial mutated accepted state'"]:
  assert line in a and line in b
 # The complete accepted-state transaction prefix remains byte-for-byte source.
 start='   call stage_b2_interval_candidate';end='   canopy0=canopy_checkpoint%surface'
 a=old[old.index(start):old.index(end)+len(end)];b=new[new.index(start):new.index(end)+len(end)];assert a==b
 assert "if(len_trim(timestep_mode)==0)timestep_mode='source-step'" in new
 assert 'seconds=min(maxstep,end_s-state%time_seconds)' in new
 assert "if(len_trim(diagnostics_mode)==0)diagnostics_mode='full-trace'" in new
 for line in new.splitlines():
  if 'configuration_fingerprint' in line:assert 'timestep_mode' not in line and 'diagnostics_mode' not in line
 spec=importlib.util.spec_from_file_location('b2_build',ROOT/'app/b2_native/build.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 closure,_=module.sources('app/b2_native/vegetation_column.f90')
 assert ROOT/'src/runtime/mod_b2_forcing_step_controller.f90' in closure
 result=dict(status='FOCUSED_NATIVE_CONTROLLER_BOUNDS_AND_SOURCE_DEFAULT_GUARDS_PASS',optimization=opt,argv=args,compiler_sha256=sha(compiler),executable_sha256=sha(exe),source_sha256={str(p.relative_to(ROOT)):sha(p) for p in paths},app_sha256=sha(ROOT/'app/b2_native/vegetation_column.f90'),unchanged_accepted_transaction_source_sha256=hashlib.sha256(a.encode()).hexdigest(),native_full_compile_closure_files=len(closure),scope='Controller unit only; no full native application or physical/performance qualification')
 (out/'BUILD_CONTROLLER.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();verify(a.output,a.opt)
