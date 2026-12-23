"""Current real finite-canopy B1 callback: literal, observer, internal restore."""
import argparse,json,os,pathlib,shutil,subprocess,sys,time,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import RetainedArchive,H
from app.soil_energy24.original_project import SOURCE_PATHS
from app.soil_energy24.render_original import adapter,surface
from app.soil_energy24.render_interception import source as meteo_source
from app.soil_energy107.bridge_source import render as selected_bridge
from app.soil_energy105.private_source import render as private_source
from tests.nomacro_science107.driver_source import render as driver

PIN=dict(data='2dfd49cc885d43fa67a65bafbfa16a17d2dcd148',path='integration/nomacro-science105/RAW/SCIENCE105_LOCAL_PRIVATE_B1_ROLLBACK_LITERAL_WITNESSES_FULL_DECLARED_ENERGY_AND_COLD_V1.zip',sha256='f592da963cefe0b689bdfe25cf65a0f958f49b50149e4640dab841c6f0fc9596',bytes=21636116)
PUBLIC=['DIRECT_CONTROL_STATE.bin','DIRECT_CANOPY_HEAT.bin','CONTROL_VALUES.txt','REFUSAL_PHYSICAL_BEFORE.bin','REFUSAL_PHYSICAL_AFTER.bin','REFUSAL_INPUT_BEFORE.bin','REFUSAL_INPUT_AFTER.bin','UNWRAPPED_ORIGINAL_MUTATED.bin','RETRY_STATE.bin','RETRY_CANOPY_HEAT.bin','CANOPY_REFUSAL_BEFORE.bin','CANOPY_REFUSAL_AFTER.bin','REFUSAL.txt','energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt']

