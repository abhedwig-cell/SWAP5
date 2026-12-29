"""Separate persistent-phase original-water adapter; no old source is edited."""
import hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='87ae2ecb690497088b19fc9ff2b67ad4a9599ed4';T=ROOT/'tests/nomacro_energy50'
b=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy49/runtime.f90'],cwd=ROOT);s=b.decode();changes=[]
def change(a,c):
 global s
 assert a in s,a;changes.append(dict(old=a,new=c,count=s.count(a)));s=s.replace(a,c)
for a,c in [('mod_internal_receiver_energy49','mod_persistent_phase_energy50'),('phase_bare_owner49','phase_storage_owner50'),('phase_bare49','phase_storage50'),('phase_soil49_policy_t','phase_storage50_policy_t'),('terminal_liquid_soil49','persistent_phase_soil50'),('TLS49_SOIL_TOP_LIQUID','PS50_NO_LIQUID_EXPORT'),('O49','O50'),('C49','C50')]:change(a,c)
names=sorted(set(re.findall(r'\b[A-Za-z_]\w*49\b',s)))
for word in names:
 pattern=r'\b'+re.escape(word)+r'\b';count=len(re.findall(pattern,s));assert count
 changes.append(dict(kind='whole_identifier',old=word,new=word[:-2]+'50',count=count));s=re.sub(pattern,word[:-2]+'50',s)
change('ENERGY49_ACTUAL_WATER_INTERNAL_LIQUID_SOIL_V1','ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_V1')
change('SWAP5_ENERGY49','SWAP5_ENERGY50')
change('initial_ice/=.01d0','initial_ice/=2000d0');change('first_dt/=.001d0','first_dt/=.015625d0')
change("PS50_NO_LIQUID_EXPORT,'ACTUAL_ORIGINAL_GROSS_TOP_WATER50'","PS50_NO_LIQUID_EXPORT,'ACTUAL_ZERO_TOP_WATER_PERSISTENT50'")
change(' integer,save::phase_parent_serial=0,phase_soil_serial=0,phase_trace=0',' integer,save::phase_parent_serial=0,phase_soil_serial=0,phase_initial_serial=0,phase_trace=0')
change('! Explicit warm bare application adapter. Original water/B1/default bodies literal.','! Explicit persistent positive-ice application adapter; original B1/default literal.')
def replace_sub(name,body):
 global s
 pattern=r'^ subroutine '+name+r'\(.*?^ end subroutine\n';found=re.findall(pattern,s,re.M|re.S);assert len(found)==1,name
 change(found[0],body.rstrip()+'\n')
replace_sub('route50',''' subroutine route50()
  use mod_snow,only:gsnow,snrai,swsublim
  use mod_meteo,only:nraidt,peva,empreva,epond
  use variables,only:dt
  if(.not.pending.or.working%bare_ready.or.working%phase%water%ice<=0d0)error stop 'E50 persistent interval required'
  if(any([gsnow,snrai,nraidt]/=0d0).or.swsublim/=0)error stop 'E50 unsupported precipitation route'
  if(any(.not.ieee_is_finite([peva,empreva,epond])).or.min(peva,empreva,epond)<0d0)error stop 'E50 original demand domain'
  ! Saved real original PEVA remains the phase demand, not a second soil export.
  dt=min(dt,first_dt);peva=0d0;empreva=0d0;epond=0d0
 end subroutine''')
replace_sub('attempt50',''' subroutine attempt50()
  use variables,only:dt,pond,runon
  use mod_snow,only:melt,subl
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0.or.dt>first_dt)error stop 'E50 actual hydraulic interval'
  if(working%bare_ready.or.any([pond,runon,nraidt,nird]/=0d0))error stop 'E50 unowned hydraulic route'
  attempt_dt=dt;attempt_vapor=10d0*saved_peva*dt;attempt_liquid=0d0
  if(.not.ieee_is_finite(attempt_vapor).or.attempt_vapor<0d0.or. &
   attempt_vapor>=working%phase%water%ice)error stop 'E50 unavailable actual ice for sublimation'
  melt=0d0;subl=attempt_vapor/(10d0*dt)
 end subroutine''')
