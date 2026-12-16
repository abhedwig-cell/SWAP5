"""Explicit energy-model bridge over a qualified original-project water bundle.

Original inputs and B1 sources are immutable parents. Additional thermal forcing
is a separately identified model input; it is never guessed from old water data.
"""
from pathlib import Path
import argparse,contextlib,copy,hashlib,json,os,shutil,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
sys.path.insert(0,str(ROOT))
from app.soil_energy08 import water_acceptance as water_policy
import daily_host as host
import experimental_project as inputs
H=lambda body:hashlib.sha256(body).hexdigest()
SOURCE_PATHS=['src/transaction/mod_transaction_reference.f90','src/solver/mod_soil_water_solver_contract.f90','src/solver/mod_process_hydraulic_view.f90','src/process/mod_soil_temperature_contract.f90','src/process/mod_restricted_soil_temperature.f90','src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_reference_et_demand_process.f90','app/soil_energy08/packet.f90','app/soil_energy08/original_surface16.f90','app/soil_energy08/original_temperature.f90']

def runtime_sources():
 return {str(p.relative_to(ROOT)).replace('\\','/'):H(p.read_bytes()) for p in [*sorted((ROOT/'app/hybrid_water').glob('*.py')),*sorted((ROOT/'app/soil_energy08').glob('*.py')),*sorted((ROOT/'app/soil_energy105').glob('*.py'))]}

def identity(bundle,case,forcing,enabled=True,*,surface_energy=False):
 meta=json.loads((bundle/'BUILD.json').read_text());parent=meta['parent_BUILD']
 assert runtime_sources()==meta['runtime_sources'],'Energy runtime source changed; rebuild explicitly'
 assert all(H((ROOT/p).read_bytes())==v for p,v in meta['sources'].items()),'Energy compiled source changed'
 assert all(H((case/p).read_bytes())==v for p,v in parent['binding']['inputs'].items()),'Original input changed'
 for name,key in [('energy08-donor','donor_sha256'),('day_kernel','kernel_sha256')]:assert H(host.executable(bundle,name).read_bytes())==meta[key]
 host.validate_restart_publisher(bundle,parent['identity']['restart_publisher'])
 model=meta['model']
 if 'water_acceptance' in meta:
  numerical=meta['water_acceptance']
  assert numerical['policy']==water_policy.STRICT and numerical['source_sha256']==H(Path(water_policy.__file__).read_bytes()),'Energy numerical water policy changed'
  assert numerical['parent_headcalc_sha256']==parent['identity']['donor_generated']['headcalc.f90'],'Energy numerical water parent changed'
  assert numerical['generated_headcalc_sha256']==H((bundle/'energy_water_headcalc.f90').read_bytes()),'Energy numerical water source changed'
  assert numerical['cell_and_column_Newton_limit_kg_m2']==1e-13 and numerical['physical_equations_changed'] is False and numerical['stock_or_port_adjustment'] is False,'Energy numerical water contract changed'
 if surface_energy:model='original-daily-bare-surface-energy16-v1'
 binding=dict(case=parent['binding']['case'],inputs=parent['binding']['inputs'],original_water_reference_parent=parent['binding'],build={'restart_publisher':parent['identity']['restart_publisher'],'actual_energy_donor_sha256':meta['donor_sha256'],'actual_kernel_sha256':meta['kernel_sha256'],'actual_energy_sources':meta['sources'],'runtime_sources':meta['runtime_sources']},energy_model={'contract':model,'enabled':enabled,'external_forcing_sha256':H(forcing.read_bytes()),'parent_BUILD_sha256':meta['parent_BUILD_sha256']})
 if 'water_acceptance' in meta:binding['build']['water_acceptance']=meta['water_acceptance']
 if 'private_B1_rollback' in meta:
  from app.soil_energy105.backend import validate
  validate(bundle,meta['private_B1_rollback'])
  binding['build']['private_B1_rollback']=meta['private_B1_rollback']
 return binding

