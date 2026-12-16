"""Frozen native wet+ground one-Newton component, no Richards/heat solve."""
import argparse, hashlib, importlib.util, json, os
from pathlib import Path
import shutil, subprocess, time
ROOT=Path(__file__).resolve().parents[3]
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def run(out,opt,reference=False,numerical=False,numerical_reference=False,profile=False,transfer_cache=False):
 out.mkdir(parents=True,exist_ok=False);frozen=out/'source';frozen.mkdir()
 deps=load('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 app='app/operational_b2/'
 extra=[app+n for n in ['mod_operational_b2_wet_callback.f90','mod_operational_b2_ground_callback.f90',
  'mod_operational_b2_canopy_closure.f90','mod_operational_b2_ground_closure.f90','tests/ground_one_newton_driver.f90']]
 if reference:extra[-1]=app+'tests/canopy_closure_driver.f90'
 driver_name=Path(extra[-1]).name
 if transfer_cache:extra.append(app+'mod_operational_b2_transfer_cache.f90')
 sources,_=deps.strict_closure(ROOT,[extra[0],extra[1],app+'tests/'+driver_name],extra_sources=extra)
 if transfer_cache:
  if not any(s.name=='mod_operational_b2_transfer_cache.f90' for s in sources):
   sources.append(ROOT/app/'mod_operational_b2_transfer_cache.f90')
 if transfer_cache:
  cache_source=next(s for s in sources if s.name=='mod_operational_b2_transfer_cache.f90')
  sources.remove(cache_source);sources.insert(next(j for j,s in enumerate(sources) if s.name=='mod_b2_shared_surface_energy.f90'),cache_source)
 for src in sources:shutil.copyfile(src,frozen/src.name)
 for name in ['patch.py','phase_callback_patch.py','ground_callback_patch.py']:
  shutil.copyfile(ROOT/app/name,frozen/name)
 root=load('root_patch',frozen/'patch.py');wet=load('wet_patch',frozen/'phase_callback_patch.py');ground=load('ground_patch',frozen/'ground_callback_patch.py')
 shared=frozen/'mod_b2_shared_surface_energy.f90';canopy=frozen/'mod_operational_b2_canopy_closure.f90';g=frozen/'mod_operational_b2_ground_closure.f90'
 if numerical:
  for name in ['caloric_observer_patch.py','material_context_patch.py','probe_phase_patch.py','operational_probe_patch.py','shared_probe_patch.py']:shutil.copyfile(ROOT/app/name,frozen/name)
  caloric=load('caloric',frozen/'caloric_observer_patch.py');material=load('material',frozen/'material_context_patch.py');probe=load('probe',frozen/'probe_phase_patch.py');operational=load('operational',frozen/'operational_probe_patch.py')
  caloric.patch_energy(frozen/'mod_phase_energy13.f90');caloric.patch_pool(frozen/'mod_b2_surface_phase_pool.f90');caloric.patch_bounds(frozen/'mod_b2_phase_trial_bounds.f90');caloric.patch_condensate(frozen/'mod_b2_air_condensate_export.f90')
  material.patch_pool(frozen/'mod_b2_surface_phase_pool.f90');material.patch_bounds(frozen/'mod_b2_phase_trial_bounds.f90');material.patch_coordinate(frozen/'mod_b2_phase_coordinate.f90');material.patch_canopy(frozen/'mod_b2_phase_canopy.f90');material.patch_condensate(frozen/'mod_b2_air_condensate_export.f90')
  material.patch_wet(frozen/'mod_operational_b2_wet_callback.f90');material.patch_ground(frozen/'mod_operational_b2_ground_callback.f90')
  probe.patch_water(frozen/'mod_pure_water_phase31.f90');probe.patch_pool(frozen/'mod_b2_surface_phase_pool.f90');probe.patch_canopy(frozen/'mod_b2_phase_canopy.f90');probe.patch_condensate(frozen/'mod_b2_air_condensate_export.f90')
  operational.patch_wet(frozen/'mod_operational_b2_wet_callback.f90');operational.patch_ground(frozen/'mod_operational_b2_ground_callback.f90')
 root.patch_shared(shared);wet.patch_shared(shared);wet.patch_canopy(canopy)
 ground.patch_shared(shared);ground.patch_canopy(canopy)
 if g.exists():ground.patch_ground(g)
 if numerical:
  load('shared_probe',frozen/'shared_probe_patch.py').patch_shared(shared)
  # Test-only counters: prove the numerical path and the mandatory fresh full
  # certificate are exercised. No diagnostic state in production generator.
  s=shared.read_text().replace(' implicit none\n',' implicit none\n',1)
  at=s.index(' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE')
  s=s[:at]+' integer,public,save::test_probe_work(4)=0\n'+s[at:]
  s=s.replace('   call evaluate_native_impl(r,coordinate,view,root_environment,topology,dry_branch,air_branch,transfer_geometry,probe)',
   '   test_probe_work(1)=test_probe_work(1)+1\n   call evaluate_native_impl(r,coordinate,view,root_environment,topology,dry_branch,air_branch,transfer_geometry,probe)')
  s=s.replace('   if(probe%numerical_available.and.view%status==B2_ENERGY_OK)return',
   '   if(probe%numerical_available.and.view%status==B2_ENERGY_OK)then\n    test_probe_work(2)=test_probe_work(2)+1\n    return\n   endif')
  s=s.replace('   if(base_probe%numerical_available.and.norm<1d-5)then',
   '   if(base_probe%numerical_available.and.norm<1d-5)then\n    test_probe_work(3)=test_probe_work(3)+1')
  s=s.replace('    base=full_phase_check;base_probe=operational_surface_probe_t()',
   '    test_probe_work(4)=test_probe_work(4)+1\n    base=full_phase_check;base_probe=operational_surface_probe_t()')
  shared.write_text(s,newline='\n')
 if transfer_cache:
  shutil.copyfile(ROOT/app/'shared_transfer_cache_patch.py',frozen/'shared_transfer_cache_patch.py')
  load('transfer_integration',frozen/'shared_transfer_cache_patch.py').patch_shared(shared)
  cache=frozen/'mod_operational_b2_transfer_cache.f90';s=cache.read_text()
  s=s.replace(' integer,parameter::slots=8',' integer,public,save::test_transfer_requests=0,test_transfer_hits=0,test_transfer_native=0,test_transfer_ctors=0\n integer,parameter::slots=8',1)
  s=s.replace('  cache%counts%constructor_native_calls=1;','  test_transfer_ctors=test_transfer_ctors+1\n  cache%counts%constructor_native_calls=1;',1)
  s=s.replace('  cache%counts%requests=cache%counts%requests+1','  test_transfer_requests=test_transfer_requests+1\n  cache%counts%requests=cache%counts%requests+1',1)
  s=s.replace('y=cache%value(i);cache%counts%hits=cache%counts%hits+1;return','test_transfer_hits=test_transfer_hits+1\n     y=cache%value(i);cache%counts%hits=cache%counts%hits+1;return',1)
  s=s.replace('  cache%counts%native_calls=cache%counts%native_calls+1','  test_transfer_native=test_transfer_native+1\n  cache%counts%native_calls=cache%counts%native_calls+1',1)
  cache.write_text(s,newline='\n')
 if profile:
  shutil.copyfile(ROOT/app/'profile_callback_patch.py',frozen/'profile_callback_patch.py')
  load('profile',frozen/'profile_callback_patch.py').patch_shared(shared)
 driver=frozen/driver_name
 if reference:driver.write_text(driver.read_text().replace('do k=1,8','do k=1,5'),newline='\n')
 if numerical and not numerical_reference:
  s=driver.read_text().replace('call trial_operational_ground_one_newton(', 'r%operational_constitutive_probes=.true.\n call trial_operational_ground_one_newton(')
  s=s.replace('end program',' write(*,*)"PROBE_WORK attempted numerical_valid full_checked full_matched",test_probe_work\n if(any(test_probe_work==0))error stop "numerical path unexercised"\nend program',1)
  driver.write_text(s,newline='\n')
 # Record actual full physical outputs for paired default/probe word checks.
 s=driver.read_text().replace(" p%phase%available=.true."," open(91,file='physical.dat',access='stream',form='unformatted',status='replace')\n p%phase%available=.true.",1)
 lines=[]
 for line in s.splitlines():
  lines.append(line)
  if 'call trial_operational_ground_one_newton(' in line:
   lines.append(' call capture_full(y,ground,canopy)')
 s='\n'.join(lines)+'\n'
 s=s.replace('end program', ''' close(91)
contains
 subroutine capture_full(v,g,c)
  type(b2_surface_result_t),intent(in)::v
  type(b2_phase_pool_result_t),intent(in)::g
  type(b2_phase_canopy_result_t),intent(in)::c
  write(91)v%produced,v%status
  if(.not.v%produced)return
  write(91)v%temperature,v%node_q,v%residual,v%component_rn_w_m2,v%component_h_w_m2,v%vapor_surface_w_m2
  write(91)v%soil_mm,v%interception_mm,v%dew_mm,v%transpiration_mm,v%potential_transpiration_mm, &
   v%reference_vapor_mm,v%condensate_air_mm,v%g,v%root_liquid_w_m2,v%vapor_air_w_m2
  write(91)v%root_sink_cm_day
  write(91)g%candidate%water%liquid,g%candidate%water%ice,g%candidate%water%temperature,g%candidate%snow_ice, &
   g%runoff,g%infiltration,g%pond_liquid,g%swe,g%resistance_m2_k_w
  write(91)g%caloric%m0,g%caloric%m1,g%caloric%source_in,g%caloric%source_out,g%caloric%source_t,g%caloric%heat
  write(91)c%phase%candidate%water%liquid,c%phase%candidate%water%ice,c%phase%candidate%water%temperature, &
   c%phase%candidate%snow_ice,c%liquid_throughfall,c%ice_throughfall,c%snow_ice_throughfall
  write(91)c%phase%caloric%m0,c%phase%caloric%m1,c%phase%caloric%source_in,c%phase%caloric%source_out, &
   c%phase%caloric%source_t,c%phase%caloric%heat
 end subroutine
end program''',1)
 if profile:
  s=s.replace(' use mod_b2_shared_surface_energy',' use mod_operational_b2_shared_profile,only:print_operational_shared_work\n use mod_b2_shared_surface_energy',1)
  s=s.replace(' close(91)',' call print_operational_shared_work()\n close(91)',1)
 if transfer_cache:
  s=s.replace(' use mod_b2_shared_surface_energy',' use mod_operational_b2_transfer_cache,only:test_transfer_requests,test_transfer_hits,test_transfer_native,test_transfer_ctors\n use mod_b2_shared_surface_energy',1)
  s=s.replace(' close(91)',' write(*,*)"EXACT_TRANSFER_CACHE requests hits native_queries neutral_constructors",test_transfer_requests,test_transfer_hits,test_transfer_native,test_transfer_ctors\n if(test_transfer_hits<=0)error stop "cache unexercised"\n close(91)',1)
 driver.write_text(s,newline='\n')
 compiler='C:/msys64/ucrt64/bin/gfortran.exe';env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']=str(Path(compiler).parent)+os.pathsep+env['PATH']
 command=[compiler,'-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*[str(frozen/s.name) for s in sources],'-o',str(out/'ground.exe')]
 report={'scope':'NATIVE_COMPONENT_ONLY_NOT_FULL_COLUMN','opt':opt,'reference':reference,'source_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in frozen.iterdir()},'command':command}
 def save(): (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
 save();start=time.monotonic();cp=subprocess.run(command,cwd=out,env=env,capture_output=True,text=True,timeout=240)
 report.update(compile_s=time.monotonic()-start,compile_returncode=cp.returncode,compile_stderr=cp.stderr);save()
 if cp.returncode:raise RuntimeError(cp.stderr)
 start=time.monotonic();cp=subprocess.run([str(out/'ground.exe')],cwd=out,env=env,capture_output=True,text=True,timeout=60)
 report.update(native_s=time.monotonic()-start,returncode=cp.returncode,stdout=cp.stdout,stderr=cp.stderr);save();print(cp.stdout,cp.stderr)
 if cp.returncode:raise RuntimeError('native refused')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--reference',action='store_true');p.add_argument('--numerical',action='store_true');p.add_argument('--numerical-reference',action='store_true');p.add_argument('--profile',action='store_true');p.add_argument('--transfer-cache',action='store_true');a=p.parse_args();run(a.out.resolve(),a.opt,a.reference,a.numerical or a.numerical_reference,a.numerical_reference,a.profile,a.transfer_cache)
