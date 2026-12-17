"""Complete only a verified existing compiler prefix; never qualify failed physics."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from fortran_build import closure,MODULE
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);a=p.parse_args();root=a.build.resolve();f=root/'BUILD.json';raw=f.read_bytes();d=json.loads(raw);assert not d['build_complete'];assert root.is_relative_to(Path.home()/'SWAP5-work')
 index=1
 while (root/('BUILD_FAILED_BEFORE_RECOVERY14_'+str(index)+'.json')).exists():index+=1
 backup=root/('BUILD_FAILED_BEFORE_RECOVERY14_'+str(index)+'.json');backup.write_bytes(raw)
 paths,imports=closure('app/hybrid_water/macro_biology14.f90');assert[d['source']for d in d['compile']]==[p.relative_to(R).as_posix()for p in paths]
 fc=Path(d['compiler']);assert H(fc.read_bytes())==d['compiler_sha256'];head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'};changed=set();objects=[];events=[]
 for i,path in enumerate(paths):
  row=d['compile'][i];digest=H(path.read_bytes());old=row.get('object_sha256');obj=Path(row['object']);eligible=old and obj.is_file()and H(obj.read_bytes())==old and row['source_sha256']==digest and not imports[path]&changed
  if not eligible:
   limit=60 if path.stem in ('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20;cmd=[str(fc),*d['flags'],'-c',str(path),'-o',str(obj)];tick=time.monotonic();q=subprocess.run(cmd,cwd=root,env=env,capture_output=True,timeout=limit);c=dict(argv=cmd,returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-tick,limit_seconds=limit,censored=False);row.update(source_sha256=digest,command=c,actual_recovery_source=head);f.write_text(json.dumps(d,indent=2)+'\n');assert q.returncode==0 and c['seconds']<=limit,c;row['object_sha256']=H(obj.read_bytes());changed.update(n.lower()for n in MODULE.findall(path.read_text()));events.append(row['source'])
  objects.append(obj)
 exe=root/('macro_biology14.exe'if os.name=='nt'else'macro_biology14');rsp=root/'link-recovered14.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*d['flags'],*objects,'-o',exe]));tick=time.monotonic();q=subprocess.run([str(fc),'@'+str(rsp)],cwd=root,env=env,capture_output=True,timeout=20);d['link']=dict(argv=[str(fc),'@'+str(rsp)],returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),seconds=time.monotonic()-tick,limit_seconds=20,censored=False);f.write_text(json.dumps(d,indent=2)+'\n');assert q.returncode==0 and d['link']['seconds']<=20,d['link'];d.update(build_complete=True,executable=str(exe),executable_sha256=H(exe.read_bytes()),compiler_prefix_recovery14=dict(original_failed_record=backup.name,original_failed_sha256=H(raw),actual_source=head,recompiled_sources=events,all_other_source_object_bytes_verified=True,no_model_execution=True));f.write_text(json.dumps(d,indent=2)+'\n');print('Verified compiler prefix completed; recompiled',events)
if __name__=='__main__':main()
