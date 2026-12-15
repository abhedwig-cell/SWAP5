"""Same frozen native source image: strict-budget or O0/O2 actual-case replay."""
import argparse,hashlib,importlib.util,json,subprocess,time,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(baseline,output,build,mode):
 reference=json.loads((baseline/'NATIVE_RUN.json').read_text());archive=Path(reference['source_archive'])
 if sha(archive)!=reference['source_archive_sha256']:raise ValueError('Frozen source archive changed')
 output.mkdir();argv=list(reference['argv']);argv[3]=str(output);compile_s=0;command=[]
 if mode=='strict':argv[11]='strict'
 if mode in ('prepared','unprepared'):
  if len(argv)==12:argv.append(mode)
  else:argv[12]=mode
 if mode=='O0':
  frozen=build/('same_source_'+reference['source_image'][:16]);frozen.mkdir(parents=True,exist_ok=True)
  with zipfile.ZipFile(archive) as z:
   for key,digest in reference['source_sha256'].items():
    target=frozen/key;target.parent.mkdir(parents=True,exist_ok=True);data=z.read(Path(key).as_posix())
    if hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Source image checksum')
    if target.exists() and sha(target)!=digest:raise ValueError('Immutable comparison source changed')
    if not target.exists():target.write_bytes(data)
  exe=build/('seasonal_same_source_'+reference['source_image'][:16]+'_O0.exe')
  command=[shutil.which('gfortran'),'-O0','-g','-ffree-line-length-none','-ffp-contract=off','-fopenmp','-fcheck=all',
   '-ffpe-trap=invalid,zero,overflow','-I'+str(build),'-J'+str(build),*[str(frozen/key) for key in reference['source_sha256']],'-o',str(exe)]
  start=time.perf_counter();a=subprocess.run(command,cwd=build,capture_output=True,text=True,timeout=180);compile_s=time.perf_counter()-start
  if a.returncode:raise RuntimeError(a.stderr)
  argv[0]=str(exe)
 start=time.perf_counter();timed_out=False
 with (output/'native_stdout.txt').open('w') as stdout,(output/'native_stderr.txt').open('w') as stderr:
  try:a=subprocess.run(argv,cwd=output,stdout=stdout,stderr=stderr,timeout=300);returncode=a.returncode
  except subprocess.TimeoutExpired:timed_out=True;returncode=124
 receipt=dict(mode=mode,argv=argv,compile_s=compile_s,native_s=time.perf_counter()-start,returncode=returncode,timed_out=timed_out,
  source_sha256=reference['source_sha256'],source_archive=str(archive),source_archive_sha256=sha(archive),exe_sha256=sha(argv[0]),compile_command=command)
 (output/'NATIVE_RUN.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt|{'source_sha256':'See persisted receipt'},indent=2))
 if returncode:return returncode
 spec=importlib.util.spec_from_file_location('audit',ROOT/'tests/b2-native/seasonal_audit.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
 audit.audit(output,Path(argv[8]))
 if mode in ('O0','prepared','unprepared'):
  files=['profiles.csv','intervals.csv','parameters.csv','final.b2state','final.winter','final.canopy']
  comparison={name:dict(equal=(baseline/name).read_bytes()==(output/name).read_bytes(),baseline_sha256=sha(baseline/name),comparison_sha256=sha(output/name)) for name in files}
  (output/(mode+'_comparison.json')).write_text(json.dumps(comparison,indent=2));print('PHYSICAL_BYTES_IDENTICAL',all(v['equal'] for v in comparison.values()))
  if not all(v['equal'] for v in comparison.values()):return 2
 return 0
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('output',type=Path);p.add_argument('build',type=Path);p.add_argument('--mode',choices=['strict','O0','prepared','unprepared'],required=True)
 a=p.parse_args();raise SystemExit(run(a.baseline,a.output,a.build,a.mode))