replace_sub('solve50',''' subroutine solve50(r,result,dt)
  use variables,only:t1900,reva,runots,qtop,pond,runon
  use atmosphere_interface,only:tav
  type(soil_energy08_request_t),intent(inout)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in)::dt
  type(open_water33_forcing_t)::of
  type(atmosphere39_forcing_t)::a,bad_atmos
  type(phase_storage50_trial_t)::direct,bad
  integer(int64),allocatable::direct_words(:),retry_words(:),discard(:)
  integer::status,u
  result=soil_energy08_result_t();result%status=O50_PREFIX;prospective=phase_storage50_trial_t()
  if(.not.pending.or..not.working%ready.or.working%bare_ready)return
  if(any(.not.ieee_is_finite([t1900,dt,reva,runots,qtop,tav])).or.dt<=0d0.or.dt/=attempt_dt)return
  if(tav/=required_air.or.any([reva,runots,qtop,pond,runon]/=0d0))return
  if(r%heat_into(1)/=0d0.or.r%gas_face(1)/=0d0)return
  r%water_face(1)=-qtop*dt;r%contact(1)=0d0;r%contact_t(1)=0d0;r%water_boundary_t(1)=0d0
  r%contact_available(1)=.false.;r%water_boundary_available(1)=.false.
  current_water=bare_surface15_forcing_t();current_water%soil_contact=contact50(dt)
  a=daily_atmosphere;a%shortwave_j_m2=a%shortwave_j_m2*dt;a%longwave_down_j_m2=a%longwave_down_j_m2*dt
  a%duration_seconds=86400d0*dt;a%air_contact_j_m2_K=a%air_contact_j_m2_K*dt;a%air_temperature_c=tav
  observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=0
  of=open_water33_forcing_t(0d0,0d0,initial_phase_t,15d0,0d0,attempt_vapor,7d0/93d0,.true.,.true.,.true.,'ACTUAL_ORIGINAL_PEVA_AND_DT50')
  if(working%steps+1==probe_step)then
   if(working%steps<=day_start_steps)error stop 'E50 probe requires earlier acceptance'
   stage=1
   call trial_storage50(context,working,r,of,a,contact50(dt),t1900,dt,direct,observe_phase50)
   if(.not.direct%produced)error stop 'E50 direct valid phase probe unavailable'
   call snapshot50('energy50-probe-before.bin')
   bad_atmos=a;bad_atmos%shortwave_j_m2=1000000000d0;observed_atmosphere=bad_atmos;stage=2
   call trial_storage50(context,working,r,of,bad_atmos,contact50(dt),t1900,dt,bad,observe_phase50)
   if(bad%produced.or.bad%status/=O50_PARENT.or.bad%parent_status/=PS50_NUMERIC.or.bad%parent_calls<1)error stop 'E50 genuine persistent heat refusal'
   call encode_phase_storage50(context,bad%candidate,discard,status)
   if(status==C50_OK.or.size(discard)/=0)error stop 'E50 refused probe partial candidate'
   call snapshot50('energy50-probe-after.bin')
   if(file_bytes50('energy50-probe-before.bin')/=file_bytes50('energy50-probe-after.bin'))error stop 'E50 accepted or pending bytes mutated'
   stage=3;observed_atmosphere=a
  endif
  call trial_storage50(context,working,r,of,a,contact50(dt),t1900,dt,prospective,observe_phase50)
  if(working%steps+1==probe_step.and.prospective%produced)then
   call encode_phase_storage50(context,direct%candidate,direct_words,status)
   if(status/=C50_OK)error stop 'E50 direct encoding'
   call encode_phase_storage50(context,prospective%candidate,retry_words,status)
   if(status/=C50_OK.or.size(direct_words)/=size(retry_words))error stop 'E50 retry shape'
   if(any(direct_words/=retry_words))error stop 'E50 direct retry differs without restore'
   open(newunit=u,file='energy50-probe-result.txt',status='new',action='write')
   write(u,'(a,4(1x,i0))')'REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT',working%steps+1,bad%status,bad%parent_status,bad%parent_calls;close(u)
  endif
  if(.not.prospective%produced)then
   write(*,'(a,4(1x,i0),2(1x,es26.17e3))')'E50_ACTUAL_INTERVAL_REFUSAL',prospective%status,prospective%parent_status,prospective%physical_parent_status,prospective%parent_calls,t1900,dt
   result%status=prospective%status;return
  endif
  result=prospective%candidate%last_phase%soil
  r%contact(1)=contact50(dt);r%contact_t(1)=prospective%candidate%last_phase%interface_temperature_c
  r%water_boundary_t(1)=0d0;r%water_boundary_available(1)=.false.;r%contact_available(1)=.true.
 end subroutine''')
