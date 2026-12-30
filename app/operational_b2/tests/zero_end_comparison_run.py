"""Frozen native FULL observer+PW31 actual Cat packet/negative controls."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--donor',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False)
 b=json.loads((a.donor/'BUILD_OPERATIONAL.json').read_text());native=['mod_phase_energy13.f90','mod_pure_water_phase31.f90','mod_b2_surface_phase_pool.f90'];frozen={}
 for n in native:
  q=a.donor/'gnu/source'/n;assert sha(q)==b['compiled_source_sha256'][n];frozen[n]=q.read_bytes()
 for n in ['mod_operational_b2_zero_end_comparison.f90','tests/zero_end_comparison_driver.f90']:frozen[Path(n).name]=(ROOT/'app/operational_b2'/n).read_bytes()
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH'];report={'scope':'ACTUAL_RETAINED_CAT_PACKET_NATIVE_COMPONENT_NOT_FIELD_GO','donor_build_sha256':sha(a.donor/'BUILD_OPERATIONAL.json'),'sources':{n:hashlib.sha256(v).hexdigest() for n,v in frozen.items()},'runs':{}}
 for opt in ['O0','O2']:
  o=a.out/opt;o.mkdir();src=o/'source';src.mkdir()
  for n,v in frozen.items():(src/n).write_bytes(v)
  exe=o/'zero_end.exe';cmd=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(src/n) for n in frozen],'-o',str(exe)]
  cp=subprocess.run(cmd,cwd=o,env=env,capture_output=True,timeout=120);(o/'compile.txt').write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0,cp.stderr
  cp=subprocess.run([str(exe)],cwd=o,env=env,capture_output=True,timeout=20);(o/'stdout.txt').write_bytes(cp.stdout);(o/'stderr.txt').write_bytes(cp.stderr);assert cp.returncode==0,(cp.stdout,cp.stderr)
  report['runs'][opt]={'command':cmd,'executable_sha256':sha(exe),'words_sha256':sha(o/'words.dat'),'stdout':cp.stdout.decode()}
 assert (a.out/'O0/words.dat').read_bytes()==(a.out/'O2/words.dat').read_bytes()
 report.update(status='PASS_O0_O2',native_words_byteexact=True,physical_rewrites=False,positive_positive_exception=False)
 (a.out/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
