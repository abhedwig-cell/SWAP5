"""Requalify actual retained Linux seasons with current coherent build/guards.

No replacement full trajectory is generated: the original API ZIP and original
failed parent job remain authoritative, and every new native call is recorded.
"""
import argparse,hashlib,io,json,os,subprocess,sys,time,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--receipt',required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args();a.work.mkdir();j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),events=[],role='CURRENT_REQUALIFICATION_OF_IDENTICAL_RETAINED_FULL_TRAJECTORY_NOT_NEW_FULL_RUN')
 def save():(a.work/'REQUALIFY14.json').write_text(json.dumps(j,indent=2)+'\n')
 def blob(path):return subprocess.check_output(['git','cat-file','blob','HEAD:'+path],cwd=R)
 def call(label,argv):
  tick=time.monotonic()
  with(a.work/(label+'.stdout')).open('wb')as so,(a.work/(label+'.stderr')).open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 save()
 try:
  receipt_raw=blob('integration/architecture-modularity01/'+a.receipt);receipt=json.loads(receipt_raw);assert receipt['run']==50019478567 and receipt['head']=='e4425926f3deb5a2a555b76b5c3ee1b05fa075f0';item=next(x for x in receipt['artifacts']if x['descriptor']['name']=='arch-mod14-wofost-'+a.opt);parts=[]
  for part in item['parts']:
   raw=blob('integration/architecture-modularity01/'+part['path']);assert H(raw)==part['sha256']
   with zipfile.ZipFile(io.BytesIO(raw))as z:payload=z.read('payload.bin');assert H(payload)==part['payload_sha256'];parts.append(payload)
  raw=b''.join(parts);assert len(raw)==item['original_bytes']and H(raw)==item['original_sha256'];archive=a.work/'actual-original-api-artifact.zip';archive.write_bytes(raw);extracted=a.work/'original'
  with zipfile.ZipFile(io.BytesIO(raw))as z:
   assert z.testzip()is None
   for name in z.namelist():
    dest=(extracted/name).resolve();assert dest.is_relative_to(extracted.resolve())
   z.extractall(extracted)
  old=extracted/'biology14';bundle=a.work/'coherent-bundle';prefix=a.work/'focus/two-days';full=old/'full481';oldprefix=old/'focus/two-days';audit=a.work/'AUDIT14.json'
  j['retained_receipt_sha256']=H(receipt_raw);j['original_api_artifact_sha256']=H(raw);j['original_parent_conclusion']=receipt['selected_terminal_job']['conclusion'];save()
  call('fresh-coherent-normal-build',[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--macro-biology','wofost','--build-only','--input',old/'bundle/source/wofost.json','--output',bundle,'--kernel-opt',a.opt])
  sys.path.insert(0,str(R/'app/hybrid_water'));sys.path.insert(0,str(D));from coherent_actor14 import verify_equivalent
  _,proof=verify_equivalent(old/'bundle',bundle);j['exact_native_execution_image']=proof;save()
  call('current-focused',[sys.executable,'-B',D/'focus_biology14.py','--bundle',bundle,'--output',a.work/'focus'])
  call('current-public-negative-controls',[sys.executable,'-B',D/'preflight_biology14.py','--bundle',bundle,'--origin',prefix/'accepted-day-1.zip','--output',a.work/'preflight'])
  call('current-full-readback',[sys.executable,'-B',D/'audit_biology14.py','--bundle',old/'bundle','--coherent-equivalent',bundle,'--prefix',oldprefix,'--run',full,'--output',audit])
  call('literal-donor-source',[sys.executable,'-B',D/'prepare_donor14.py','--output',a.work/'donor-source'])
  call('current-full-independent-donor-and-negative',[sys.executable,'-B',D/'donor_biology14.py','--bundle',old/'bundle','--coherent-equivalent',bundle,'--prefix',oldprefix,'--run',full,'--source-cache',a.work/'donor-source','--output',a.work/'donor'])
  call('current-late-cold-refusal-rollback-retry',[sys.executable,'-B',D/'late_biology14.py','--bundle',bundle,'--prefix',oldprefix,'--run',full,'--equivalent-clock-bundle',old/'bundle','--original-clock-audit',audit,'--current-prefix',prefix,'--output',a.work/'late'])
  j['status']='ACTUAL_RETAINED_FULL481_CURRENT_COHERENT_REQUALIFICATION_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
