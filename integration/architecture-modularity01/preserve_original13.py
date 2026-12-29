"""Actual unchanged strict original constructor through the optional-source seam."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01';sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_season13 import verify_bundle
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--normalized-bundle',type=Path,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--reference-root',type=Path);p.add_argument('--reference-zip',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();meta,_=verify_bundle(a.normalized_bundle);opt=meta['build']['optimization'];out=a.output;j=dict(status='RUNNING',opt=opt,scope='Actual first two complete original days, no fresh original481day claim. Normalized full481 qualification is separate.',events=[])
 def save():(out/'REPORT13.json').write_text(json.dumps(j,indent=2)+'\n')
 def call(label,args):
  tick=time.monotonic();argv=[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-water',*args]
  with(out/(label+'.stdout')).open('wb')as stdout,(out/(label+'.stderr')).open('wb')as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 save()
 try:
  call('normal-original-build',['--build-only','--input',a.input,'--output',out/'bundle','--kernel-opt',opt,'--reuse-record',a.normalized_bundle/'native-build/BUILD.json'])
  call('actual-two-original-days',['--build-bundle',out/'bundle','--output',out/'two-days','--days',2])
  if a.reference_zip:
   expected=json.loads((D/'SOURCE_AND_RAW_CUSTODY12.json').read_text())['actual_binary_parts'][a.reference_zip.name];assert H(a.reference_zip.read_bytes())==expected['sha256'];z=zipfile.ZipFile(a.reference_zip)
   def read(name):return z.read('macro12/arch-mod12-macro-'+opt+'/'+name)
  else:
   assert a.reference_root;manifest=json.loads((D/('MACRO12_RAW.json'if opt=='O0'else'MACRO12_O2_RAW.json')).read_text())
   def read(name):
    b=(a.reference_root/name).read_bytes();assert H(b)==manifest['members'][a.reference_root.name+'/'+name]['sha256'];return b
  for day in(1,2):
   for name in('native.bin','native.bin-initial.bin'):assert(out/'two-days'/f'day-{day:04d}'/name).read_bytes()==read(f'macro-release06-evidence/public-run/day-{day:04d}/'+name)
  j.update(status='ACTUAL_STRICT_ORIGINAL_OPTIONAL_ARGUMENTS_ABSENT_TWO_DAYS_NATIVE_EXACT_PASS',native_images_exact=4,accepted_reference='Authenticated actual unit12 original full source/native archive',native_limit_seconds=20)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],opt,flush=True)
if __name__=='__main__':main()
