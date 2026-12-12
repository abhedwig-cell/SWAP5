"""Independent actual native HTTP reader; no compiler or model execution."""
import argparse,hashlib,io,json,struct,subprocess,sys,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest();SCI='9a801a7e0fcb687f9c561612b8551f6c002a53a1'
from app.soil_energy21.components import archive
from app.soil_energy22.components import PATHS
from app.soil_energy08.protocol import frames
from tests.nomacro_energy24.reused import wet_caller
from tests.nomacro_energy24.reference_original import reference as original_reference
from tests.nomacro_energy24.coupled import reference as coupled_reference
from tests.nomacro_energy24.leaf import observe as leaf_observe
from tests.nomacro_energy24.render_rollback import render as rollback_driver
from tests.nomacro_energy22.corrected_partition import observe as routing_observe
from tests.nomacro_energy22.partition import query_source
from app.soil_energy24.render_original import adapter
from app.soil_energy24.render_interception import source as corrected_meteo
HOSTS={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6':'Windows','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e':'Ubuntu'}
SOURCE_CACHE={}
def batch_source(names):
 names=sorted(set(names)-set(SOURCE_CACHE));packed=subprocess.check_output(['git','cat-file','--batch'],input=''.join(SCI+':'+p+'\n' for p in names).encode(),cwd=ROOT);offset=0
 for name in names:
  end=packed.index(b'\n',offset);header=packed[offset:end].split();assert len(header)==3 and header[1]==b'blob';n=int(header[2]);offset=end+1;SOURCE_CACHE[name]=packed[offset:offset+n];offset+=n+1
def blob(path):
 if path not in SOURCE_CACHE:batch_source([path])
 return SOURCE_CACHE[path]
def pin_source(path,pin):
 b=blob(path);assert pin in {H(b),H(b.replace(b'\n',b'\r\n'))},path
def read(body,artifact_id,sha,inspection):
 assert H(body)==sha;inspection.mkdir(exist_ok=False)
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None;inventory={n:dict(bytes=z.getinfo(n).file_size,sha256=H(z.read(n))) for n in z.namelist() if not n.endswith('/')};report=json.loads(z.read('RESULT.json'));build=json.loads(z.read('native/energy/BUILD.json'));source=json.loads(z.read('SOURCE.json'));app=json.loads(z.read('native/NATIVE_RESULT.json'));rb=json.loads(z.read('rollback/RESULT.json'));cb=json.loads(z.read('coupled/RESULT.json'));lf=json.loads(z.read('leaf/RESULT.json'));state=json.loads(z.read('state/RESULT.json'));rt=json.loads(z.read('routing/RESULT.json'));compiler=report['compiler_sha256'];opt=report['optimization'];assert compiler in HOSTS and opt in ('O0','O2')
  assert report['actual_source']==source['actual_head']==build['actual_source']==app['actual_binary_source']==app['actual_reader_source']==rb['actual_reader_source']==rb['actual_binary_bundle_source']==cb['actual_source']==lf['actual_binary_producer']==state['actual_binary_producer']==rt['actual_source']==SCI
  for r in (report,build,app,rb,cb,lf,state,rt):assert r['compiler_sha256']==compiler and r['optimization']==opt
  assert report['status']=='ACTUAL_FINITE_RUTTER_COMPLETE_EXTERNAL_ENERGY_POSITIVE_STOCK_NATIVE_AND_REAL_B1_ROLLBACK_PASS' and report['old_qualified_model_periods_repeated']==0 and not report['whole_SWAP_energy_qualified'] and not report['canonical_admitted'] and not report['universal_private_water_crop_rollback_qualified']
  roles=json.loads(z.read('native/INPUT_ROLES.json'));batch_source(list(build['sources'])+list(build['runtime_sources'])+[p for p,_ in build['parent_BUILD']['identity']['kernel_sources']]+['reference/swap-4.3.1/projects/1.hupselbrook/'+n for n in roles['original']])
  for path,pin in build['sources'].items():pin_source(path,pin)
  for path,pin in build['runtime_sources'].items():pin_source(path,pin)
  parent=build['parent_BUILD'];assert parent['identity']['compiler_sha256']==compiler and parent['identity']['kernel_flags'][0]==parent['identity']['donor_flags'][0]=='-'+opt
  for path,pin in parent['identity']['kernel_sources']:pin_source(path,pin)
  old,prefix,old_report,provenance=archive(opt,compiler);wet,wp,wet_provenance=wet_caller(opt,compiler)
  assert build['reused_component_receipt']['production_compiles']==2 and build['reused_component_receipt']['unchanged_physics_compiles']==0 and build['reused_component_receipt']['provenance']['unchanged_E20']==provenance
  for name,pin in build['reused_component_objects'].items():
   b=z.read('native/energy/'+name);assert H(b)==pin
   if not name.startswith(('mod_dry_canopy_energy19.','mod_soil_canopy_energy20.')):assert b==old.read(prefix+name)
   assert z.read('coupled/'+name)==b
  expected,inverse=adapter();assert z.read('native/energy/energy24_temperature.f90')==expected and build['adapter_inverse']==inverse
  expected,inverse=corrected_meteo();assert z.read('native/energy/MOD_meteo.f90')==expected and build['interception_routing_inverse']==inverse
  for key,name in [('donor_sha256','energy24-donor'),('kernel_sha256','day_kernel')]:assert H(z.read('native/energy/'+name+('.exe' if HOSTS[compiler]=='Windows' else '')))==build[key]
  assert H(z.read('native/provider/build/swap-obj/temperature.o'))==build['original_temperature_object_sha256']
  prepared=json.loads(z.read('native/provider/PREPARED.json'));assert prepared['toolchain']['gfortran']['sha256']==compiler and prepared['original_model_executions']==prepared['active_macro_executions']==0
  for path,pin in prepared['provider_files'].items():assert H(z.read('native/provider/'+path))==pin
  observe,method,_=coupled_reference();assert z.read('coupled/REFERENCE_OBSERVER.py')==method and observe(z.read('coupled/run-coupled.stdout'))==cb['observations']
  assert [cb[k] for k in ('positive_controls','refusal_controls','full_input_result_retry_controls','late_leaf_refusals_after_actual_soil','changed_production_units_compiled')]==[15,30,45,15,0]
  assert z.read('coupled/run-old-dry.stdout')==old.read(prefix+'run.stdout') and z.read('coupled/old_driver.o')==old.read(prefix+'driver.o')
  assert z.read('coupled/run-old-wet.stdout')==wet.read(wp+'run-coupled.stdout') and z.read('coupled/old_wet_driver.o')==wet.read(wp+'coupled_driver.o')
  assert leaf_observe(z.read('leaf/run.stdout'))==lf['observations'] and [lf[k] for k in ('positive_controls','refusal_controls','full_input_result_retry_controls','production_compiles')]==[12,24,36,0]
  rows=z.read('state/run.stdout').decode().splitlines();assert len(rows)==9 and rows[-1]=='STATE24_NATIVE_REFUSAL_CONTINUITY_PASS' and z.read('state/state.bin')==struct.pack('=d',18.08) and state['production_state_compiles']==0 and state['pending_refusal_exact_retry_controls']==8
  routing=routing_observe(z.read('routing/run-original.stdout'),z.read('routing/run-corrected.stdout'),16,7);assert json.loads(json.dumps(routing))==rt['observations'] and z.read('routing/original.f90')==query_source()[0]
  driver,_=rollback_driver();assert z.read('rollback/driver.f90')==driver
  binding=json.loads(z.read('native/full/BINDING.json'));assert binding['inputs']==parent['binding']['inputs'] and binding['energy_model']['native_magic']=='S5FW2401' and binding['energy_model']['additional_heat_native_bytes']==8
  for name,pin in binding['inputs'].items():assert H(z.read('native/case/'+name))==pin
  def endpoint(kind,day):
   with zipfile.ZipFile(io.BytesIO(z.read('native/'+kind+'/accepted-column-1-day-'+str(day)+'.zip'))) as c:
    assert c.testzip() is None;m=json.loads(c.read('checkpoint.json'));files={n:c.read(n) for n in ('result.end','macro.bin')};assert m['binding']==binding and m['receipt']['committed'] and m['receipt']['day']==day and m['files']=={n:H(b) for n,b in files.items()};return files
  fork=endpoint('full',2);initial=struct.unpack('=d',fork['macro.bin'][-8:])[0];assert fork['macro.bin'][:8]==b'S5FW2401' and initial==app['restored_temperature']!=18 and app['positive_original_canopy_stock_cm']>0
  assert endpoint('full',3)==endpoint('cold',3)
  observe,method,_=original_reference()
  def observed(prefix,**kwargs):
   d=inspection/prefix;d.mkdir(parents=True)
   for name in ('energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt'):(d/name).write_bytes(z.read(prefix+'/'+name))
   return observe(d,**kwargs)
  observations={'full':observed('native/full/original'),'cold':observed('native/cold/original',initial_temperature=initial)};assert observations==app['observations'] and observations['cold']['draining_canopy_frames']>0
  f=list(frames(inspection/'native/full/original/energy08-trace.txt'));c=list(frames(inspection/'native/cold/original/energy08-trace.txt'));cut=f[0][0]+2;assert [r for r in f if r[0]>=cut-1e-8]==c and c
  def surface(kind):
   rows=iter((inspection/('native/'+kind+'/original/energy24-surface.txt')).read_text().splitlines())
   for line in rows:
    h=line.split();yield (list(map(float,h[1:3])),int(h[3]),list(map(float,next(rows).split())),list(map(float,next(rows).split())),list(map(float,next(rows).split())))
  assert [r for r in surface('full') if r[0][0]>=cut-1e-8]==list(surface('cold'))
  full_inventory=z.read('native/full/original/energy24-inventory.txt').decode().splitlines();cold_inventory=z.read('native/cold/original/energy24-inventory.txt').decode().splitlines();assert [r for r in full_inventory if float(r.split()[1])>=cut-1e-8]==cold_inventory
  for label,stored in rb['observations'].items():
   assert observed('rollback/'+label,independent_same_time_trials=True)==stored['observation']
   if label.startswith('refuse-'):
    p='rollback/'+label+'/'
    for kind in ('INPUT','PHYSICAL'):assert z.read(p+'REFUSAL_'+kind+'_BEFORE.bin')==z.read(p+'REFUSAL_'+kind+'_AFTER.bin')
    assert z.read(p+'UNWRAPPED_ORIGINAL_MUTATED.bin')!=z.read(p+'REFUSAL_PHYSICAL_BEFORE.bin') and z.read(p+'DIRECT_CONTROL_STATE.bin')==z.read(p+'RETRY_STATE.bin')
    assert z.read(p+'CANOPY_REFUSAL_BEFORE.bin')==z.read(p+'CANOPY_REFUSAL_AFTER.bin') and z.read(p+'DIRECT_CANOPY_HEAT.bin')==z.read(p+'RETRY_CANOPY_HEAT.bin')
  assert rb['managed_refusals']==3 and rb['late_leaf_refusals']==2 and rb['production_source_recompiles']==rb['original_legacy_compiles']==0 and not rb['actual_original_integral_used_in_this_fixture']
  roles=json.loads(z.read('native/INPUT_ROLES.json'));assert roles['excluded_pair_actual_selections']==0
  for name,pin in roles['controlled'].items():assert H(z.read('native/case/'+name))==pin
  for name,pin in roles['original'].items():pin_source('reference/swap-4.3.1/projects/1.hupselbrook/'+name,pin)
  maximum=max(D(r['maximum_absolute_residuals']['whole']) for r in observations.values())
  return dict(status='INDEPENDENT_ACTUAL_FINITE_RUTTER_COMPLETE_ENERGY_POSITIVE_STOCK_NATIVE_AND_B1_ROLLBACK_HTTP_PASS',artifact_id=artifact_id,sha256=sha,bytes=len(body),actual_scientific_source=SCI,host=HOSTS[compiler],optimization=opt,compiler_sha256=compiler,compiler_version=report['compiler_version'],observations=observations,complete_native_endpoint_bytes_exact=True,all_cold_physical_suffixes_exact=True,positive_stock_temperature_native_recovered=True,actual_B1_refusal_preserves_thermal_input_pending_inventory_and_initial_heat=True,accepted_finite_heat_retry_exact=True,managed_refusals=3,late_leaf_refusals=2,original_Rutter_routing_negative_controls=7,old_compiled_dry_cases=20,old_compiled_wet_cases=33,largest_independent_complete_external_residual_J_cm2=str(maximum),compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,files=inventory)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--zip',type=Path,required=True);p.add_argument('--id',type=int,required=True);p.add_argument('--sha256',required=True);p.add_argument('--inspection',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=read(a.zip.read_bytes(),a.id,a.sha256,a.inspection);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('files','observations')}))
