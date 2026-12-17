"""Actual unchanged normalized/strict and bounded source defaults with current seam."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01';H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--reuse-record',type=Path,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--reference-cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();a.reference_cache.mkdir(exist_ok=True);j=dict(status='RUNNING',events=[])
 def save():(a.output/'DEFAULTS14.json').write_text(json.dumps(j,indent=2)+'\n')
 def call(label,argv):
  tick=time.monotonic()
  with(a.output/(label+'.stdout')).open('wb')as so,(a.output/(label+'.stderr')).open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 save()
 try:
  name='CI12_LINUX_O0_QUALIFIED_arch-mod12-O0_RAW.zip'if a.opt=='O0'else'CI12_LINUX_O2_RAW.zip';path='integration/architecture-modularity01/'+name;ref='5b31ca689948cc5be3031ffbfa65a0e8104785c3';body=subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=R);expected=json.loads((D/'SOURCE_AND_RAW_CUSTODY12.json').read_bytes())['actual_binary_parts'][name];assert H(body)==expected['sha256'];reference=a.reference_cache/name
  if reference.exists():assert reference.read_bytes()==body
  else:reference.write_bytes(body)
  j['reference']=dict(retained_ref=ref,path=path,blob=subprocess.check_output(['git','rev-parse',ref+':'+path],cwd=R,text=True).strip(),sha256=H(body),recipe='Exact centrally retained original raw API ZIP bytes; registered reproducible cache.');save();del body
  bundle=a.output/'normalized-bundle';call('normal-current-default-build',[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--build-only','--input',a.input/'season.json','--output',bundle,'--kernel-opt',a.opt,'--reuse-record',a.reuse_record])
  call('bounded-defaults',[sys.executable,'-B',D/'preserve_bounded13.py','--bundle',bundle,'--input',a.input/'crop1.json','--reference',a.input/'strict-reference-input/native-input','--output',a.output/'bounded'])
  if os.name=='nt':
   strict=a.output/'strict';strict.mkdir()
   call('strict-normal-build',[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-water','--build-only','--input',a.input/'original','--output',strict/'bundle','--kernel-opt',a.opt,'--reuse-record',bundle/'native-build/BUILD.json'])
   call('strict-actual-two-days',[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-water','--build-bundle',strict/'bundle','--days','2','--output',strict/'two-days'])
   call('strict-own-platform-literal-readback',[sys.executable,'-B',D/'check_windows_original14.py','--opt',a.opt,'--run',strict/'two-days','--cache',a.reference_cache,'--output',a.output/'WINDOWS_ORIGINAL14.json'])
  else:call('strict-original-default',[sys.executable,'-B',D/'preserve_original13.py','--normalized-bundle',bundle,'--input',a.input/'original','--reference-zip',reference,'--output',a.output/'strict'])
  j['status']='ACTUAL_CURRENT_STRICT_ORIGINAL_AND_BOUNDED_DEFAULTS_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
