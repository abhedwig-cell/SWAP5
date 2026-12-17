"""Requalify actual retained Linux seasons with current coherent build/guards.

No replacement full trajectory is generated: the original API ZIP and original
failed parent job remain authoritative, and every new native call is recorded.
"""
import argparse,hashlib,io,json,os,subprocess,sys,time,traceback,zipfile,urllib.request,urllib.error
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--receipt',required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args();a.work.mkdir();mode='tsum'if a.receipt.startswith('API_TSUM_')else'wofost';j=dict(mode=mode,status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),events=[],role='CURRENT_REQUALIFICATION_OF_IDENTICAL_RETAINED_FULL_TRAJECTORY_NOT_NEW_FULL_RUN')
 def save():(a.work/'REQUALIFY14.json').write_text(json.dumps(j,indent=2)+'\n')
 def blob(path):return subprocess.check_output(['git','cat-file','blob','HEAD:'+path],cwd=R)
 def call(label,argv):
  tick=time.monotonic()
  with(a.work/(label+'.stdout')).open('wb')as so,(a.work/(label+'.stderr')).open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 save()
 try:
  if a.receipt in('API_CLOCK_O0','API_TSUM_O0','API_TSUM_O2'):
   assert a.receipt.endswith('_'+a.opt)
   rid=50019478567 if mode=='wofost'else 50008539876;pin='e4425926f3deb5a2a555b76b5c3ee1b05fa075f0'if mode=='wofost'else'd31f700cb4ef4e278d6f344739c380ba3c7155f0'
   from capture_artifacts14 import NoRedirect
   def fetch(path):
    q=urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/'+path,headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Accept':'application/vnd.github+json'})
    try:return urllib.request.build_opener(NoRedirect).open(q,timeout=60).read()
    except urllib.error.HTTPError as e:
     assert e.code in(301,302,303,307,308);return urllib.request.urlopen(e.headers['Location'],timeout=90).read()
   api={name:fetch('actions/runs/'+str(rid)+suffix)for name,suffix in [('run.json',''),('jobs.json','/jobs?per_page=100'),('artifacts.json','/artifacts?per_page=100')]};run=json.loads(api['run.json']);assert run['head_sha']==pin;job=next(x for x in json.loads(api['jobs.json'])['jobs']if x['name']==f'biology-macro-seasons ({a.opt}, {mode})');assert job['status']=='completed'and job['conclusion']in('success','failure','timed_out');descriptor=next(x for x in json.loads(api['artifacts.json'])['artifacts']if x['name']=='arch-mod14-'+mode+'-'+a.opt);raw=fetch('actions/artifacts/'+str(descriptor['id'])+'/zip');assert 'sha256:'+H(raw)==descriptor['digest'];receipt=dict(run=rid,head=run['head_sha'],selected_terminal_job=job,original_run_conclusion=run['conclusion'],artifacts=[dict(descriptor=descriptor,original_bytes=len(raw),original_sha256=H(raw),parts=[])]);receipt_raw=json.dumps(receipt,sort_keys=True).encode();(a.work/'ORIGINAL_RECEIPT14.json').write_bytes(receipt_raw)
   with zipfile.ZipFile(a.work/'ORIGINAL_API14.zip','x',zipfile.ZIP_DEFLATED)as z:
    for name,body in api.items():z.writestr(name,body)
   item=receipt['artifacts'][0];parts=[raw]
  else:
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
  j['retained_receipt_sha256']=H(receipt_raw);j['original_api_artifact_sha256']=H(raw);j['original_selected_job_conclusion']=receipt['selected_terminal_job']['conclusion'];j['original_run_conclusion']=receipt.get('original_run_conclusion','See original API snapshot; not inferred from selected job');save()
  if mode=='tsum':
   call('current-source-materialization',[sys.executable,'-B',D/'prepare_biology_case14.py','--output',a.work/'current-source'])
  call('fresh-coherent-normal-build',[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--macro-biology',mode,'--build-only','--input',old/'bundle/source/wofost.json'if mode=='wofost'else a.work/'current-source/water/tsum.json','--output',bundle,'--kernel-opt',a.opt])
  if mode=='wofost':
   sys.path.insert(0,str(R/'app/hybrid_water'));sys.path.insert(0,str(D));from coherent_actor14 import verify_equivalent
   _,proof=verify_equivalent(old/'bundle',bundle);j['exact_native_execution_image']=proof;save()
  call('current-focused',[sys.executable,'-B',D/'focus_biology14.py','--bundle',bundle,'--output',a.work/'focus'])
  call('current-public-negative-controls',[sys.executable,'-B',D/'preflight_biology14.py','--bundle',bundle,'--origin',prefix/'accepted-day-1.zip','--output',a.work/'preflight'])
  if mode=='wofost':
   call('current-full-readback',[sys.executable,'-B',D/'audit_biology14.py','--bundle',old/'bundle','--coherent-equivalent',bundle,'--prefix',oldprefix,'--run',full,'--output',audit])
   call('literal-donor-source',[sys.executable,'-B',D/'prepare_donor14.py','--output',a.work/'donor-source'])
   call('current-full-independent-donor-and-negative',[sys.executable,'-B',D/'donor_biology14.py','--bundle',old/'bundle','--coherent-equivalent',bundle,'--prefix',oldprefix,'--run',full,'--source-cache',a.work/'donor-source','--output',a.work/'donor'])
   args=['--equivalent-clock-bundle',old/'bundle','--original-clock-audit',audit,'--current-prefix',prefix]
  else:
   call('current-full-tsum-readback',[sys.executable,'-B',D/'audit_biology14.py','--bundle',old/'bundle','--original-tsum','--prefix',oldprefix,'--run',full,'--output',audit])
   args=['--original-tsum-bundle',old/'bundle','--original-tsum-audit',audit,'--current-prefix',prefix,'--original-tsum-materialized-build',old/'bundle/native-build','--original-tsum-archive',archive,'--original-tsum-receipt',a.work/'ORIGINAL_RECEIPT14.json']
  call('current-late-cold-refusal-rollback-retry',[sys.executable,'-B',D/'late_biology14.py','--bundle',bundle,'--prefix',oldprefix,'--run',full,'--output',a.work/'late',*args])
  j['status']='ACTUAL_RETAINED_FULL481_CURRENT_COHERENT_REQUALIFICATION_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
