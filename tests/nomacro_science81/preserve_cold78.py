"""Affected closed75 observation path: literal old78 objects/input/native frames."""
import argparse,json,os,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.build_interface81 import R,PIN,OBSERVER,scope

def main(output,opt):
 actor=scope();ar=RetainedArchive(PIN);prefix='local-'+opt+'/';old=json.loads(ar.read(prefix+'BUILD.json'))
 paths=list(old['source_sha256']);assert len(paths)==40
 source={p:H(b) for p,b in blobs(actor,paths).items()}
 assert all(source[p]==old['source_sha256'][p] for p in paths if p!=OBSERVER)
 assert output.is_dir() and not list(output.iterdir())
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==old['compiler_sha256']
 runtime={n:H((fc.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 report=dict(status='BUILDING_AFFECTED_COLD78_PRESERVATION',actual_source=actor,optimization=opt,source_sha256=source,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=old['flags'],retained_original78=PIN,reused_objects={},original_modules={},events=[],actual_compiles=0,actual_links=0,actual_model_processes=0,exact_original_native_images=[],exact_original_stdout=[],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for j,p in enumerate(paths):
  if p==OBSERVER:continue
  name=prefix+'object'+str(j)+'.o'
  if name not in ar.manifest['files']:
   events=[e for e in old['events'] if e['kind'].startswith('compile') and '-c' in e['command'] and e['command'][e['command'].index('-c')+1].replace('\\','/').endswith('/'+p)]
   assert len(events)==1 and events[0]['returncode']==0
   name=prefix+events[0]['command'][-1].replace('\\','/').split('/')[-1]
  b=ar.read(name);target=output/('object'+str(j)+'.o');target.write_bytes(b);objects.append(target);report['reused_objects'][p]=dict(member=name,sha256=H(b))
 for name in ar.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):
   b=ar.read(name);target=output/Path(name).name;target.write_bytes(b);report['original_modules'][target.name]=dict(member=name,sha256=H(b))
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,label,cwd):
  flush();start=time.monotonic()
  try:p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=120);out,err=p.stdout,p.stderr;event=dict(returncode=p.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=120)
  (output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err)
  event.update(kind=label,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err));report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
  flush();assert event['returncode']==0,event
 obj=output/'observer81.o';report['actual_compiles']=1;flags=old['flags'];run([fc,*flags,'-J'+str(output),'-I'+str(output),'-c',R/OBSERVER,'-o',obj],'compile_observer81',output)
 exe=output/'preserve78.exe';report['actual_links']=1;run([fc,*flags,*objects,obj,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 for scenario in ['frozen','mixed']:
  hot=output/(scenario+'-hot');hot.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'hot'],scenario+'_hot',hot)
  cold=output/(scenario+'-cold2');cold.mkdir();report['actual_model_processes']+=1;run([exe,scenario,'cold',hot/'step1-accepted.bin','2'],scenario+'_cold2',cold)
  for folder in [hot,cold]:
   for p in sorted(folder.glob('*.bin')):
    name=prefix+p.relative_to(output).as_posix();b=p.read_bytes();assert b==ar.read(name);report['exact_original_native_images'].append(dict(original_member=name,sha256=H(b),bytes=len(b)))
  for label in [scenario+'_hot',scenario+'_cold2']:
   name=prefix+label+'.stdout';b=(output/(label+'.stdout')).read_bytes();assert b==ar.read(name);report['exact_original_stdout'].append(dict(original_member=name,sha256=H(b),bytes=len(b)))
 assert len(report['exact_original_native_images'])==16 and len(report['exact_original_stdout'])==4 and len(report['reused_objects'])==39
 assert scope()==actor
 report['status']='AFFECTED_CLOSED75_COLD78_ORIGINAL_OUTPUT_AND_FULL_NATIVE_IMAGES_EXACT';flush()
 (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=PIN,exact_read_members=ar.read_rows),indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
