import argparse,hashlib,importlib.util,json,subprocess,time,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt,driver):
 out.mkdir(parents=True,exist_ok=True)
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 deps=importlib.util.module_from_spec(spec);spec.loader.exec_module(deps)
 # Existing discovery regex lacks a word boundary and mistakes PG62 used_t
 # assignments for USE d. Correct discovery locally; physical sources unchanged.
 deps.USE_RE=re.compile(r'^\s*use\b\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?([a-z]\w*)',re.I|re.M)
 paths,imports=deps.strict_closure(ROOT,[driver])
 exe=out/(Path(driver).stem+'.exe')
 command=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*map(str,paths),'-o',str(exe)]
 start=time.perf_counter();a=subprocess.run(command,cwd=out,capture_output=True,text=True)
 if a.returncode:raise RuntimeError(a.stderr)
 compile_s=time.perf_counter()-start;start=time.perf_counter()
 a=subprocess.run([str(exe)],cwd=out,capture_output=True,text=True,timeout=60)
 receipt=dict(qualification='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,driver=driver,compile_s=compile_s,native_s=time.perf_counter()-start,returncode=a.returncode,stdout=a.stdout,stderr=a.stderr,command=command,
 source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
 (out/(Path(driver).stem+'_receipt.json')).write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
 if a.returncode:raise RuntimeError(a.stdout+a.stderr)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 p.add_argument('--driver',default='tests/b2-native/winter_heat_driver.f90');a=p.parse_args();run(a.output.resolve(),a.opt,a.driver)
