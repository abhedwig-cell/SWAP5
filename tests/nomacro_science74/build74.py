"""Focused verification driver; actual43 product objects reused unchanged."""
import argparse,json,os,pathlib,subprocess,time,shutil
R=pathlib.Path(__file__).resolve().parents[2]
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
BASE='8ae31922bb0c7c8ac2b2e1b7fb23a186a3829934'
PINS={
 'O0':dict(data='885dd86f6f42cac2c102014b371d842f09444594',path='integration/nomacro-science73/RAW/SCIENCE73_FIRST_O0_JOINT45_PROCESS_CENSOR_V1.zip',sha256='d722fc51c3aaca08cf28435fbd82e619033137399a3e2daadcc3e83f4d6b16a2'),
 'O2':dict(data='276a8e54fabe1e215e3b8029bb6ef7e6010bcf81',path='integration/nomacro-science73/RAW/SCIENCE73_FIRST_O2_JOINT45_PROCESS_CENSOR_V1.zip',sha256='968f7659634c9aa153990985bfaa8b32fb3b47cc009edb47a7e6ee563a93f3ac')}
def scope():
 a=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 subprocess.run(['git','merge-base','--is-ancestor',BASE,a],cwd=R,check=True)
 delta=git('diff','--name-only',BASE,a).decode().splitlines();assert delta and all(p in ['.github/workflows/nomacro-science74.yml','.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'] or p.startswith(('tests/nomacro_science74/','integration/nomacro-science74/')) for p in delta),delta
 return a
