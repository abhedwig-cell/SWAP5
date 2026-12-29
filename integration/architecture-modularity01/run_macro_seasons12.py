"""Fresh normal public complete active macro seasons; preserve each original20s day."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--build-only',action='store_true');a=p.parse_args();out=a.work.resolve();out.mkdir(parents=True,exist_ok=True);report=out/'REPORT12.json';assert not report.exists()
 j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),opt=a.opt,events=[],scope='Registered original Andelst481days with two active source-prescribed crops; existing20s native daily jobs; no macro thermal or historical equivalence claim')
 def save():report.write_text(json.dumps(j,indent=2)+'\n')
 def run(label,argv):
  tick=time.monotonic();row=dict(label=label,argv=list(map(str,argv)),status='RUNNING');j['events'].append(row);save()
  with (out/(label+'.stdout')).open('wb') as stdout,(out/(label+'.stderr')).open('wb') as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  row.update(status='PASS' if q.returncode==0 else 'ACTUAL_FAILURE_RETAINED',returncode=q.returncode,orchestration_seconds=time.monotonic()-tick);save()
  if q.returncode:raise RuntimeError((label,q.returncode))
  print('PASS',a.opt,label,flush=True)
 save()
 try:
  launcher=R/'tools/solute/run_water.py';bundle=out/('macro-release06-'+a.opt)/'build006';bundle.parent.mkdir();ev=out/'macro-release06-evidence';ev.mkdir();hot=ev/'public-run';base=[sys.executable,'-B',launcher,'--macro-v5-water']
  run('normal-build',base+['--build-only','--input',a.input,'--output',bundle,'--kernel-opt',a.opt])
  if not a.build_only:
   args=base+['--build-bundle',bundle,'--output',hot]
   for day in [1,2,62,63,116,231,232,233,364,365,366,480,481]:args+=['--checkpoint-at',day]
   run('full481-application',args)
   run('independent481-native-mass-readback',[sys.executable,'-B',R/'tests/macro_release06/audit_public_period.py','--bundle',bundle,'--run',hot,'--output',out/'FULL_AUDIT12.json'])
  j['status']='ACTUAL_FULL481_PUBLIC_MACRO_AND_NATIVE_MASS_READBACK_PASS' if not a.build_only else 'ACTUAL_NORMAL_MACRO_BUILD_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],a.opt,flush=True)
if __name__=='__main__':main()
