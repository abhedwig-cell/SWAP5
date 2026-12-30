"""Frozen native transfer word parity and bounded actual-request benchmark."""
import argparse,hashlib,json,struct,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REFERENCE='fb8ea908869da9c69f4cfc73ccc1dc91a01bea82'
def sha(b):return hashlib.sha256(b).hexdigest()
def run(out,opt,repeats):
 out.mkdir(parents=True,exist_ok=True)
 old=subprocess.check_output(['git','show',REFERENCE+':src/process/mod_b2_atmospheric_transfer.f90'],cwd=ROOT)
 files={'old.f90':old.replace(b'module mod_b2_atmospheric_transfer',b'module mod_b2_atmospheric_transfer_old'),
  'prepared.f90':(ROOT/'src/process/mod_b2_atmospheric_transfer.f90').read_bytes(),
  'driver.f90':(ROOT/'tests/b2-native/transfer_geometry_driver.f90').read_bytes()}
 for name,raw in files.items():(out/name).write_bytes(raw)
 requests=(ROOT/'tests/b2-native/transfer_geometry_actual.in').read_bytes();(out/'requests.in').write_bytes(requests)
 provenance=json.loads((ROOT/'tests/b2-native/transfer_geometry_actual.json').read_text())
 exe=out/'transfer.exe';cmd=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all',
  '-ffpe-trap=invalid,zero,overflow',*[str(out/n) for n in files],'-o',str(exe)]
 report={'scope':'EXPERIMENTAL_TRANSFER_COMPONENT_ONLY_NO_POPULATION_SPEEDUP_CLAIM','reference_commit':REFERENCE,
  'opt':opt,'source_sha256':{n:sha(b) for n,b in files.items()},'original_reference_source_sha256':sha(old),
  'requests_sha256':sha(requests),'requests':provenance,'command':cmd,'status':'BUILDING'}
 def save():(out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
 save();start=time.perf_counter();b=subprocess.run(cmd,cwd=out,capture_output=True,text=True)
 report.update(compile_s=time.perf_counter()-start,compile_returncode=b.returncode,compile_stderr=b.stderr);save()
 if b.returncode:raise RuntimeError(b.stderr)
 report['executable_sha256']=sha(exe.read_bytes());args=[str(exe),str(out/'requests.in'),str(repeats)]
 start=time.perf_counter();r=subprocess.run(args,cwd=out,capture_output=True,text=True,timeout=120)
 report.update(run_command=args,native_wall_s=time.perf_counter()-start,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr)
 (out/'stdout.txt').write_text(r.stdout);(out/'stderr.txt').write_text(r.stderr)
 report['status']='PASS' if r.returncode==0 and 'TRANSFER_GEOMETRY=PASS' in r.stdout else 'FAIL';save()
 if report['status']!='PASS':raise RuntimeError(r.stdout+r.stderr)
 timings=[];actual=[]
 for line in r.stdout.splitlines():
  words=line.split()
  if words[0]=='ACTUAL_NATIVE':actual.append(list(map(float,words[2:5])))
  if words[0]=='GEOMETRY_TIMING':
   timings.append(dict(row=int(words[1]),calls_per_timed_route=int(words[2]),old_cpu_s=float(words[3]),
    absent_context_cpu_s=float(words[4]),prepared_cpu_s=float(words[5]),cheap_constants_cpu_s=float(words[6]),constructor_calls=int(words[7]),constructor_cpu_s=float(words[8])))
 expected=[v['original_ra_rb_rf'] for v in provenance['requests']]
 assert len(actual)==len(expected)
 assert all(struct.pack('3d',*a)==struct.pack('3d',*e) for a,e in zip(actual,expected)),'Actual accepted resistance words differ'
 report.update(actual_accepted_ra_rb_rf_words_exact=True,native_result_word_parity_optimized_and_bisection=True,
  prepared_context_stale_key_negatives_per_request=17,timings=timings,
  timed_production_trial_calls=4*repeats*len(timings),constructor_calls=sum(t['constructor_calls'] for t in timings))
 for n,raw in files.items():assert (out/n).read_bytes()==raw
 save();print(json.dumps({k:v for k,v in report.items() if k not in ('requests','command','stdout')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 p.add_argument('--repeats',type=int,default=10000);a=p.parse_args();assert 1000<=a.repeats<=20000
 run(a.output.resolve(),a.opt,a.repeats)