def preflight(case,forcing=None,*,surface_energy=False):
 text=(case/'swap.swp').read_text(encoding='cp1252');selected=inputs.switches(text)
 if selected.get('SWTILL',0)==1 and selected.get('SWBOTB')==9:raise ValueError('SWTILL1 with SWBOTB9 is excluded')
 if selected.get('SWHEA')!=1:raise ValueError('Energy08 original bridge requires active numerical soil heat')
 from hydraulic_vapor import selection as vapor_selection
 if vapor_selection(case,selected,True) is not None:raise ValueError('Energy08 sensible liquid/dry-gas domain excludes active vapor and latent energy')
 for key in ['SWMACRO','SWSNOW','SWFROST','SWTILL']:
  if selected.get(key,0)!=0:raise ValueError('Energy08 fixed liquid/gas soil domain excludes active '+key)
 if inputs.one(text,'SWCALT',r'[+-]?\d+')!='2':raise ValueError('Energy08 original bridge requires numerical heat')
 bottom=int(inputs.one(text,'SWBOTBHEA',r'[+-]?\d+'))
 if bottom not in (1,2):raise ValueError('Original bridge requires zero bottom flux1 or prescribed bottom temperature2')
 top=int(inputs.one(text,'SWTOPBHEA',r'[+-]?\d+'))
 if top not in (1,2,3,4):raise ValueError('Energy bridge requires original temperature1/2, prescribed heat-flux3 or explicit top4 nodal reaction boundary')
 if surface_energy:
  if top!=1:raise ValueError('Energy16 requires original atmospheric heat boundary1')
  if selected.get('SWETR')!=0 or selected.get('SWMETDETAIL',0)!=0:raise ValueError('Energy16 requires actual daily Penman meteorology')
  if forcing is None:raise ValueError('Energy16 requires explicit gross-inlet thermal forcing')
  lines=Path(forcing).read_text(encoding='utf8').splitlines()
  if not lines or lines[0].rstrip()!='ENERGY16_BARE_SURFACE_V1':raise ValueError('Energy16 requires its separate explicit gross-inlet forcing header')
  try:mode=int(lines[1].split('!',1)[0].strip())
  except (IndexError,ValueError):raise ValueError('Energy16 requires explicit boundary mode0') from None
  if mode!=0:raise ValueError('Energy16 requires explicit boundary mode0')
 if (top in (3,4) or bottom==2) and forcing is not None:
  lines=Path(forcing).read_text(encoding='utf8').splitlines()
  try:mode=int(lines[1].split('!',1)[0].strip())
  except (IndexError,ValueError):raise ValueError('Prescribed heat flux/bottom temperature requires explicit boundary mode0') from None
  if not lines or lines[0].rstrip()!='ENERGY08_LOCAL_DISPLACEMENT_V1' or mode!=0:raise ValueError('Prescribed heat flux/bottom temperature requires explicit boundary mode0; reservoir override is incompatible')
 return selected

