"""Actual public joint soil/crop cold and refusal controls; no mocked owners."""
import argparse,hashlib,json,os,re,subprocess,sys,time,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();meta=json.loads((a.bundle/'APPLICATION.json').read_bytes());mode='wofost'if meta['project']['mode']==1 else'tsum';j=dict(status='RUNNING',binding=meta['binding'],events=[])
 def save():(a.output/'FOCUS14.json').write_text(json.dumps(j,indent=2)+'\n')
 def run(label,extra=(),rc=0,alias='--macro-v5-crop-project'):
  out=a.output/label;argv=[sys.executable,'-B',R/'tools/solute/run_water.py',alias,'--full-seasons','--macro-biology',mode,'--build-bundle',a.bundle,'--output',out,'--days','2',*extra];tick=time.monotonic()
  with(a.output/(label+'.stdout')).open('wb')as so,(a.output/(label+'.stderr')).open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick));save();assert (q.returncode==0)==(rc==0),(label,q.returncode);return out
 def capsule(out):
  with zipfile.ZipFile(out/'latest-accepted.zip')as z:return {n:z.read(n)for n in z.namelist()}
 save()
 try:
  direct=run('two-days',['--checkpoint-at','1']);origin=direct/'accepted-day-1.zip';cold=run('cold-one-two',['--restart',origin],alias='--macro-v5-crop-phase');expected=capsule(direct);assert capsule(cold)==expected
  controls=[]
  for kind in('reject-crop','reject-solver'):
   out=run(kind,['--restart',origin,'--diagnostic',kind],rc=1);result=json.loads((out/'RESULT.json').read_bytes());assert result['status']=='NATIVE_REFUSED'and result['accepted_day']==1
   work=out/'day-0002';soil=(work/'native.bin-retained.bin').read_bytes();crop=(work/'native.bin-crop-retained.bin').read_bytes()
   with zipfile.ZipFile(origin)as z:assert soil==z.read('native.bin')and crop==z.read('biology.bin')
   assert soil==(work/'native.bin-initial.bin').read_bytes()and crop==(work/'native.bin-crop-initial.bin').read_bytes()
   assert not(work/'native.bin').exists()and not(work/'native.bin-crop.bin').exists()
   text=(work/'stdout').read_text();assert 'BIOLOGY14_ROLLBACK'in text
   intervals=[line.split()for line in text.splitlines()if line.strip().startswith('PROJECT_INTERVAL')];assert intervals and sum(int(x[5])for x in intervals)>0
   retry=run(kind+'-ordinary-retry',['--restart',out/'latest-accepted.zip']);assert capsule(retry)==expected
   controls.append(dict(kind=kind,retained_soil_sha256=H(soil),retained_crop_sha256=H(crop),actual_headcalc_calls=sum(int(x[5])for x in intervals),full_origin_rollback_exact=True,independent_ordinary_retry_exact=True))
  j.update(status='ACTUAL_JOINT_COLD_AND_REAL_REFUSAL_ROLLBACK_RETRY_PASS',controls=controls,cold_capsule_all_members_exact=True)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],mode)
if __name__=='__main__':main()
