"""Fresh-process native seasonal checkpoint continuity on unchanged forcing."""
import argparse, csv, hashlib, importlib.util, json, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(baseline, output, stop):
 reference=json.loads((baseline/'NATIVE_RUN.json').read_text())
 if sha(reference['argv'][0])!=reference['exe_sha256']: raise ValueError('Executable changed')
 if sha(reference['source_archive'])!=reference['source_archive_sha256']: raise ValueError('Frozen source archive changed')
 output.mkdir(); argv=list(reference['argv'])
 inputs={argv[i]:sha(argv[i]) for i in (1,2,8)}
 while len(argv)<14: argv.append('-' if len(argv)==13 else 'prepared')
 receipts={}
 for name in ('prefix','suffix'):
  dest=output/name;dest.mkdir();args=list(argv);args[3]=str(dest)
  args[13]=str(stop) if name=='prefix' else '-'
  if name=='suffix':
   p=output/'prefix';args[5]=str(p/'final.b2state');args[9]=str(p/'final.winter');args[10]=str(p/'final.canopy')
  started=time.perf_counter()
  with (dest/'native_stdout.txt').open('w') as stdout,(dest/'native_stderr.txt').open('w') as stderr:
   try: status=subprocess.run(args,stdout=stdout,stderr=stderr,timeout=300).returncode
   except subprocess.TimeoutExpired: status=124
  receipts[name]=dict(argv=args,returncode=status,native_s=time.perf_counter()-started,exe_sha256=sha(args[0]),
   source_sha256=reference['source_sha256'],source_archive=reference['source_archive'],source_archive_sha256=reference['source_archive_sha256'],input_sha256=inputs)
  (dest/'NATIVE_RUN.json').write_text(json.dumps(receipts[name],indent=2))
  if status: raise RuntimeError('Native cold '+name+' failed')
  if any(sha(p)!=digest for p,digest in inputs.items()):raise ValueError('Native original inputs changed')
  expected='PREFIX_COMPLETE_EXPERIMENTAL_NOT_QUALIFIED' if name=='prefix' else 'COMPLETE_EXPERIMENTAL_NOT_QUALIFIED'
  if (dest/'run_status.txt').read_text().strip()!=expected: raise ValueError('Unexpected completion status')
  spec=importlib.util.spec_from_file_location('audit',ROOT/'tests/b2-native/seasonal_audit.py')
  audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit);audit.audit(dest,Path(args[8]))
 equality={name:dict(equal=(baseline/name).read_bytes()==(output/'suffix'/name).read_bytes(),
  continuous_sha256=sha(baseline/name),cold_sha256=sha(output/'suffix'/name))
  for name in ('final.b2state','final.winter','final.canopy','parameters.csv')}
 def rows(path): return list(csv.DictReader(path.open()))
 continuous=rows(baseline/'intervals.csv');joined=rows(output/'prefix/intervals.csv')+rows(output/'suffix/intervals.csv')
 equality['joined_interval_words']=dict(equal=continuous==joined)
 continuous=rows(baseline/'profiles.csv');joined=rows(output/'prefix/profiles.csv')
 joined+= [r for r in rows(output/'suffix/profiles.csv') if float(r['time_seconds'])>stop]
 equality['joined_profile_words']=dict(equal=continuous==joined)
 result=dict(status='PASS_EXPERIMENTAL_NOT_QUALIFIED' if all(x['equal'] for x in equality.values()) else 'FAIL',
  baseline=str(baseline),stop_seconds=stop,checks=equality,runs=receipts)
 (output/'cold_comparison.json').write_text(json.dumps(result,indent=2))
 print(json.dumps(dict(status=result['status'],receipt=str(output/'cold_comparison.json'),checks=equality),indent=2))
 return 0 if all(x['equal'] for x in equality.values()) else 1
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('output',type=Path);p.add_argument('--stop',type=float,required=True)
 a=p.parse_args();raise SystemExit(run(a.baseline,a.output,a.stop))