def run(provider,b1,out,opt):
 assert out.is_dir() and not any(out.iterdir());actor=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 start=time.monotonic();fc=pathlib.Path(shutil.which('gfortran')).resolve();legacy=provider/'build/swap-obj';tt=provider/'build/ttutil-obj';prepared=json.loads((provider/'PREPARED.json').read_bytes());assert H(fc.read_bytes())==prepared['toolchain']['gfortran']['sha256']
 archive=RetainedArchive(PIN);reused={}
 for name in ['private_b1_temperature.f90','private_b1_temperature.o','mod_soiltemperature.mod']:
  raw=(b1/name).read_bytes();matches=[n for n in archive.manifest['files'] if n.endswith('/'+name) and archive.read(n)==raw];assert matches,('Unaccepted reused B1 bytes',name)
  reused[name]=dict(custody=PIN,logical=matches[0],bytes=len(raw),sha256=H(raw))
 assert (b1/'private_b1_temperature.f90').read_bytes()==private_source()[0]
 assert surface()[0]==(R/'app/soil_energy24/original_surface.f90').read_bytes().replace(b'\r\n',b'\n')
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];report=dict(status='BEFORE_CURRENT_CANOPY_CALLBACK107',actual_source=actor,optimization=opt,compiler_sha256=H(fc.read_bytes()),reused_exact_accepted105_B1=reused,commands=[],compile_calls=0,link_calls=0,thermal_driver_processes=0,original_legacy_compiles=0,hydrological_model_processes=0,original_periods_reexecuted=0,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',contexts={})
 def save():(out/'CALLBACK107.json').write_text(json.dumps(report,indent=2)+'\n')
 def execute(argv,cwd,label,kind,env=None):
  event=dict(argv=list(map(str,argv)),cwd=str(cwd),kind=kind,status='BEFORE_CHILD');report['commands'].append(event);report[kind]+=1;save();t=time.monotonic();q=subprocess.run(event['argv'],cwd=cwd,env=env,capture_output=True,timeout=60)
  for field in ['stdout','stderr']:
   raw=getattr(q,field);p=cwd/(label+'.'+field);p.write_bytes(raw);event[field]=dict(path=p.relative_to(out).as_posix(),bytes=len(raw),sha256=H(raw))
  event.update(status='CHILD_RETURNED',returncode=q.returncode,wall_seconds=time.monotonic()-t);save()
  if q.returncode:raise RuntimeError(label+': '+q.stdout.decode(errors='replace')[-1000:]+'\n'+q.stderr.decode(errors='replace')[-2400:])
  return q
 save()
 try:
  modern=out/'modern';literal=out/'literal';fixed=out/'fixed';caller=out/'caller'
  for p in [modern,literal,fixed,caller]:p.mkdir()
  for path in SOURCE_PATHS:
   execute([fc,*flags,'-I',modern,'-I',legacy,'-I',tt,'-J',modern,'-c',R/path,'-o',modern/(pathlib.Path(path).stem+'.o')],modern,pathlib.Path(path).stem,'compile_calls')
  m,mi=meteo_source();p=modern/'MOD_meteo.f90';p.write_bytes(m);execute([fc,*flags,'-I',modern,'-I',legacy,'-I',tt,'-J',modern,'-c',p,'-o',modern/'MOD_meteo.o'],modern,'meteo','compile_calls')
  a,ai=adapter();b,bi=selected_bridge();probe,di=driver();report.update(adapter_inverse=ai,selected_bridge_inverse=bi,driver_inverse=di,interception_routing_inverse=mi,current_source_hashes={p:H((R/p).read_bytes()) for p in SOURCE_PATHS})
  for folder,raw,modules in [(literal,a,legacy),(fixed,b,b1)]:
   p=folder/'energy24_temperature.f90';p.write_bytes(raw);execute([fc,*flags,'-I',modules,'-I',modern,'-I',legacy,'-I',tt,'-J',folder,'-c',p,'-o',folder/'energy24_temperature.o'],folder,'bridge','compile_calls')
  p=caller/'driver.f90';p.write_bytes(probe)
  for name,defs,modules in [('old',[],legacy),('private',['-DPRIVATE105'],b1)]:
   execute([fc,*flags,'-cpp',*defs,'-I',modules,'-I',modern,'-I',literal,'-I',legacy,'-I',tt,'-J',caller,'-c',p,'-o',caller/(name+'.o')],caller,'caller-'+name,'compile_calls')
  original=sorted(legacy.glob('*.o'));nm=fc.with_name('nm.exe' if os.name=='nt' else 'nm');q=subprocess.run([nm,'-A','--defined-only',*map(str,original)],capture_output=True,check=True,timeout=30);(out/'PROVIDER_SYMBOLS107.txt').write_bytes(q.stdout)
  import re
  mains={line.rsplit(':',1)[0] for line in q.stdout.decode(errors='replace').splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1
  original=[p for p in original if str(p) not in mains and p.name not in ['temperature.o','meteo.o','MOD_meteo.o']]
  report['unchanged_provider_objects']={p.name:H(p.read_bytes()) for p in original};report['literal_provider_B1_sha256']=H((legacy/'temperature.o').read_bytes())
  common=[modern/(pathlib.Path(p).stem+'.o') for p in SOURCE_PATHS]+[modern/'MOD_meteo.o']
  cfg=out/'forcing.dat';cfg.write_text('ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1\n0\n15 12 10 8 7 9\n15 8\n0 80\n18\n')
  env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY24='1',SWAP5_ENERGY17='0',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(cfg),OMP_NUM_THREADS='1',OMP_DYNAMIC='false')
  labels=['refuse-root-scalar','refuse-leaf-range','refuse-interception-ownership']
  for name,main,thermal,bridge in [('literal-original','old',legacy/'temperature.o',literal),('old-compiled-observer','old',b1/'private_b1_temperature.o',literal),('private-observed','private',b1/'private_b1_temperature.o',literal),('private-corrected','private',b1/'private_b1_temperature.o',fixed)]:
   folder=out/name;folder.mkdir();exe=folder/('callback.exe' if os.name=='nt' else 'callback');execute([fc,*flags,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-Wl,--wrap=__mod_integral_MOD_integral',caller/(main+'.o'),bridge/'energy24_temperature.o',thermal,*common,*original,tt/'libttutil.a','-o',exe],folder,'link','link_calls')
   for label in labels:
    d=folder/label;d.mkdir();execute([exe,'checked','1','1',label,'1'],d,'run','thermal_driver_processes',env)
  for label in labels:
   base=out/'literal-original'/label;checks={}
   for name in ['old-compiled-observer','private-observed','private-corrected']:
    checks[name]={}
    for file in PUBLIC:
     raw=(base/file).read_bytes();assert (out/name/label/file).read_bytes()==raw,(name,label,file);checks[name][file]=H(raw)
   def read(name,file):return (out/name/label/file).read_bytes()
   before=read('private-observed','PRIVATE_BEFORE.bin');after=read('private-observed','PRIVATE_AFTER_REFUSAL.bin');assert before!=after
   assert read('private-observed','PRIVATE_DIRECT.bin')==read('private-observed','PRIVATE_RETRY.bin')
   fb=read('private-corrected','PRIVATE_BEFORE.bin');fa=read('private-corrected','PRIVATE_AFTER_REFUSAL.bin');assert fb==fa
   assert read('private-corrected','PRIVATE_DIRECT.bin')==read('private-corrected','PRIVATE_RETRY.bin')
   report['contexts'][label]=dict(public_results_inputs_traces_exact_to_literal=checks,actual_original_private_payload_changed_bytes=sum(a!=b for a,b in zip(before[104:],after[104:])),original_private_direct_retry_exact=True,corrected_complete_snapshot_bytes=len(fb),corrected_payload_bytes=len(fb)-104,corrected_refusal_changed_bytes=0,corrected_private_direct_retry_exact=True,corrupt_and_foreign_import_controls=2,no_external_restore_between_managed_refusal_and_retry=True);save()
  assert report['compile_calls']==24 and report['link_calls']==4 and report['thermal_driver_processes']==12
  report.update(status='CURRENT_FINITE_CANOPY_CALLBACK107_LITERAL_PRIVATE_WITNESS_AND_INTERNAL_RESTORE_PASS',qualified_scope='Current native host/compiler, modern '+opt+', exact accepted105 legacy numeric B1 O2: one reachable warm prefix, two late leaf and one interception-ownership managed refusal, complete private capture/restore/direct retry; no public period claim',wall_seconds=time.monotonic()-start);save();print(json.dumps({k:report[k] for k in ['status','optimization','compile_calls','link_calls','thermal_driver_processes','wall_seconds']}))
 except BaseException as e:
  report.update(status='CALLBACK107_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==actor and not subprocess.check_output(['git','status','--porcelain'],cwd=R)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--provider',type=pathlib.Path,required=True);p.add_argument('--b1-bundle',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.provider.resolve(),a.b1_bundle.resolve(),a.output.resolve(),a.opt)
