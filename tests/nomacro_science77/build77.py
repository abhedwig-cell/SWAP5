"""Focused actual Reference/frozen SG63 fixture; reuse38 exact physical objects."""
import argparse,json,os,pathlib,subprocess,sys,time
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=pathlib.Path(__file__).resolve().parents[2]
BASE='7a26755233439af3bc630136be2907ee75902836'
NEW=['src/process/mod_frozen_bare_surface_energy77.f90','tests/nomacro_science77/bare_driver77.f90']
WARM=dict(data='3434aceafa6a0f8074fb66d5cfd2f6a8488ba25a',path='integration/nomacro-science75/RAW/SCIENCE75_LOCAL_INTERNAL_REFUSALS_AND_AFFECTED_WARM_PRESERVATION_V1.zip',sha256='6e7dcd73363e4143fa9c20806351a3bbc2a778df26c296ea0aadd40a5d399525')
COLD=dict(data='f1ddbb66e58bc59acb175aab21caea22cf42beee',path='integration/nomacro-science75/RAW/SCIENCE75_LOCAL_COLD_REFERENCE_PG62_WITH_ORIGINAL_FAILURES_V1.zip',sha256='490d219d645627b8fe2742d9e184f6763117e9ea8f00f02f872fce322e297b6e')
MODS=dict(data='885dd86f6f42cac2c102014b371d842f09444594',path='integration/nomacro-science73/RAW/SCIENCE73_FIRST_O0_JOINT45_PROCESS_CENSOR_V1.zip',sha256='d722fc51c3aaca08cf28435fbd82e619033137399a3e2daadcc3e83f4d6b16a2')
FIRST=dict(data='b8d326ce1a6a4ba0352b275cf5e3d2ab156f9ba4',path='integration/nomacro-science77/RAW/SCIENCE77_FIRST_O0_O2_INTEGRATED_RADIATION_FIXTURE_FAILURE_V1.zip',sha256='0465c9c9d968e79f3c2cab94342e5c5dfadeebbeb3930c69eb90c60d24039c6a')
def scope():
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 delta=git('diff','--name-only',BASE,actual).decode().splitlines();assert all(p.startswith(('tests/nomacro_science77/','integration/nomacro-science77/')) or p in [NEW[0],'.github/workflows/nomacro-science77.yml'] for p in delta),delta
 d=json.loads(git('show',actual+':tests/nomacro_science77/CONTEXT_DERIVATION_V1.json'));body=git('show',BASE+':'+d['original_path']).decode();assert H(body.encode())==d['original_sha256']
 for row in d['replacements']:
  assert body.count(row['old'])==row['count'];body=body.replace(row['old'],row['new'])
 assert body.encode()==git('show',actual+':'+NEW[0]) and H(body.encode())==d['new_sha256']
 f=json.loads(git('show',actual+':tests/nomacro_science77/FACTORY_DERIVATION_V1.json'));original=git('show',BASE+':tests/nomacro_science75/cold_driver75.f90').decode();factory=original[original.index(' allocate(coeff(24,n)'):original.index(' call create_frozen_water75(')]
 assert H(factory.encode())==f['literal_material_geometry_and_frozen_initial_factory_sha256'] and git('show',actual+':'+NEW[1]).decode().count(factory)==1
 assert H(git('show',actual+':'+NEW[1]))==f['new_fixture_sha256']
 return actual
