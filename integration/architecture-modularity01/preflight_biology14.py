"""Public malformed sources/history and complete native decoder refusal controls."""
import argparse,hashlib,json,os,shutil,struct,subprocess,sys,traceback,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_biology14 import verify_bundle
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--origin',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();meta,_=verify_bundle(a.bundle);mode='wofost'if meta['project']['mode']==1 else'tsum';copy=a.output/'bundle';copy.mkdir();shutil.copytree(a.bundle/'source',copy/'source');shutil.copytree(a.bundle/'input',copy/'input');(copy/'native-build').mkdir();exe=Path(meta['build']['executable']).name;shutil.copyfile(a.bundle/'native-build'/exe,copy/'native-build'/exe);shutil.copyfile(a.bundle/'APPLICATION.json',copy/'APPLICATION.json');verify_bundle(copy)
 with zipfile.ZipFile(a.origin)as z:original={n:z.read(n)for n in z.namelist()}
 origin_record=json.loads(original['record.json']);assert origin_record['binding']==meta['binding'],'Positive source capsule must belong to this exact verified build'
 from biology_native14 import read_biology
 from native_inventory import read_native
 read_biology(original['biology.bin'],meta,1,origin_record['rows'][-1]['biology']);state=read_native(original['native.bin'],(a.bundle/'input/native-input/material.bin').read_bytes());assert state['clock']==1 and state['sha256']==origin_record['native_sha256']
 j=dict(status='RUNNING',binding=meta['binding'],positive_verified_bundle=True,cases=[])
 def save():(a.output/'PREFLIGHT14.json').write_text(json.dumps(j,indent=2)+'\n')
 def refusal(label,bundle,capsule):
  out=a.output/label;argv=[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--macro-biology',mode,'--build-bundle',bundle,'--restart',capsule,'--days','2','--output',out];q=subprocess.run(list(map(str,argv)),cwd=R,capture_output=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'});(a.output/(label+'.stdout')).write_bytes(q.stdout);(a.output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode!=0,(label,q.returncode)
  assert not out.exists(),label;actual_native=0
  j['cases'].append(dict(label=label,returncode=q.returncode,output_not_created=not out.exists(),actual_native_executions=actual_native,actual_hydraulic_solver_work=0,stderr_sha256=H(q.stderr)));save()
 save()
 try:
  for label,path in [('source-hash',copy/'source'/meta['manifest_name']),('biology-packet',copy/'input/native-input/biology14.bin'),('calendar-packet',copy/'input/native-input/project-calendar.bin')]:
   raw=path.read_bytes();path.write_bytes(raw+b'!');refusal(label,copy,a.origin);path.write_bytes(raw);verify_bundle(copy)
  for label in('wrong-binding','biology-clock-rehashed','truncated-biology-rehashed','wrong-activity-rehashed','future-crop-rehashed','crop-history','stock-history','native-hash'):
   members=dict(original);record=json.loads(members['record.json'])
   if label=='wrong-binding':record['binding']='0'*64
   elif label=='native-hash':record['native_sha256']='0'*64
   elif label=='crop-history':record['rows'][-1]['biology']['tsum']+=1.
   elif label=='stock-history':record['rows'][-1]['stocks_end_cm'][0]+=.01
   else:
    raw=bytearray(members['biology.bin'])
    if label=='biology-clock-rehashed':struct.pack_into('<d',raw,40,2.)
    elif label=='wrong-activity-rehashed':struct.pack_into('<q',raw,32,0);record['rows'][-1]['biology']['active']=False
    elif label=='future-crop-rehashed':
     struct.pack_into('<q',raw,24,2);record['rows'][-1]['biology']['crop']=2
     if mode=='wofost':struct.pack_into('<q',raw,48,14002)
    else:raw=raw[:-17]
    members['biology.bin']=bytes(raw);record['biology_sha256']=record['rows'][-1]['biology_sha256']=H(raw)
   members['record.json']=json.dumps(record).encode();capsule=a.output/(label+'.zip')
   with zipfile.ZipFile(capsule,'x',zipfile.ZIP_DEFLATED)as z:
    for name,raw in members.items():z.writestr(name,raw)
   refusal(label,copy,capsule)
  path=copy/'APPLICATION.json';original_application=path.read_bytes();altered=json.loads(original_application);altered['build']['compile']=[];path.write_text(json.dumps(altered));refusal('truncated-compiler-receipt',copy,a.origin);path.write_bytes(original_application)
  for label,message in [('rehashed-empty-compiler-closure','Incomplete coherent compiler closure'),('rehashed-stale-import','Compiler consumed a different module interface'),('rehashed-legacy-cache','Complete coherent biology compiler receipt required')]:
   altered=json.loads(original_application)
   if label=='rehashed-empty-compiler-closure':altered['build']['compile']=[]
   elif label=='rehashed-legacy-cache':altered['build']['coherent_module_cache14']=False
   else:
    row=next(row for row in altered['build']['compile']if row['module_inputs14']);name=next(iter(row['module_inputs14']));row['module_inputs14'][name]['sha256']='0'*64
   altered['build_receipt_sha256']=H(json.dumps(altered['build'],sort_keys=True,allow_nan=False).encode())
   altered['binding']=H(json.dumps(dict(project=altered['project'],sources=altered['sources'],executable=altered['build']['executable_sha256'],host=altered['host_sources'],build_receipt=altered['build_receipt_sha256']),sort_keys=True).encode())
   path.write_text(json.dumps(altered));refusal(label,copy,a.origin);assert message in(a.output/(label+'.stderr')).read_text();path.write_bytes(original_application)
  j.update(status='ACTUAL_PUBLIC_SOURCE_PACKET_JOINT_HISTORY_PREFLIGHT_REFUSALS_PASS',actual_native_executions=0,actual_hydraulic_solver_work=0,scope='All malformed inputs refuse before output creation and native execution, including rehashed transaction truncation, impossible activity/future occurrence and truncated compiler provenance. Earlier failed controls remain retained; complete framing and semantic phase validation precede publication.')
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
