"""One independent normalized seasonal matrix cell; no metadata model replay."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01';H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();a.work.mkdir();cache=a.work/'source-cache';cache.mkdir();out=a.work/('arch-mod13-normalized-'+a.opt);out.mkdir();bundle=out/'bundle';j=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),opt=a.opt,events=[])
 def save():(a.work/'PLATFORM13.json').write_text(json.dumps(j,indent=2)+'\n')
 def call(label,argv):
  tick=time.monotonic()
  with(a.work/(label+'.stdout')).open('wb')as stdout,(a.work/(label+'.stderr')).open('wb')as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 def helper(label,name,*args):call(label,[sys.executable,'-B',D/name,*args])
 save()
 try:
  # Authenticate the required prior scientific reference before new model work.
  name='CI12_LINUX_O0_QUALIFIED_arch-mod12-O0_RAW.zip'if a.opt=='O0'else'CI12_LINUX_O2_RAW.zip';path='integration/architecture-modularity01/'+name;body=subprocess.check_output(['git','cat-file','blob','HEAD:'+path],cwd=R);expected=json.loads((D/'SOURCE_AND_RAW_CUSTODY12.json').read_text())['actual_binary_parts'][name];assert H(body)==expected['sha256'];reference=cache/name;reference.write_bytes(body);(a.work/'REFERENCE_CUSTODY13.json').write_text(json.dumps(dict(ref=j['head'],path=path,blob=subprocess.check_output(['git','rev-parse','HEAD:'+path],cwd=R,text=True).strip(),sha256=H(body),recipe='Exact retained API ZIP bytes; members macro12/arch-mod12-macro-OPT/macro-release06-evidence/public-run/day-NNNN/native.bin and native.bin-initial.bin, original APPLICATION and daily.jsonl. Reproducible reference cache excluded from new artifact; original bytes remain centrally in Git.'),indent=2)+'\n');del body
  helper('authenticated-normalized-input','prepare_normalized_case13.py','--output',cache/'input')
  call('normal-build',[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--build-only','--input',cache/'input/season.json','--output',bundle,'--kernel-opt',a.opt])
  helper('focused-real-contracts','focus_normalized13.py','--bundle',bundle,'--input',cache/'input/season.json','--work',out)
  helper('current-bounded-owners','preserve_bounded13.py','--bundle',bundle,'--input',cache/'input/crop1.json','--reference',cache/'input/strict-reference-input/native-input','--output',out/'bounded-current-preservation')
  helper('strict-original-optional-seam','preserve_original13.py','--normalized-bundle',bundle,'--input',cache/'input/original','--reference-zip',reference,'--output',out/'original-seam-preservation')
  helper('complete-normalized481','execute_full_normalized13.py','--bundle',bundle,'--prefix',out/'pilot-two-days','--cold-prefix',out/'pilot-cold-one-two','--source-controls',out/'source-controls/REPORT13.json','--work',out)
  for day in(63,116,231,366,428,480):helper('actual-normalized-owner-'+str(day),'probe_normalized13.py','--bundle',bundle,'--origin',out/'full481'/f'day-{day:04d}'/'native.bin','--day',day,'--output',out/('owner-day'+str(day)))
  helper('selected-external-colds','cold_normalized13.py','--bundle',bundle,'--prefix',out/'pilot-two-days','--work',out)
  helper('full-independent-source-native-mass','audit_normalized13.py','--bundle',bundle,'--prefix',out/'pilot-two-days','--work',out,'--reference-zip',reference,'--output',out/'AUDIT13.json')
  j['status']='ACTUAL_FULL_NORMALIZED_MACRO_SEASONS_ROLLBACK_COLD_PLATFORM_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],a.opt,flush=True)
if __name__=='__main__':main()
