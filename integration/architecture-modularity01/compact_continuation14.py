"""Run actual public compact native continuation; preserve every attempted gate."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for name in ('provider','bundle','case','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();a.output.mkdir()
 j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),BUILD_sha256=H(a.bundle/'BUILD.json'),events=[])
 def save():(a.output/'CONTINUATION14.json').write_text(json.dumps(j,indent=2)+'\n')
 def public(label,last,origin=None,first=None):
  target=a.output/label
  argv=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER','--experimental-project',str(a.case),'--original-output','--private-state-policy','compact-module-state-v1','--reference-work',str(a.provider),'--kernel-opt',a.opt,'--donor-opt',a.opt,'--build-bundle',str(a.bundle),'--days',str(last),'--checkpoint-at',str(last),'--timeout-seconds','20','--output',str(target)]
  if origin:argv+=['--restart',str(origin),'--restart-day',str(first)]
  tick=time.monotonic();row=dict(label=label,argv=argv,status='RUNNING');j['events'].append(row);save()
  with(a.output/(label+'.stdout')).open('wb')as so,(a.output/(label+'.stderr')).open('wb')as se:
   q=subprocess.run(argv,cwd=R,stdout=so,stderr=se,timeout=90,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
  row.update(returncode=q.returncode,outer_seconds=time.monotonic()-tick);save();assert q.returncode==0,label
  result=json.loads((target/'RESULT.json').read_bytes());assert result['first_refusal']is None and result['committed_days']==last-(first or 0)
  row['model_and_controller_seconds']=result['model_and_controller_seconds'];assert row['model_and_controller_seconds']<=20
  row['status']='ACTUAL_PUBLIC_COMPACT_INTERVAL_PASS';save();return target
 save()
 try:
  direct=public('direct3',3);prefix=public('prefix1',1);origin=prefix/'accepted-column-1-day-1.zip';before=H(origin)
  cold=public('cold1-3',3,origin,1);assert H(origin)==before
  members={}
  with zipfile.ZipFile(direct/'accepted-column-1-day-3.zip')as x,zipfile.ZipFile(cold/'accepted-column-1-day-3.zip')as y:
   for name in ('result.end','macro.bin'):
    b=x.read(name);assert b==y.read(name),name;members[name]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
  j.update(status='ACTUAL_PUBLIC_COMPACT_OWN_COLD_NATIVE_EXACT_PASS',native_members=members,scope='Original three days, fresh-process own day1 cold, full native payload bytes exact. Not a full-season qualification.')
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
