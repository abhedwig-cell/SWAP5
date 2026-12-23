"""Bounded actual vegetation-case cold proof over the former -20 C failure.
Uses native state files only; original shared meteorology is never reconstructed.
"""
import argparse,concurrent.futures,csv,hashlib,importlib.util,json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(o0,o2,case,out,horizon=691200,split=518400,step=3600):
 out.mkdir();manifest=json.loads((case/'manifest.json').read_text());paths=manifest['native_input_paths']
 builds={opt:json.loads((build/'BUILD_VEGETATION.json').read_text()) for opt,build in [('O0',o0),('O2',o2)]}
 if builds['O0']['image_identity']!=builds['O2']['image_identity']:raise ValueError('Different frozen native images')
 for b in builds.values():
  if sha(b['executable'])!=b['executable_sha256']:raise ValueError('Executable changed')
 inputs={paths[k]:sha(paths[k]) for k in ['case.in','forcing.in','phase.in','daily_weather.in']}
 def trial(name,opt,stop,restart=None):
  dest=out/name;dest.mkdir();b=builds[opt]
  argv=[b['executable'],paths['case.in'],paths['forcing.in'],str(dest),str(step),str(restart) if restart else '-',
   'arithmetic','rsl',paths['phase.in'],str(case/'vegetation'),paths['daily_weather.in'],str(stop),'budget','prepared','phase','source']
  started=time.perf_counter()
  with (dest/'native_stdout.txt').open('w') as so,(dest/'native_stderr.txt').open('w') as se:
   try:status=subprocess.run(argv,stdout=so,stderr=se,timeout=300).returncode
   except subprocess.TimeoutExpired:status=124
  r=dict(qualification='EXPERIMENTAL_NOT_QUALIFIED',opt=opt,argv=argv,returncode=status,native_s=time.perf_counter()-started,
   image_identity=b['image_identity'],source_sha256=b['source_sha256'],executable_sha256=b['executable_sha256'],input_sha256=inputs)
  (dest/'NATIVE_RUN.json').write_text(json.dumps(r,indent=2))
  if status:raise RuntimeError('Native bounded trial failed: '+name)
  if any(sha(p)!=digest for p,digest in inputs.items()):raise ValueError('Original inputs changed')
  if (dest/'run_status.txt').read_text().strip()!='CHECKPOINTED_PREFIX_EXPERIMENTAL_NOT_QUALIFIED':raise ValueError('Wrong prefix status')
  spec=importlib.util.spec_from_file_location('audit',ROOT/'tests/b2-native/seasonal_audit.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
  a=audit.audit(dest,Path(paths['phase.in']),detailed=False)
  if a['final_seconds']!=stop:raise ValueError('Wrong native accepted clock')
  return dest
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
  a=executor.submit(trial,'O0-continuous', 'O0',horizon)
  b=executor.submit(trial,'O2-continuous', 'O2',horizon)
  prefix=executor.submit(trial,'O2-prefix','O2',split).result()
  suffix=trial('O2-cold-suffix','O2',horizon,prefix/'final.b2state')
  o0run=a.result();o2run=b.result()
 checks={name:dict(O0_O2=(o0run/name).read_bytes()==(o2run/name).read_bytes(),
  cold=(o2run/name).read_bytes()==(suffix/name).read_bytes(),sha256=sha(o2run/name))
  for name in ['final.b2state','final.winter','final.canopy','final.crop']}
 for name in ['intervals.csv','profiles.csv','crop_daily.csv']:
  x=(o0run/name).read_bytes().splitlines();y=(o2run/name).read_bytes().splitlines()
  z=(prefix/name).read_bytes().splitlines();v=(suffix/name).read_bytes().splitlines()
  n=sum(1 for _ in csv.DictReader((o2run/'parameters.csv').open())) if name=='profiles.csv' else 0
  checks[name]=dict(O0_O2=x==y,cold=y==z+v[1+n:])
 valid=all(v['O0_O2'] and v['cold'] for v in checks.values())
 r=dict(status='PASS_CHECKPOINTED_EXPERIMENTAL_PREFIX_ONLY' if valid else 'FAIL',scope='Actual fresh original cold forest, bounded eight-day source; full1035day case is NOT claimed complete',horizon_seconds=horizon,split_seconds=split,step_seconds=step,image_identity=builds['O2']['image_identity'],checks=checks)
 (out/'COLD_COMPARISON.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
 return 0 if valid else 1
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('O0',type=Path);p.add_argument('O2',type=Path);p.add_argument('case',type=Path);p.add_argument('out',type=Path)
 p.add_argument('--horizon',type=float,default=691200);p.add_argument('--split',type=float,default=518400);p.add_argument('--step',type=float,default=3600)
 a=p.parse_args();raise SystemExit(run(a.O0,a.O2,a.case,a.out,a.horizon,a.split,a.step))
