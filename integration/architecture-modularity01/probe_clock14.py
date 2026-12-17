"""Actual old-clock refusal and repaired fixed-step source clock, not a full run."""
import argparse,hashlib,json,os,subprocess,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--old-bundle',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--origin',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();old=json.loads((a.old_bundle/'APPLICATION.json').read_bytes());new=json.loads((a.bundle/'APPLICATION.json').read_bytes());assert old['project']==new['project']and old['sources']==new['sources']and new['project']['maximum_caller_interval_days']==.001;compiler=new['build']['compile'][0]['command']['argv'][0];j=dict(status='RUNNING',events=[],original_binding=old['binding'],repaired_binding=new['binding'],origin_soil_sha256=H(a.origin/'native.bin'),origin_crop_sha256=H(a.origin/'native.bin-crop.bin'),scope='Declared actual old day304 context tests source-clock repair. Cross-opt diagnostic origin permitted only here and identified; no current O0 own full trajectory or transferable public checkpoint claimed. New full profiles must start day0.')
 def save():(a.output/'CLOCK14.json').write_text(json.dumps(j,indent=2)+'\n')
 def run(label,bundle,meta,soil,crop,day):
  exe=bundle/'native-build'/Path(meta['build']['executable']).name;assert H(exe)==meta['build']['executable_sha256'];target=a.output/(label+'.bin');argv=[exe,bundle/'input/native-input',soil,target,meta['project']['material_id'],str(day),crop,'','.001'];tick=time.monotonic();q=subprocess.Popen(list(map(str,argv)),cwd=a.output,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'PATH':str(Path(compiler).parent)+os.pathsep+os.environ.get('PATH','')})
  try:so,se=q.communicate(timeout=max(0,20-(time.monotonic()-tick)));censored=False
  except subprocess.TimeoutExpired:q.kill();so,se=q.communicate();censored=True
  row=dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,censored=censored,seconds=time.monotonic()-tick,limit_seconds=20,deadline_includes_process_creation=True);j['events'].append(row);(a.output/(label+'.stdout')).write_bytes(so);(a.output/(label+'.stderr')).write_bytes(se);save();return row,so.decode(errors='replace'),target
 save()
 try:
  soil=a.origin/'native.bin';crop=a.origin/'native.bin-crop.bin';refused,text,target=run('old-clock-ordinary',a.old_bundle,old,soil,crop,305);assert refused['returncode']==14 and not refused['censored']and refused['seconds']<=20 and 'BIOLOGY14_ROLLBACK'in text;assert Path(str(target)+'-retained.bin').read_bytes()==soil.read_bytes()and Path(str(target)+'-crop-retained.bin').read_bytes()==crop.read_bytes()
  old_intervals=[line.split()for line in text.splitlines()if line.strip().startswith('PROJECT_INTERVAL')];old_min=min(float(v[3])-float(v[2])for v in old_intervals);assert 0<old_min<1e-10
  positive=[]
  for label in('corrected-direct','corrected-independent-repeat'):
   event,text,target=run(label,a.bundle,new,soil,crop,305);assert event['returncode']==0 and not event['censored']and event['seconds']<=20
   intervals=[line.split()for line in text.splitlines()if line.strip().startswith('PROJECT_INTERVAL')];assert intervals and min(float(v[3])-float(v[2])for v in intervals)>1e-8
   assert all(int(v[4])==0 for v in intervals);assert Path(str(target)+'-initial.bin').read_bytes()==soil.read_bytes()and Path(str(target)+'-crop-initial.bin').read_bytes()==crop.read_bytes();positive.append(target)
  for suffix in('','-crop.bin'):assert Path(str(positive[0])+suffix).read_bytes()==Path(str(positive[1])+suffix).read_bytes()
  for label,origin in zip(('own-cold-a','own-cold-b'),positive):
   event,text,target=run(label,a.bundle,new,origin,Path(str(origin)+'-crop.bin'),306);assert event['returncode']==0 and not event['censored']and event['seconds']<=20
  for suffix in('','-crop.bin'):assert Path(str(a.output/'own-cold-a.bin')+suffix).read_bytes()==Path(str(a.output/'own-cold-b.bin')+suffix).read_bytes()
  j.update(status='ACTUAL_SOURCE_CLOCK_REFUSAL_FULL_ROLLBACK_REPAIR_REPEAT_AND_COLD_PASS',old_minimum_requested_days=old_min,new_fixed_caller_step_days=.001,native_limit_seconds=20,clock_snap_and_all_kernel_gates_unchanged=True)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