change('  if(r%contact(1)/=contact50(dt).or.r%water_boundary_t(1)/=r%contact_t(1))return','  if(r%contact(1)/=contact50(dt).or.r%water_boundary_t(1)/=0d0.or.r%water_boundary_available(1))return')
change('''   ! Restore the previously recorded alternative bare demands only after the
   ! accepted endpoint. The original Integral sees the same accepted SSNOW/MELT.
   peva=saved_peva;empreva=saved_empreva;epond=saved_epond;restored_bare_demands=.true.''','''   ! The persistent phase still owns PEVA. Alternative bare/pond demands stay
   ! inactive. Original Integral receives this same accepted SSNOW/SLW/SUBL.
   if(working%bare_ready.or.working%phase%water%ice<=0d0)error stop 'E50 persistent phase lost'
   peva=0d0;empreva=0d0;epond=0d0;restored_bare_demands=.false.''')
change('  if(closed%bare_ready)closed%bare%clock=clock','  if(closed%bare_ready)error stop \'E50 unowned bare daily endpoint\'')
replace_sub('observe50','')
replace_sub('observe_phase50',''' subroutine observe_phase50(phase_stage,r,soil,p,prior,f,initial,phase)
  integer,intent(in)::phase_stage
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::soil
  type(pure_water31_properties_t),intent(in)::p
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::f
  type(pure_water31_result_t),intent(in)::initial
  type(open_water33_result_t),intent(in)::phase
  character(100)::path
  integer::unit
  if(phase_trace==0)open(newunit=phase_trace,file='energy50-phase-parents.txt',status='new',action='write')
  if(phase_stage==0)phase_initial_serial=phase_initial_serial+1
  if(phase_stage==1)phase_soil_serial=phase_soil_serial+1
  if(phase_stage>=2)phase_parent_serial=phase_parent_serial+1
  write(phase_trace,'(a,9(1x,i0),3(1x,l1))')'PHASE_PARENT50',phase_stage,phase_soil_serial,phase_parent_serial,phase_initial_serial, &
   initial%status,soil%status,phase%status,working%steps+1,stage,initial%candidate_available,soil%produced,phase%candidate_available
  write(phase_trace,'(a,11(1x,es26.17e3))')'PHASE_CONTEXT50',observed_clock,observed_dt,contact50(observed_dt), &
   observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4, &
   observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(phase_trace,'(a,10(1x,es26.17e3))')'PHASE_FORCING50',f%snow,f%rain,f%snow_t,f%rain_t,f%heat,f%sublimation,f%retention,prior%water%liquid,prior%water%ice,prior%water%temperature
  if(phase_stage==0)then
   write(path,'(a,i0,a)')'energy50-initial-phase-',phase_initial_serial,'.bin'
   open(newunit=unit,file=path,status='new',access='stream',form='unformatted');call save_initial50(unit,initial);close(unit)
  endif
  if(phase_stage>=2)then
   write(path,'(a,i0,a)')'energy50-phase-parent-',phase_parent_serial,'.bin';call save_phase50(path,phase)
  endif
  if(phase_stage==1)then
   call write_energy08_request(phase_trace,r);call write_energy08_result(phase_trace,soil)
  endif
  flush(phase_trace)
 end subroutine''')
# The only published phase mode is positive ice with available interface T.
start=s.index(' real(real64) function skin50()');end=s.index(' end function',start)+len(' end function')
change(s[start:end],''' real(real64) function skin50()result(t)
  if(.not.pending.or.working%steps<=day_start_steps.or.working%last_kind/=1)error stop 'E50 no accepted persistent interval'
  t=working%last_phase%interface_temperature_c
 end function''')
(ROOT/'app/soil_energy50/runtime.f90').write_text(s)
(T/'RUNTIME_DERIVATION_V1.json').write_text(json.dumps(dict(schema='SWAP5_ENERGY50_PROSPECTIVE_PERSISTENT_ORIGINAL_WATER_RUNTIME_DERIVATION_V1',baseline=BASE,original_path='app/soil_energy49/runtime.f90',original_sha256=hashlib.sha256(b).hexdigest(),source_before_derivation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),result_path='app/soil_energy50/runtime.f90',result_sha256=hashlib.sha256(s.encode()).hexdigest(),ordered_transformations=changes,no_bare_trial_entry=True,all_initial_and_soil_and_phase_parent_roles_explicit=True,original_water_B1_equations_modified=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0),indent=2)+chr(10));print('new separate persistent-phase runtime generated, zero compiler/model calls')
