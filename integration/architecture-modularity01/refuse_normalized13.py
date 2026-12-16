"""Actual normalized seasonal checkpoint refusals; unchanged eight corruption classes."""
import argparse,hashlib,json,os,struct,subprocess,sys,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(a.checkpoint)as z:native=z.read('native.bin');original=json.loads(z.read('record.json'))
cases=[]
for name in('binding','day','history-total','missing-history','native-crc','crc-correct-false-water','component-history','nonfinite-history'):
 record=json.loads(json.dumps(original));body=native
 if name=='binding':record['binding']='0'*64
 if name=='day':record['day']+=1
 if name=='history-total':record['total_in_cm']+=.1
 if name=='missing-history':record['rows'].pop(0)
 if name=='component-history':record['rows'][0]['components_cm'][2]+=.1
 if name=='nonfinite-history':record['rows'][0]['in_cm']=float('nan')
 if name=='native-crc':body=body[:-1]+bytes([body[-1]^1]);record['native_sha256']=H(body)
 if name=='crc-correct-false-water':
  b=bytearray(body);pond=struct.unpack_from('<d',b,24*8)[0];struct.pack_into('<d',b,24*8,pond+1.0);struct.pack_into('<I',b,len(b)-4,zlib.crc32(b[:-4]));body=bytes(b);record['native_sha256']=H(body);record['rows'][-1]['native_sha256']=H(body)
 path=a.output/(name+'.zip')
 with zipfile.ZipFile(path,'x')as z:z.writestr('native.bin',body);z.writestr('record.json',json.dumps(record))
 out=a.output/(name+'-output');argv=[sys.executable,'-B',str(ROOT/'tools/solute/run_water.py'),'--macro-v5-crop-phase','--full-seasons','--build-bundle',str(a.bundle),'--restart',str(path),'--days','3','--output',str(out)]
 q=subprocess.run(argv,cwd=ROOT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','GIT_NO_LAZY_FETCH':'1'},capture_output=True,timeout=20)
 if q.returncode==0 or out.exists():raise AssertionError((name,q.returncode,q.stderr.decode(errors='replace')))
 cases.append(dict(name=name,returncode=q.returncode,output_published=False,native_calls=0,native_calls_basis='Actual public source creates output before its first worker Popen; refused invocation published no output directory.',stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),capsule_sha256=H(path.read_bytes())))
report=dict(status='PUBLIC_NATIVE_AND_CUMULATIVE_HISTORY_PREFLIGHT_REFUSALS_PASS',original_checkpoint_sha256=H(a.checkpoint.read_bytes()),cases=cases,model_replays=0,physics_changes=False)
(a.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(status=report['status'],refusals=len(cases),native_calls=0)))
