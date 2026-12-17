"""One independent Linux biology profile/optimization, retaining every actual attempt."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01'
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--mode',choices=('wofost','tsum'),required=True);a=p.parse_args();a.work.mkdir();j=dict(status='RUNNING',opt=a.opt,mode=a.mode,head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),events=[])
 def save():(a.work/'PLATFORM14.json').write_text(json.dumps(j,indent=2)+'\n')
 def call(label,argv):
  tick=time.monotonic()
  with(a.work/(label+'.stdout')).open('wb')as so,(a.work/(label+'.stderr')).open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 save()
 try:
  call('source-materialization',[sys.executable,'-B',D/'prepare_biology_case14.py','--output',a.work/'source-cache']);bundle=a.work/'bundle';focus=a.work/'focus';full=a.work/'full481'
  call('coherent-normal-build',[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--macro-biology',a.mode,'--build-only','--input',a.work/'source-cache/water'/f'{a.mode}.json','--output',bundle,'--kernel-opt',a.opt])
  call('real-focused-controls',[sys.executable,'-B',D/'focus_biology14.py','--bundle',bundle,'--output',focus])
  call('public-malformed-inputs',[sys.executable,'-B',D/'preflight_biology14.py','--bundle',bundle,'--origin',focus/'two-days/accepted-day-1.zip','--output',a.work/'preflight'])
  call('full481',[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-phase','--full-seasons','--macro-biology',a.mode,'--build-bundle',bundle,'--restart',focus/'two-days/latest-accepted.zip','--output',full])
  call('independent-readback',[sys.executable,'-B',D/'audit_biology14.py','--bundle',bundle,'--prefix',focus/'two-days','--run',full,'--output',a.work/'AUDIT14.json'])
  if a.mode=='wofost':
   call('literal-donor-source',[sys.executable,'-B',D/'prepare_donor14.py','--output',a.work/'donor-source-cache'])
   call('full-independent-literal-donor',[sys.executable,'-B',D/'donor_biology14.py','--bundle',bundle,'--prefix',focus/'two-days','--run',full,'--source-cache',a.work/'donor-source-cache','--output',a.work/'independent-donor'])
  call('late-cold-and-real-refusals',[sys.executable,'-B',D/'late_biology14.py','--bundle',bundle,'--prefix',focus/'two-days','--run',full,'--output',a.work/'late'])
  j['status']='ACTUAL_FULL_BIOLOGY_MACRO_PLATFORM_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],a.mode,a.opt)
if __name__=='__main__':main()
