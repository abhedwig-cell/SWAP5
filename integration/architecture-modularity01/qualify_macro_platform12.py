"""One actual full active macro platform qualification with unchanged per-day limits."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01'
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();w=a.work;w.mkdir();out=w/('arch-mod12-macro-'+a.opt);cache=w/'source-cache';cache.mkdir();j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),opt=a.opt,events=[])
 def save():(w/'PLATFORM12.json').write_text(json.dumps(j,indent=2)+'\n')
 def run(label,script,*args):
  argv=[sys.executable,'-B',D/script,*map(str,args)];tick=time.monotonic()
  with (w/(label+'.stdout')).open('wb') as stdout,(w/(label+'.stderr')).open('wb') as stderr:q=subprocess.run(argv,cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 save()
 try:
  run('original-input','prepare_macro_case12.py','--output',cache/'input')
  run('complete481','run_macro_seasons12.py','--work',out,'--input',cache/'input','--opt',a.opt)
  run('cold-preflight','cold_macro_seasons12.py','--work',out,'--opt',a.opt)
  bundle=out/('macro-release06-'+a.opt)/'build006';hot=out/'macro-release06-evidence/public-run'
  for day in (1,116,366,480):run('season-owner-'+str(day),'probe_macro_season12.py','--bundle',bundle,'--origin',hot/('day-'+str(day).zfill(4))/'native.bin','--day',day,'--output',out/('owner-day'+str(day)))
  run('full-audit','audit_macro_seasons12.py','--work',w,'--opt',a.opt,'--output',w/'AUDIT12.json')
  j['status']='ACTUAL_FULL_ACTIVE_MACRO_SEASONS_ROLLBACK_COLD_PLATFORM_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],a.opt,flush=True)
if __name__=='__main__':main()
