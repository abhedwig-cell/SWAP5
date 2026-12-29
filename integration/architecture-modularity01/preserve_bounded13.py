"""Run current zero10/crop09-v2 and phase11 owners with verified objects."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_season13 import verify_bundle
def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();meta,_=verify_bundle(a.bundle);opt=meta['build']['optimization'];j=dict(status='RUNNING',opt=opt,events=[])
 def save():(a.output/'REPORT13.json').write_text(json.dumps(j,indent=2)+'\n')
 save()
 try:
  for owner in ('macro_zero10','macro_phase11'):
   argv=[sys.executable,'-B',R/'tests'/owner/'qualify.py','--opt',opt,'--build',a.output/(owner+'-build'),'--output',a.output/(owner+'-evidence'),'--reuse-record',a.bundle/'native-build/BUILD.json']
   if owner=='macro_phase11':argv+=['--project',a.input,'--reference',a.reference]
   tick=time.monotonic()
   with(a.output/(owner+'.stdout')).open('wb')as stdout,(a.output/(owner+'.stderr')).open('wb')as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
   j['events'].append(dict(owner=owner,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-tick));save();assert q.returncode==0,owner;result=json.loads((a.output/(owner+'-evidence/RESULT.json')).read_text());assert result['complete']and result['physics_changes']==False and result['budget_changes']==False
  j['status']='ACTUAL_CURRENT_BOUNDED_ZERO10_CROP09_V2_AND_PHASE11_OWNERS_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],opt,flush=True)
if __name__=='__main__':main()
