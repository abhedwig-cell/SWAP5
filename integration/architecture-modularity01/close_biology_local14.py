"""Wait for the declared isolated O0 trajectory, then run remaining gates once.

No automatic native retries, whole-season duplicates, publication or admission.
"""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);a=p.parse_args();w=a.work_root;cache=w/'arch-mod14-input-cache';report=cache/'LOCAL_CLOSE14.json';assert not report.exists();j=dict(status='WAITING_FOR_ISOLATED_O0_FULL',events=[],no_duplicate_full_season=True,no_automatic_native_retry=True)
 roots={opt:w/('arch-mod14-'+opt)for opt in('O0','O2')};bundles={opt:roots[opt]/'wofost-coherent-v12'for opt in roots};prefixes={'O0':roots['O0']/'focus-wofost-coherent-v14/two-days','O2':roots['O2']/'focus-wofost-coherent-v12/two-days'};full=roots['O0']/'full-wofost-coherent-v15';old2=roots['O2']/'wofost-clock-v10';oldprefix2=roots['O2']/'focus-wofost-clock-v10/two-days';full2=roots['O2']/'full-wofost-clock-v10'
 def save():report.write_text(json.dumps(j,indent=2)+'\n')
 def call(label,script,*args):
  argv=[sys.executable,'-B',R/script,*args];tick=time.monotonic()
  with(cache/(label+'.stdout')).open('wb')as so,(cache/(label+'.stderr')).open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,env={**os.environ,'PATH':r'C:\msys64\ucrt64\bin'+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 def gate(label,name,*args):call(label,'integration/architecture-modularity01/'+name,*args)
 save()
 try:
  while True:
   m=json.loads((full/'RESULT.json').read_bytes())
   if m['status']!='RUNNING':break
   time.sleep(10)
  assert m['status']=='FULL_ORIGINAL_PERIOD_COMPLETED'and m['accepted_day']==481,m['status']
  # The continuation owner writes its segment manifest just after child exit.
  for _ in range(10):
   if(full/'INHERITED_SEGMENT14.json').exists():break
   time.sleep(1)
  assert(full/'INHERITED_SEGMENT14.json').exists();j['status']='RUNNING_REMAINING_LOCAL_GATES';save()
  gate('O0-full-current-readback','audit_biology14.py','--bundle',bundles['O0'],'--prefix',roots['O0']/'focus-wofost-clock-v10/two-days','--run',full,'--output',roots['O0']/'AUDIT_WOFOST_COHERENT14.json')
  gate('O0-full-independent-literal-donor','donor_biology14.py','--bundle',bundles['O0'],'--prefix',roots['O0']/'focus-wofost-clock-v10/two-days','--run',full,'--source-cache',cache/'biology-donor','--output',roots['O0']/'donor-full-coherent-v15')
  gate('WOFOST-all481-same-host-optimization','compare_biology_optimizations14.py','--O0-bundle',bundles['O0'],'--O2-bundle',old2,'--O2-coherent-equivalent',bundles['O2'],'--O0-prefix',roots['O0']/'focus-wofost-clock-v10/two-days','--O2-prefix',oldprefix2,'--O0-run',full,'--O2-run',full2,'--output',cache/'WOFOST_FULL_OPTIMIZATION14.json')
  gate('O0-current-public-negative-controls','preflight_biology14.py','--bundle',bundles['O0'],'--origin',prefixes['O0']/'accepted-day-1.zip','--output',roots['O0']/'preflight-wofost-coherent-v15')
  gate('O2-current-structural-compiler-negative-controls','preflight_biology14.py','--bundle',bundles['O2'],'--origin',prefixes['O2']/'accepted-day-1.zip','--output',roots['O2']/'preflight-wofost-coherent-v15')
  for opt in('O0','O2'):
   extra=[]if opt=='O0'else['--equivalent-clock-bundle',old2,'--original-clock-audit',roots['O2']/'AUDIT_WOFOST_COHERENT14.json','--current-prefix',prefixes['O2']]
   gate(opt+'-wofost-late-cold-refusal','late_biology14.py','--bundle',bundles[opt],'--prefix',roots['O0']/'focus-wofost-clock-v10/two-days'if opt=='O0'else oldprefix2,'--run',full if opt=='O0'else full2,'--output',roots[opt]/'late-wofost-coherent-v15',*extra)
  for opt in('O0','O2'):
   root=roots[opt];bundle=root/'tsum-coherent-v15';prefix=root/'focus-tsum-coherent-v15/two-days'
   call(opt+'-tsum-current-coherent-build','tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--macro-biology','tsum','--build-only','--input',cache/'refined14/water/tsum.json','--output',bundle,'--kernel-opt',opt,'--reuse-record',bundles[opt]/'native-build/BUILD.json')
   gate(opt+'-tsum-current-own-cold-rollback','focus_biology14.py','--bundle',bundle,'--output',root/'focus-tsum-coherent-v15')
   gate(opt+'-tsum-current-public-negative-controls','preflight_biology14.py','--bundle',bundle,'--origin',prefix/'accepted-day-1.zip','--output',root/'preflight-tsum-coherent-v15')
   gate(opt+'-tsum-source-proved-late-cold-refusal','late_biology14.py','--bundle',bundle,'--prefix',root/'focus-tsum-v7/two-days','--run',root/'full-tsum-v7','--original-tsum-bundle',root/'tsum-v7','--original-tsum-audit',root/'AUDIT_TSUM_ORIGINAL14.json','--current-prefix',prefix,'--output',root/'late-tsum-coherent-v15')
  for opt in('O0','O2'):
   gate(opt+'-strict-and-bounded-default-preservation','preserve_biology_defaults14.py','--opt',opt,'--reuse-record',bundles[opt]/'native-build/BUILD.json','--input',cache/'refined14/water','--reference-cache',cache/'default-reference','--output',roots[opt]/'default-preservation-coherent-v15')
  j['status']='ACTUAL_LOCAL_BIOLOGY_FULL_CURRENT_GATES_PASS_NOT_CANONICAL_ADMISSION'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