def main(output,opt,preflight):
 actor=scope();sys.path.insert(0,str(R/'app/hybrid_water'));from fortran_build import closure
 units,_=closure(NEW[1]);paths=[p.relative_to(R).as_posix() for p in units];assert len(paths)==40
 models={p:H(b) for p,b in blobs(actor,paths).items()};selection=json.loads(git('show',actor+':tests/nomacro_science77/SELECT_LOCAL_V1.json'));assert selection['source_sha256']==models
 assert opt in ['O0','O2'];warm=RetainedArchive(WARM);prefix='warm-observer-preservation-'+opt+'/';old=json.loads(warm.read(prefix+'BUILD.json'))
 compiler=pathlib.Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 flags=old['flags'];assert flags==['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
 object_rows={p:(j,row) for j,(p,row) in enumerate(old['reused_objects'].items())}
 for p in paths:
  if p not in NEW:assert p in object_rows and models[p]==old['source_sha256'][p]
 first=RetainedArchive(FIRST);fp='first-'+opt+'/';fb=json.loads(first.read(fp+'BUILD.json'))
 assert fb['actual_source']=='2000208a5e6b160f72d98361b5d17747a98098de' and fb['compiler_sha256']==old['compiler_sha256'] and fb['flags']==flags
 assert all(models[p]==sha for p,sha in fb['source_sha256'].items() if p!=NEW[1])
 assert first.read('actual-first-physical-closure/'+NEW[0])==git('show',actor+':'+NEW[0])
 assert fb['events'][0]['kind']=='compile0' and fb['events'][0]['returncode']==0
 if preflight:print(json.dumps(dict(status='EXACT77_PROSPECTIVE_40_UNIT_CLOSURE_PASS',actual_source=actor,new_compiles=1,reused_physical_objects=38,reused_identical_first_context_objects=1,source_sha256=models,model_executions=0)));return
 assert not output.exists();output.mkdir()
 report=dict(status='BUILDING',actual_source=actor,optimization=opt,source_sha256=models,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,flags=flags,retained_physical_provider=WARM,retained_module_providers=[],original_modules={},events=[],reused_objects={},actual_compiles=0,actual_links=0,actual_model_processes=0,committed_intervals=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 objects=[]
 for j,p in enumerate(paths):
  if p in NEW:continue
  index,row=object_rows[p];name=prefix+'object'+str(index)+'.o';b=warm.read(name);assert H(b)==row['sha256']
  target=output/('object'+str(j)+'.o');target.write_bytes(b);objects.append(target)
  report['reused_objects'][p]=dict(member=name,sha256=H(b),retained_provider=WARM)
 if opt=='O0':modpin=MODS;mp='first-O0-build/'
 else:modpin=dict(data='276a8e54fabe1e215e3b8029bb6ef7e6010bcf81',path='integration/nomacro-science73/RAW/SCIENCE73_FIRST_O2_JOINT45_PROCESS_CENSOR_V1.zip',sha256='968f7659634c9aa153990985bfaa8b32fb3b47cc009edb47a7e6ee563a93f3ac');mp='first-O2-build/'
 for pin,base in [(modpin,mp),(COLD,'cold-O0-v3/' if opt=='O0' else 'cold-O2-v1/')]:
  ar=RetainedArchive(pin);report['retained_module_providers'].append(dict(pin=pin,prefix=base));b=json.loads(ar.read(base+'BUILD.json'));assert b['compiler_sha256']==old['compiler_sha256']
  for name in ar.manifest['files']:
   if name.startswith(base) and name.endswith(('.mod','.smod')):
    body=ar.read(name);leaf=pathlib.PurePosixPath(name).name;(output/leaf).write_bytes(body);report['original_modules'][leaf]=dict(member=name,sha256=H(body),retained_provider=pin)
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(command,label,cwd,timeout=90):
  start=time.monotonic();q=subprocess.run(list(map(str,command)),cwd=cwd,env=env,capture_output=True,timeout=timeout)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
  event=dict(kind=label,command=list(map(str,command)),returncode=q.returncode,seconds=time.monotonic()-start,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr));report['events'].append(event)
  report['committed_intervals']=sum(len(list(d.glob('step*-accepted.bin'))) for d in output.iterdir() if d.is_dir())
  if q.returncode:report['status']='ACTUAL77_PRODUCER_FAILURE_PRESERVED_NOT_QUALIFIED'
  flush()
  assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace')[-2500:])
 reused=first.read(fp+'new0.o');obj=output/'first-context77.o';obj.write_bytes(reused);objects.append(obj)
 report['reused_objects'][NEW[0]]=dict(member=fp+'new0.o',sha256=H(reused),retained_provider=FIRST,original_compile_source=fb['actual_source'],original_refused_atmosphere_fixture_not_promoted=True)
 mod='mod_frozen_bare_surface_energy77.mod';body=first.read(fp+mod);(output/mod).write_bytes(body)
 report['original_modules'][mod]=dict(member=fp+mod,sha256=H(body),retained_provider=FIRST)
 for j,p in enumerate(NEW):
  if j==0:continue
  obj=output/('new'+str(j)+'.o');report['actual_compiles']+=1;flush();run([compiler,*flags,'-J'+str(output),'-I'+str(output),'-c',R/p,'-o',obj],'compile'+str(j),output);objects.append(obj)
 exe=output/'bare77.exe';report['actual_links']=1;flush();run([compiler,*flags,*objects,'-o',exe],'link',output);report['executable_sha256']=H(exe.read_bytes())
 for scenario in ['frozen','mixed']:
  hot=output/(scenario+'-hot');hot.mkdir();report['actual_model_processes']+=1;flush();run([exe,scenario,'hot'],scenario+'_hot',hot)
  cold=output/(scenario+'-cold2');cold.mkdir();report['actual_model_processes']+=1;flush();run([exe,scenario,'cold',hot/'step1-accepted.bin','2'],scenario+'_cold2',cold)
  for kind in ['before','accepted']:assert (cold/('step2-'+kind+'.bin')).read_bytes()==(hot/('step2-'+kind+'.bin')).read_bytes()
 report['status']='ACTUAL77_COLD_BARE_REFERENCE_SG63_EXECUTED_INDEPENDENT_READ_PENDING';flush();print(json.dumps({k:v for k,v in report.items() if k not in ['source_sha256','events','reused_objects','original_modules']}))
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
