"""One autonomous original-OFF / operational-ON native integration gate."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('build',type=Path);p.add_argument('out',type=Path);p.add_argument('--sym',type=Path,required=True)
 p.add_argument('--original',type=Path,required=True);p.add_argument('--master-case',type=Path,required=True);a=p.parse_args()
 assert not a.out.exists(),'Unique native evidence must not be overwritten'
 a.out.mkdir(parents=True);control={'status':'WAIT_BUILD','build':str(a.build),'script_sha256':sha(Path(__file__))}
 def save():
  t=a.out/'CONTROL.partial';t.write_text(json.dumps(control,indent=2));t.replace(a.out/'CONTROL.json')
 save();deadline=time.monotonic()+360
 while True:
  try:b=json.loads((a.build/'BUILD_OPERATIONAL.json').read_text())
  except (FileNotFoundError,json.JSONDecodeError):b={}
  if b.get('status') in ['BUILT','FAILED']:break
  if time.monotonic()>deadline:control['status']='BUILD_WAIT_CENSORED';save();return
  time.sleep(2)
 if b['status']!='BUILT':control.update(status='BUILD_FAILED',error=b.get('error'));save();return
 exe=Path(b['executable']);assert sha(exe)==b['executable_sha256']
 control.update(executable=str(exe),executable_sha256=sha(exe),build_receipt_sha256=sha(a.build/'BUILD_OPERATIONAL.json'))
 original=json.loads((a.original/'input_manifest.json').read_text())
 source=json.loads((a.master_case/'manifest.json').read_text())
 control['original_input_sha256']=original['input_sha256'];control['master_manifest_sha256']=sha(a.master_case/'manifest.json')
 sys.path.insert(0,str(a.sym/'workflows/swap-wofost'))
 from run_models import audit
 from b2_full_native_solar_replay import readrows,compare
 for label in ['OFF','ON']:
  case=a.out/label;case.mkdir()
  for name,digest in original['input_sha256'].items():
   assert sha(a.original/name)==digest;shutil.copyfile(a.original/name,case/name)
  for name in ['forcing.in','case.in','phase.in']:
   path=Path(source['native_input_paths'][name]);shutil.copyfile(path,case/('operational_b2_'+name))
  env=os.environ.copy();env['SWAP_OPERATIONAL_B2']='1' if label=='ON' else '0'
  env['PATH']='C:/msys64/ucrt64/bin'+os.pathsep+env['PATH'];start=time.monotonic()
  with (case/'stdout.txt').open('wb') as stdout,(case/'stderr.txt').open('wb') as stderr:
   process=subprocess.Popen([str(exe)],cwd=case,env=env,stdout=stdout,stderr=stderr)
   control.update(status='NATIVE_'+label,pid=process.pid,case=str(case));save()
   timed_out=False
   while process.poll() is None:
    if time.monotonic()-start>3600:
     timed_out=True;process.kill();process.wait();break
    csv=case/'operational_b2_boundary.csv'
    if csv.exists() and csv.stat().st_size:
     with csv.open('rb') as f:
      f.seek(max(0,csv.stat().st_size-8192));tail=f.read().decode(errors='replace').splitlines()
     if tail:control['last_boundary_row']=tail[-1]
    control['native_elapsed_seconds']=time.monotonic()-start;save();time.sleep(2)
  result={'returncode':process.returncode,'seconds':time.monotonic()-start,'timed_out':timed_out,
          'inputs_unchanged':all(sha(case/n)==d for n,d in original['input_sha256'].items())}
  control[label]=result
  if timed_out or process.returncode not in [0,100]:
   control['status']='TIMEOUT' if timed_out else 'GENUINE_NATIVE_FAILURE';save();return
  rows=readrows(case/'result_output.csv');result['rows']=len(rows)
  result['report_days']=sum('2025-01-01'<=r['DATE']<='2026-10-31' for r in rows)
  assert len(rows)==1036 and result['report_days']==669
  result['comparison_to_B0']=compare(readrows(a.original/'result_output.csv'),rows)
  try:result['original_daily_audit']=audit(case/'result_output.csv',original)
  except Exception as e:result['audit_error']=repr(e)
  if label=='OFF' and (not result['comparison_to_B0']['exact_parsed'] or 'audit_error' in result):
   control['status']='OFF_PRESERVATION_FAILED';save();return
  save()
 control['status']='NATIVE_COMPLETE_LOCAL_VALIDATION_PENDING';save()
if __name__=='__main__':main()
