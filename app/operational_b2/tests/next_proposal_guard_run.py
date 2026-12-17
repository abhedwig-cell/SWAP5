"""Compile native app seams and prove NEXT cannot pass either commit boundary."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for n in ('donor','allocated_O0','allocated_O2','proof'):p.add_argument(n,type=Path)
 a=p.parse_args();a.proof.mkdir(exist_ok=False)
 names=['mod_operational_b2_ground_callback.f90','mod_operational_b2_boundary.f90','native_daily_dispatch.f90','native_dispatch.f90']
 originals={n:(a.donor/'gnu/source'/n).read_bytes() for n in names}
 candidate={n:(ROOT/'app/operational_b2'/n).read_bytes() for n in names[1:]}
 s=originals[names[0]].decode();old='real(total,real128)+gf%exfiltration,gf%infiltration)';assert s.count(old)==1
 candidate[names[0]]=s.replace(old,'real(total,real128)+gf%exfiltration+real(max(0d0,-potential_vapor_mm),real128),gf%infiltration)').encode()
 driver=(ROOT/'app/operational_b2/tests/next_proposal_guard_driver.f90').read_bytes()
 objects=[f for f in (a.donor/'gnu').glob('*.o') if f.name not in {Path(n).stem+'.o' for n in names}|{'swap_main.o'}]
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SWAP_OPERATIONAL_B2='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'ACTUAL_APP_ACCEPTANCE_GUARD_ONLY_NOT_FIELD_GO','donor_build_sha256':sha(a.donor/'BUILD_OPERATIONAL.json'),
  'sources':{n:hashlib.sha256(raw).hexdigest() for n,raw in candidate.items()},'runs':{}}
 for opt,allocated in [('O0',a.allocated_O0),('O2',a.allocated_O2)]:
  build=allocated/a.proof.name;build.mkdir()
  for n,raw in candidate.items():(build/n).write_bytes(raw)
  (build/'driver.f90').write_bytes(driver)
  base=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-ffree-line-length-none','-ffp-contract=off',
   '-J',str(build),'-I',str(build),'-I',str(a.donor/'gnu')]
  local=[]
  for n in [*names,'driver.f90']:
   obj=build/(Path(n).stem+'.o');cmd=base+['-c',str(build/n),'-o',str(obj)]
   cp=subprocess.run(cmd,cwd=build,env=env,capture_output=True,timeout=60)
   with (build/'compiler.txt').open('ab') as log:log.write(cp.stdout+cp.stderr)
   if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
   local.append(obj)
  response=build/'objects.rsp';response.write_text('\n'.join('"'+f.as_posix()+'"' for f in [*objects,*local])+'\n')
  exe=build/'guards.exe';cp=subprocess.run([base[0],'@'+str(response),'-o',str(exe)],cwd=build,env=env,capture_output=True,timeout=60)
  if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
  for mode,expected in [('water','unadmitted NEXT proposal cannot accept water'),('material','unadmitted NEXT proposal cannot commit material')]:
   out=a.proof/(opt+'-'+mode);out.mkdir();cp=subprocess.run([str(exe),mode],cwd=out,env=env,capture_output=True,timeout=10)
   (out/'stdout.txt').write_bytes(cp.stdout);(out/'stderr.txt').write_bytes(cp.stderr)
   assert cp.returncode!=0 and expected in cp.stderr.decode(errors='replace')
   report['runs'][opt+'-'+mode]={'returncode':cp.returncode,'exe_sha256':sha(exe),'expected_native_guard':expected,'no_native_state_or_output_created':not list(out.glob('*.csv'))}
 report['status']='PASS';(a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print('NATIVE_NEXT_PROPOSAL_GUARDS_PASS')
if __name__=='__main__':main()
