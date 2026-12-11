"""Selected actual34 material-bound joint transaction; exact old72 object reuse."""
import argparse,json,os,shutil,subprocess,sys,time,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'app/hybrid_water')]
from fortran_build import closure,MODULE
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science73.source_scope import check,BASE
from tests.nomacro_science73.prepare_material_input import PIN
def main(output,opt,preflight=False,native_cache=False):
 scope=check();actual=scope['actual_head']
 selection=json.loads((ROOT/'tests/nomacro_science73/SELECT_JOINT_V1.json').read_bytes())
 variants=selection['variants']
 if native_cache:
  native_selection=json.loads((ROOT/'tests/nomacro_science73/SELECT_NATIVE73.json').read_bytes())
  assert native_selection['stage']=='ACTUAL_NATIVE_EXECUTIONS_SELECTED'
  assert native_selection['hosts']==['ubuntu-latest','windows-latest'] and native_selection['optimizations']==['O0','O2']
  assert native_selection['actual_compiles_per_actor']==8 and native_selection['reused_exact_objects_per_actor']==36
  variants=native_selection['variants'];assert variants==['original']
 units,imports=closure('tests/nomacro_science73/original_profile_driver73.f90');paths=[p.relative_to(ROOT).as_posix() for p in units]
 assert paths==selection['actual_compile_closure'] and len(paths)==44
 source=blobs(actual,paths);models={p:H(v) for p,v in source.items()}
 if native_cache:
  assert models==native_selection['model_source_sha256']
  assert native_selection['material_input_sha256']==selection['material_input_sha256']
 if native_cache:
  from tests.nomacro_science73.native_cache import NativeCompilerArchive73
  archive=NativeCompilerArchive73(opt);pin=archive.pin;prefix=''
 else:
  archive=RetainedArchive(PIN);pin=PIN;prefix='science72-original-profile513-'+opt+('-v2' if opt=='O0' else '-v1')+'/compiled/'
 old=json.loads(archive.read(prefix+'BUILD.json'))
 owners={m.lower():p for p,body in source.items() for m in MODULE.findall(body.decode())}
 dependencies={p.relative_to(ROOT).as_posix():{owners[m] for m in imports[p] if m in owners} for p in units}
 changed={p for p in paths if old['model_source_sha256'].get(p)!=models[p]}
 while True:
  expanded=changed|{p for p,uses in dependencies.items() if uses&changed}
  if changed==expanded:break
  changed=expanded
 assert sorted(changed)==selection['actually_compiled_source_files'] and len(changed)==8
 output.mkdir(exist_ok=False)
 report=dict(status='PREFLIGHT_ONLY',actual_source=actual,scope=scope,optimization=opt,
  model_source_sha256=models,compiled_closure_files=44,actual_compilation_selected=sorted(changed),
  retained_compiler_custody=pin,events=[],reused_objects={},inputs={},completed_variants=[],
  host=dict(platform=sys.platform,machine=platform.machine()),
  whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 save()
 if preflight:print(json.dumps(dict(status='PREFLIGHT_ONLY',compiles=8,reusable_objects=36)));return
 compiler=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve() if native_cache else Path('C:/msys64/ucrt64/bin/gfortran.exe')
 assert H(compiler.read_bytes())==old['compiler_sha256']
 flags=[f for f in old['flags'] if not f.startswith(('-J','-I'))]+['-J'+str(output),'-I'+str(output)]
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 report.update(status='BUILDING',flags=flags,compiler_sha256=H(compiler.read_bytes()),
  adjacent_GNU_runtime_files={name:H((compiler.parent/name).read_bytes()) for name in ['libgfortran-5.dll','libquadmath-0.dll','libgcc_s_seh-1.dll','libwinpthread-1.dll'] if (compiler.parent/name).is_file()})
 modules={m.lower() for p,body in source.items() if p not in changed for m in MODULE.findall(body.decode())}
 for name in archive.manifest['files']:
  filename=Path(name).name
  if name.startswith(prefix) and filename.endswith(('.mod','.smod')) and filename.split('.')[0].split('@')[0] in modules:
   (output/filename).write_bytes(archive.read(name))
 def run(argv,kind,cwd,limit):
  save();start=time.monotonic()
  try:
   q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=limit)
   stdout,stderr=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:stdout,stderr=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=limit)
  (output/(kind+'.stdout')).write_bytes(stdout);(output/(kind+'.stderr')).write_bytes(stderr)
  event.update(kind=kind,command=list(map(str,argv)),working_directory=str(cwd),seconds=time.monotonic()-start,
   stdout_sha256=H(stdout),stderr_sha256=H(stderr),actual_execution_actor=actual)
  report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
  save();assert event['returncode']==0,event
 objects=[];old_paths=list(old['model_source_sha256'])
 for i,p in enumerate(paths):
  assert (ROOT/p).read_bytes().replace(b'\r\n',b'\n')==source[p]
  obj=output/(str(i)+'.o')
  if p in changed:run([compiler,*flags,'-c',ROOT/p,'-o',obj],'compile'+str(i),output,60)
  else:
   member=prefix+str(old_paths.index(p))+'.o';body=archive.read(member);obj.write_bytes(body)
   report['reused_objects'][p]=dict(sha256=H(body),retained_logical_member=member,original_source=old['actual_source']);save()
  objects.append(obj)
 exe=output/'original_profile73.exe';run([compiler,*flags,*objects,'-o',exe],'link',output,30)
 report['executable_sha256']=H(exe.read_bytes())
 material=git('show',actual+':integration/nomacro-science73/INPUTS/material-original34.bits')
 assert H(material)==selection['material_input_sha256'];matfile=output/'material.bits';matfile.write_bytes(material)
 matid=H(b'MATERIAL73\0'+material+json.dumps(models,sort_keys=True).encode())
 report.update(material_input_sha256=H(material),material_identity=matid)
 for variant in variants:
  ip='integration/nomacro-science72/INPUTS/profile513-'+variant+'.bits'
  body=git('show',BASE+':'+ip);pin=json.loads(git('show',BASE+':'+ip+'.json'));assert H(body)==pin['input_sha256']
  inp=output/(variant+'.bits');inp.write_bytes(body);report['inputs'][variant]=pin
  case=output/variant;case.mkdir();checkpoint=case/'checkpoint.bin'
  identity=[H(tag.encode()+b'\0'+body+b'\0'+material+b'\0'+json.dumps(models,sort_keys=True).encode()) for tag in ['JOINT73','THERMAL73','SOIL73']]
  for mode in ['hot','cold']:
   cwd=case/mode;cwd.mkdir()
   run([exe,mode,inp,checkpoint,*identity,case/'hot/accepted.bin','negative' if variant=='original' and mode=='hot' else 'none',matfile,matid],
    'model_'+variant+'_'+mode,cwd,selection['model_timeout_seconds'])
  assert (case/'hot/before.bin').read_bytes()==(case/'cold/before.bin').read_bytes()
  assert (case/'hot/accepted.bin').read_bytes()==(case/'cold/accepted.bin').read_bytes()==(case/'cold/terminal-cold.bin').read_bytes()
  report['completed_variants'].append(variant);save()
 (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=pin,exact_member_locators=archive.read_rows),indent=2)+'\n')
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 report.update(status='ACTUAL_MATERIAL73_JOINT_HOT_COLD_EXECUTED_INDEPENDENT_READ_PENDING',actual_compiles=8,actual_links=1,
  actual_model_processes=2*len(variants),reused_exact_objects=36,
  runtime_robustness_qualified=False,original_Windows71_SIGSEGV_still_unresolved=True)
 save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_model_processes','reused_exact_objects']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');p.add_argument('--native-original-cache',action='store_true')
 a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only,a.native_original_cache)