def build(parent,provider,output,opt,case,*,water_acceptance=water_policy.ORIGINAL,private_b1_rollback=False):
 parent=parent.resolve();provider=provider.resolve();output=output.resolve();preflight(case);water_policy.require(case,water_acceptance);output.mkdir(exist_ok=False)
 meta=json.loads((parent/'BUILD.json').read_text());compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==meta['identity']['compiler_sha256'],'Frozen compiler-module compatibility differs'
 assert meta['identity']['donor_flags'][0]=='-'+opt and meta['identity']['kernel_flags'][0]=='-'+opt
 for name,pin in meta['binding']['inputs'].items():assert H((case/name).read_bytes())==pin
 for name,pin in meta['identity']['kernel_sources']:assert H((ROOT/name).read_bytes())==pin
 for name,pin in meta['identity']['donor_objects'].items():assert H((provider/'swap-obj'/name).read_bytes())==pin
 for name,pin in meta['identity']['donor_generated'].items():assert H((parent/name).read_bytes())==pin
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
 private=None
 if private_b1_rollback:
  from app.soil_energy105.backend import prepare
  private=prepare(provider,output,compiler,commands)
 for path in SOURCE_PATHS:
  source=output/'selected_private_temperature.f90' if private is not None and path=='app/soil_energy08/original_temperature.f90' else ROOT/path
  cmd=[str(compiler),*flags,'-I',str(output),'-I',str(parent),'-I',str(provider/'swap-obj'),'-I',str(provider/'ttutil-obj'),'-J',str(output),'-c',str(source),'-o',str(output/(Path(path).stem+'.o'))];commands.append(cmd);process=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/(Path(path).stem+'.stdout')).write_bytes(process.stdout);(output/(Path(path).stem+'.stderr')).write_bytes(process.stderr);assert process.returncode==0,process.stderr
 objects=[parent/p.name if (parent/p.name).exists() else p for p in sorted((provider/'swap-obj').glob('*.o'))]
 if private is not None:
  if sum(p.name=='temperature.o' for p in objects)!=1:raise ValueError('Private B1 rollback requires exactly one original thermal owner')
  objects=[output/'private_b1_temperature.o' if p.name=='temperature.o' else p for p in objects]
 numerical=None
 if water_acceptance==water_policy.STRICT:
  original=parent/'headcalc.f90'
  if 'headcalc.f90' not in meta['identity']['donor_generated']:raise ValueError('Strict energy acceptance requires the identity-bound original parent HeadCalc source')
  before=original.read_bytes();generated=water_policy.render(before);path=output/'energy_water_headcalc.f90';path.write_bytes(generated)
  cmd=[str(compiler),*flags,'-I',str(parent),'-I',str(provider/'swap-obj'),'-I',str(provider/'ttutil-obj'),'-J',str(output),'-c',str(path)];commands.append(cmd);process=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/'energy_water_headcalc.stdout').write_bytes(process.stdout);(output/'energy_water_headcalc.stderr').write_bytes(process.stderr);assert process.returncode==0,process.stderr
  if sum(p.name=='headcalc.o' for p in objects)!=1:raise ValueError('Strict energy acceptance requires exactly one original water owner')
  objects=[output/'energy_water_headcalc.o' if p.name=='headcalc.o' else p for p in objects]
  numerical=water_policy.metadata(before,generated);numerical['object_sha256']=H((output/'energy_water_headcalc.o').read_bytes())
 extra=[p for p in parent.glob('*.o') if not (provider/'swap-obj'/p.name).exists()]
 donor=output/('energy08-donor.exe' if os.name=='nt' else 'energy08-donor');kernel=output/('day_kernel.exe' if os.name=='nt' else 'day_kernel')
 cmd=[str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(donor),*[str(p) for p in objects+extra],*[str(output/(Path(p).stem+'.o')) for p in SOURCE_PATHS],str(provider/'ttutil-obj/libttutil.a')];commands.append(cmd);process=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/'link.stderr').write_bytes(process.stderr);assert process.returncode==0,process.stderr
 shutil.copy2(host.executable(parent,'day_kernel'),kernel)
 publisher=parent/('restart_publish.dll' if os.name=='nt' else 'restart_publish.so');assert H(publisher.read_bytes())==meta['identity']['restart_publisher']['library_sha256'];shutil.copyfile(publisher,output/publisher.name)
 model_name='soil-liquid-gas-energy08-top4-reaction-v1' if inputs.one((case/'swap.swp').read_text(encoding='cp1252'),'SWTOPBHEA',r'[+-]?\d+')=='4' else 'soil-liquid-gas-energy08-v1'
 identity=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),model=model_name,legacy_B1_sources_changed=False,parent_BUILD_sha256=H((parent/'BUILD.json').read_bytes()),parent_BUILD=meta,compiler_sha256=H(compiler.read_bytes()),optimization=opt,sources={p:H((ROOT/p).read_bytes()) for p in SOURCE_PATHS},commands=commands,donor_sha256=H(donor.read_bytes()),kernel_sha256=H(kernel.read_bytes()),original_temperature_object_sha256=H((provider/'swap-obj/temperature.o').read_bytes()),existing_legacy_objects_recompiled=False)
 identity['runtime_sources']=runtime_sources()
 if private is not None:
  private['bridge_object_sha256']=H((output/'original_temperature.o').read_bytes())
  identity.update(private_B1_rollback=private,legacy_B1_sources_changed=True,existing_legacy_objects_recompiled=True,original_archive_or_provider_modified=False)
 if numerical is not None:identity['water_acceptance']=numerical
 (output/'BUILD.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8');return identity