def main(output,opt,preflight,native=False):
 actual=scope()
 if native:
  from tests.nomacro_science74.native_cache74 import OriginalNative73Cache
  ar=OriginalNative73Cache(opt);prefix=''
 else:ar=RetainedArchive(PINS[opt]);prefix='first-'+opt+'-build/'
 old=json.loads(ar.read(prefix+'BUILD.json'));assert old['status']==('ACTUAL_MATERIAL73_JOINT_HOT_COLD_EXECUTED_INDEPENDENT_READ_PENDING' if native else 'FAILED_OR_CENSORED_model_original_hot')
 oldpaths=list(old['model_source_sha256']);assert len(oldpaths)==44
 driver='tests/nomacro_science74/multistep_material_driver74.f90'
 assert oldpaths[-1]=='tests/nomacro_science73/original_profile_driver73.f90'
 product=oldpaths[:-1];assert len(product)==43
 if native:
  selected=json.loads(git('show',actual+':tests/nomacro_science74/SELECT_NATIVE74.json'))
  assert selected['stage']=='ACTUAL_NATIVE_EXECUTIONS_SELECTED' and selected['steps']==3
  assert {p:H(v) for p,v in blobs(actual,product+[driver]).items()}==selected['model_source_sha256']
 import sys;sys.path.insert(0,str(R/'app/hybrid_water'))
 from fortran_build import closure
 units,imports=closure(driver);assert [p.relative_to(R).as_posix() for p in units]==product+[driver]
 assert {p:H(v) for p,v in blobs(actual,product).items()}=={p:old['model_source_sha256'][p] for p in product}
 assert {p:H(v) for p,v in blobs(BASE,product).items()}=={p:old['model_source_sha256'][p] for p in product}
 compiler=pathlib.Path(shutil.which('gfortran')).resolve() if native else pathlib.Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in ['libgfortran-5.dll','libquadmath-0.dll','libgcc_s_seh-1.dll','libwinpthread-1.dll','libgomp-1.dll'] if (compiler.parent/n).is_file()}
 assert all(runtime[n]==v for n,v in old['adjacent_GNU_runtime_files'].items())
 assert not output.exists();output.mkdir()
 flags=[f for f in old['flags'] if not f.startswith(('-J','-I'))]+['-J'+str(output),'-I'+str(output)]
 report=dict(status='PREFLIGHT_ONLY' if preflight else 'BUILDING',actual_source=actual,optimization=opt,provider=ar.pin,provider_prefix=prefix,provider_source=old['actual_source'],production_sources={p:old['model_source_sha256'][p] for p in product},driver_sha256=H(git('show',actual+':'+driver)),compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,actual_compiles=0,actual_links=0,actual_model_processes=0,events=[],reused_objects={},whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 save()
 if preflight:print(json.dumps(dict(status='PREFLIGHT_ONLY',production_objects_reusable=43,driver_compiles_selected=1)));return
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,kind,cwd,limit):
  save();start=time.monotonic()
  try:q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=limit);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=limit)
  (output/(kind+'.stdout')).write_bytes(out);(output/(kind+'.stderr')).write_bytes(err)
  event.update(kind=kind,command=list(map(str,argv)),working_directory=str(cwd),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err),actual_source=actual);report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
  save();assert event['returncode']==0,event
 objects=[]
 for j,p in enumerate(product):
  name=prefix+str(j)+'.o';b=ar.read(name);obj=output/(str(j)+'.o');obj.write_bytes(b);objects.append(obj)
  report['reused_objects'][p]=dict(member=name,sha256=H(b))
 for name in ar.manifest['files']:
  if name.startswith(prefix) and pathlib.PurePosixPath(name).name.endswith(('.mod','.smod')):(output/pathlib.PurePosixPath(name).name).write_bytes(ar.read(name))
 body=git('show',actual+':'+driver);assert (R/driver).read_bytes().replace(b'\r\n',b'\n')==body
 obj=output/'driver74.o';run([compiler,*flags,'-c',R/driver,'-o',obj],'compile_driver',output,60);report['actual_compiles']=1
 exe=output/'multistep74.exe';run([compiler,*flags,*objects,obj,'-o',exe],'link',output,30);report['actual_links']=1;report['executable_sha256']=H(exe.read_bytes())
 input73=git('show',BASE+':integration/nomacro-science72/INPUTS/profile513-original.bits');inp=output/'original.bits';inp.write_bytes(input73)
 material=git('show',BASE+':integration/nomacro-science73/INPUTS/material-original34.bits');mat=output/'material.bits';mat.write_bytes(material)
 report.update(input_sha256=H(input73),material_sha256=H(material),material_identity=old['material_identity'],context_identities=old['events'][-1]['command'][4:7])
 # Opaque labels from the same immutable original constructor; never a source attestation.
 ids=report['context_identities'];assert len(ids)==3 and all(len(v)==64 for v in ids)
 hot=output/'hot';hot.mkdir();checkpoint=output/'checkpoint.bin'
 run([exe,'hot',inp,checkpoint,*ids,hot,'negative',mat,old['material_identity'],3,1],'hot_three_steps',hot,300);report['actual_model_processes']+=1
 for step in range(1,4):
  cold=output/('cold_step'+str(step));cold.mkdir();start=checkpoint if step==1 else hot/('step'+str(step-1)+'-accepted.bin')
  run([exe,'cold',inp,start,*ids,hot,'none',mat,old['material_identity'],1,step],'cold_step'+str(step),cold,120);report['actual_model_processes']+=1
  assert (hot/('step'+str(step)+'-before.bin')).read_bytes()==(cold/('step'+str(step)+'-before.bin')).read_bytes()
  assert (hot/('step'+str(step)+'-accepted.bin')).read_bytes()==(cold/('step'+str(step)+'-accepted.bin')).read_bytes()==(cold/('step'+str(step)+'-terminal-cold.bin')).read_bytes()
 (output/'COMPILER_PROVIDER_CUSTODY.json').write_text(json.dumps(dict(pin=ar.pin,exact_member_locators=ar.read_rows),indent=2)+'\n')
 assert actual==scope();report['status']='MULTISTEP74_EXECUTED_INDEPENDENT_READ_PENDING';save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_model_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');p.add_argument('--native-original-cache',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only,a.native_original_cache)
