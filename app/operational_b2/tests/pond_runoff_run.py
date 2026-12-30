"""Original native PONDRUNOFF controls; donor objects frozen, no model runs."""
import argparse,hashlib,importlib.util,json,os,shutil,struct,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for n in ('donor','allocated_O0','allocated_O2','proof'):p.add_argument(n,type=Path)
 a=p.parse_args();a.proof.mkdir(exist_ok=False)
 donor=json.loads((a.donor/'BUILD_OPERATIONAL.json').read_text());assert donor['status']=='BUILT'
 assert sha(donor['executable'])==donor['executable_sha256']
 spec=importlib.util.spec_from_file_location('pond',ROOT/'app/operational_b2/ground_pond_patch.py')
 patch=importlib.util.module_from_spec(spec);spec.loader.exec_module(patch)
 source=(a.donor/'gnu/source/boundtop.f90').read_text()
 # Test-only visibility of two existing native inputs; no new arithmetic.
 marker='private\npublic :: pondrunoff';assert source.count(marker)==1
 source=source.replace(marker,'private\npublic :: h0max,k1max\npublic :: pondrunoff',1)
 driver=(ROOT/'app/operational_b2/tests/pond_runoff_driver.f90').read_bytes()
 objects=[f for f in (a.donor/'gnu').glob('*.o') if f.name not in ('boundtop.o','swap_main.o')]
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 report={'scope':'CONTROLLED_ORIGINAL_NATIVE_PONDRUNOFF_ONLY_NO_FIELD_GO','donor_build_sha256':sha(a.donor/'BUILD_OPERATIONAL.json'),
  'generator_sha256':sha(ROOT/'app/operational_b2/ground_pond_patch.py'),'driver_sha256':hashlib.sha256(driver).hexdigest(),
  'unchanged_donor_objects_sha256':{f.name:sha(f) for f in objects},'runs':{}}
 data={}
 for opt,allocated in [('O0',a.allocated_O0),('O2',a.allocated_O2)]:
  for variant in ['reference','candidate']:
   b=allocated/(a.proof.name+'-'+variant);b.mkdir();s=source if variant=='reference' else patch.small_runoff(source)
   f=b/'boundtop.f90';f.write_text(s,newline='\n');(b/'driver.f90').write_bytes(driver)
   base=['C:/msys64/ucrt64/bin/gfortran.exe','-'+opt,'-ffree-line-length-none','-ffp-contract=off','-J',str(b),'-I',str(b),'-I',str(a.donor/'gnu')]
   commands=[base+['-c',str(f),'-o',str(b/'boundtop.o')],base+['-c',str(b/'driver.f90'),'-o',str(b/'driver.o')]]
   rsp=b/'objects.rsp';rsp.write_text('\n'.join('"'+f.as_posix()+'"' for f in [*objects,b/'boundtop.o',b/'driver.o'])+'\n')
   exe=b/'runoff.exe';commands.append([base[0],'@'+str(rsp),'-o',str(exe)])
   for cmd in commands:
    cp=subprocess.run(cmd,cwd=b,env=env,capture_output=True,timeout=60)
    with (b/'compiler.txt').open('ab') as log:log.write(cp.stdout+cp.stderr)
    if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
   for mode in ['OFF','ON']:
    run=a.proof/(opt+'-'+variant+'-'+mode);run.mkdir();env['SWAP_OPERATIONAL_B2']='1' if mode=='ON' else '0'
    cp=subprocess.run([str(exe)],cwd=run,env=env,capture_output=True,timeout=10)
    (run/'stdout.txt').write_bytes(cp.stdout);(run/'stderr.txt').write_bytes(cp.stderr)
    if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
    raw=(run/'words.dat').read_bytes();values=struct.unpack('<20d',raw);data[(opt,variant,mode)]=raw
    report['runs'][opt+'-'+variant+'-'+mode]={'native_source_sha256':sha(f),'exe_sha256':sha(exe),'stdout':cp.stdout.decode(),
     'words_sha256':hashlib.sha256(raw).hexdigest(),'max_balance_mm':max(abs(values[i]) for i in range(3,20,4))}
  assert data[(opt,'reference','OFF')]==data[(opt,'candidate','OFF')],'OFF default changed'
  v=struct.unpack('<20d',data[(opt,'candidate','ON')]);old=struct.unpack('<20d',data[(opt,'reference','ON')])
  assert max(abs(v[i]) for i in range(3,20,4))<=1e-12,'native analytic runoff mass not closed'
  assert abs(old[7])>1e-6,'old tiny-runoff defect not reproduced'
  assert data[(opt,'reference','ON')][96:]==data[(opt,'candidate','ON')][96:],'above-threshold branch changed'
 assert data[('O0','candidate','ON')]==data[('O2','candidate','ON')],'O0/O2 candidate words differ'
 assert all(sha(f)==report['unchanged_donor_objects_sha256'][f.name] for f in objects)
 report.update(status='PASS',OFF_native_words_byteexact=True,above_threshold_words_byteexact=True,O0_O2_candidate_words_byteexact=True)
 (a.proof/'RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='runs' and k!='unchanged_donor_objects_sha256'},indent=2))
if __name__=='__main__':main()