def run(bundle,case,forcing,output,days,*,enabled=True,restart=None,restart_day=0,surface_energy=False):
 bundle=bundle.resolve();case=case.resolve();forcing=forcing.resolve();output=output.resolve();preflight(case,forcing,surface_energy=surface_energy);output.mkdir(exist_ok=False)
 if surface_energy and not enabled:raise ValueError('Energy16 requires the explicitly enabled thermal bridge')
 meta=json.loads((bundle/'BUILD.json').read_text());parent=meta['parent_BUILD'];donor=host.executable(bundle,'energy08-donor');kernel=host.executable(bundle,'day_kernel');assert H(donor.read_bytes())==meta['donor_sha256'] and H(kernel.read_bytes())==meta['kernel_sha256']
 project=inputs.load(case,time_step_policy=parent['identity']['time_step_policy'],original_output=True)
 binding=identity(bundle,case,forcing,enabled,surface_energy=surface_energy)
 receipt=None;origin=None
 if restart:
  origin=output/'origin';receipt=host.verify_checkpoint(restart,restart_day,binding,origin)
 os.environ['SWAP5_ENERGY08']='1' if enabled else '0';os.environ['SWAP5_ENERGY08_CONFIG']=str(forcing)
 os.environ['SWAP5_ENERGY16']='1' if surface_energy else '0'
 (output/'BINDING.json').write_text(json.dumps(binding,indent=2)+'\n',encoding='utf8');rows=[];start=time.monotonic()
 with contextlib.ExitStack() as stack:
  runner=host.DailyHost(stack,donor,kernel,case,output,[host.ColumnStart('original',restart_day,origin,receipt)],runtime=True,checkpoint_enabled=True,binding=binding,model=project.model,project=project)
  with (output/'daily.jsonl').open('w',encoding='utf8') as journal:
   for day in range(restart_day+1,days+1):
    row=runner.step(1,checkpoint=True);journal.write(json.dumps(row)+'\n');journal.flush();rows.append(row);assert row['committed'];assert time.monotonic()-start<120
  runner.close()
 return dict(accepted_days=len(rows),start_day=restart_day,end_day=days,wall_seconds=time.monotonic()-start,binding=binding)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',type=Path,required=True);p.add_argument('--forcing',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--build-bundle',type=Path);p.add_argument('--parent-bundle',type=Path);p.add_argument('--provider-build',type=Path);p.add_argument('--opt',choices=['O0','O2'],default='O2');p.add_argument('--days',type=int,default=2);p.add_argument('--restart',type=Path);p.add_argument('--restart-day',type=int,default=0);p.add_argument('--surface-energy',action='store_true');p.add_argument('--build-only',action='store_true');p.add_argument('--private-b1-rollback',action='store_true',help='Build the explicit warm numeric B1 private-state transaction backend');p.add_argument('--water-acceptance',choices=water_policy.POLICIES,default=water_policy.ORIGINAL,help='Build-time numerical policy; original remains default');a=p.parse_args()
 if a.private_b1_rollback and not a.build_only:p.error('--private-b1-rollback is a build-time selection bound into the bundle')
 if not a.build_only and a.water_acceptance!=water_policy.ORIGINAL:p.error('--water-acceptance is selected when building; execution uses the bound bundle policy')
 if a.build_only:
  preflight(a.project,a.forcing,surface_energy=a.surface_energy)
  assert a.parent_bundle and a.provider_build;print(json.dumps(build(a.parent_bundle,a.provider_build,a.output,a.opt,a.project,water_acceptance=a.water_acceptance,private_b1_rollback=a.private_b1_rollback)))
 else:
  assert a.build_bundle;print(json.dumps(run(a.build_bundle,a.project,a.forcing,a.output,a.days,restart=a.restart,restart_day=a.restart_day,surface_energy=a.surface_energy)))
if __name__=='__main__':main()
