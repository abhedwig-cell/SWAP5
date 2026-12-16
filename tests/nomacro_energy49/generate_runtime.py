"""Derive a separate affected original-water adapter; no old file is modified."""
import hashlib,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def generate():
 original=(ROOT/'app/soil_energy47/runtime.f90').read_bytes();s=original.decode().replace('\r\n','\n');mapping={}
 # Runtime namespace tokens only. Reused thermal47 APIs keep their own identity.
 for word in set(re.findall(r'\b\w+\b',s)):
  if word=='mod_warm_bare_energy47':mapping[word]='mod_internal_receiver_energy49'
  elif word.endswith('47')and not word.startswith(('mod_actual_water_thermal47','thermal47','create_thermal47','seed_thermal47','decode_thermal47','encode_thermal47')):mapping[word]=word[:-2]+'49'
 s=re.sub(r'\b\w+\b',lambda m:mapping.get(m[0],m[0]),s)
 s=s.replace('SWAP5_ENERGY47','SWAP5_ENERGY49').replace('ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1','ENERGY49_ACTUAL_WATER_INTERNAL_LIQUID_SOIL_V1').replace('energy47-','energy49-').replace('E47 ','E49 ')
 s=s.replace(' use mod_actual_water_thermal47\n use mod_actual_water_thermal47_codec',' use mod_phase_bare_owner49\n use mod_phase_bare49_codec\n use mod_terminal_liquid_soil49\n use mod_open_water_phase33\n use mod_pure_water_phase31\n use mod_open_phase43_observer,only:save_phase49=>save,save_initial49=>initial_packet')
 s=s.replace('thermal47_context_t','phase_bare49_context_t').replace('thermal47_state_t','phase_bare49_state_t').replace('thermal47_trial_t','phase_bare49_trial_t').replace('encode_thermal47','encode_phase_bare49').replace('decode_thermal47','decode_phase_bare49').replace('C47_OK','C49_OK').replace('T47_PREFIX','O49_PREFIX').replace('T47_OK','O49_OK')
 s=s.replace('public::seed49,snow49,route49','public::attempt49,seed49,snow49,route49')
 s=s.replace(' integer(int64),allocatable,save::import_words(:)', ''' integer(int64),allocatable,save::import_words(:)
 type(pure_water31_properties_t),save::phase_properties
 real(real64),save::initial_ice=0,initial_phase_t=0,first_dt=0,saved_peva=0,saved_empreva=0,saved_epond=0
 real(real64),save::attempt_dt=0,attempt_liquid=0,attempt_vapor=0
 integer,save::phase_parent_serial=0,phase_soil_serial=0,phase_trace=0
 logical,save::restored_bare_demands=.false.''')
 # The new explicit input adds physical phase data after the old labelled optics.
 anchor="  read(u,'(a)',iostat=ios)header\n  if(.not.is_iostat_end(ios))error stop 'E49 trailing forcing'";assert s.count(anchor)==1
 s=s.replace(anchor,"""  read(u,*,iostat=ios)initial_ice,initial_phase_t,phase_properties%ice_cp,first_dt
  if(ios/=0.or.any(.not.ieee_is_finite([initial_ice,initial_phase_t,phase_properties%ice_cp,first_dt])))error stop 'E49 explicit phase data'
  if(initial_ice/=.01d0.or.initial_phase_t/=-5d0.or.phase_properties%ice_cp/=2100d0.or.first_dt/=.001d0)error stop 'E49 prospective control only'
  phase_properties%available=.true.;phase_properties%owner=owner
  phase_properties%tmin=-50d0;phase_properties%tmax=50d0
  read(u,'(a)',iostat=ios)header
  if(.not.is_iostat_end(ios))error stop 'E49 trailing forcing'""")
 changes=[]
 def replace_sub(name,body):
  nonlocal s
  pattern=r'^ subroutine '+name+r'\(.*?^ end subroutine\n';found=re.findall(pattern,s,re.M|re.S);assert len(found)==1,(name,len(found));s=re.sub(pattern,body.rstrip()+'\n',s,flags=re.M|re.S);changes.append(dict(name=name,old_sha256=H(found[0].encode()),new_sha256=H((body.rstrip()+'\n').encode())))
 replace_sub('seed49', ''' subroutine seed49()
  use variables,only:t1900
  use mod_snow,only:ssnow,slw
  type(soil_energy08_request_t)::r
  type(phase_bare49_state_t)::candidate
  type(open_water33_state_t)::phase
  type(phase_soil49_policy_t)::receiver
  integer::status
  call configure49();if(pending)error stop 'E49 seed during pending day'
  call context_request49(r)
  receiver=phase_soil49_policy_t(.true.,TLS49_SOIL_TOP_LIQUID,'ACTUAL_ORIGINAL_GROSS_TOP_WATER49')
  call create_phase_bare49(r,phase_properties,receiver,binding,context,status)
  if(status/=O49_OK)error stop 'E49 original context unavailable'
  if(import_pending)then
   if(import_clock/=t1900)error stop 'E49 native original clock join'
   call decode_phase_bare49(context,import_words,t1900,candidate,status)
   if(status/=C49_OK)error stop 'E49 native full owner refused'
   if(any(candidate%water/=r%water0).or.any(candidate%temperature/=r%temperature0))error stop 'E49 actual native physical join'
   if(import_origin+import_days/=t1900)error stop 'E49 native calendar join'
   if(abs(10d0*ssnow-candidate%phase%water%ice-candidate%phase%water%liquid)>1d-12.or. &
    abs(10d0*slw-candidate%phase%water%liquid)>1d-12)error stop 'E49 native original phase join'
   accepted=candidate;origin_clock=import_origin;days=import_days;import_pending=.false.;deallocate(import_words)
  elseif(.not.accepted%ready)then
   if(abs(10d0*ssnow-initial_ice)>1d-12.or.slw/=0d0)error stop 'E49 declared original ice input join'
   phase=open_water33_state_t(pure_water31_state_t(0d0,10d0*ssnow,initial_phase_t),.true.)
   call seed_phase_bare49(context,r,phase,t1900,accepted,status)
   if(status/=O49_OK)error stop 'E49 original warm ice seed unavailable'
   origin_clock=t1900;days=0
  else
   if(accepted%clock/=t1900.or.any(accepted%water/=r%water0).or.any(accepted%temperature/=r%temperature0))error stop 'E49 duplicate seed mismatch'
  endif
  working=accepted
 end subroutine''')
 replace_sub('snow49', ''' subroutine snow49(tsoil1,tav,epond,peva,empreva)
  use mod_snow,only:ssnow,slw,gsnow,snrai,melt,subl
  use variables,only:t1900,pond,runon
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  real(real64),intent(in)::tsoil1,tav
  real(real64),intent(inout)::epond,peva,empreva
  call configure49()
  if(.not.accepted%ready.or.pending.or.import_pending.or.days>=forcing_days)error stop 'E49 unseeded or duplicate day'
  if(t1900/=accepted%clock.or.any([gsnow,snrai,nraidt,pond,runon,nird]/=0d0))error stop 'E49 declared dry receiver only'
  if(any(.not.ieee_is_finite([tsoil1,tav,epond,peva,empreva])).or.min(epond,peva,empreva)<0d0)error stop 'E49 original demand domain'
  if(tav/=required_air)error stop 'E49 raw calendar air association'
  working=accepted;pending=.true.;day_start_steps=working%steps;day_elapsed=0
  day_start_energy=phase_bare49_stock(context,working);day_start_exterior=working%energy_exterior
  day_start_water=phase_bare49_mass(context,working)
  saved_peva=peva;saved_epond=epond;saved_empreva=empreva
  restored_bare_demands=working%bare_ready;melt=0d0;subl=0d0
 end subroutine''')
 replace_sub('route49', ''' subroutine route49()
  use mod_snow,only:ssnow,slw,gsnow,snrai,swsublim
  use mod_meteo,only:nraidt,peva,empreva,epond
  use variables,only:dt
  if(.not.pending)error stop 'E49 interval outside pending day'
  if(any([gsnow,snrai,nraidt]/=0d0).or.swsublim/=0)error stop 'E49 unsupported precipitation route'
  if(any(.not.ieee_is_finite([peva,empreva,epond])).or.min(peva,empreva,epond)<0d0)error stop 'E49 original interval demands'
  if(.not.working%bare_ready)then
   ! Preserve the real original potential before selecting the phase route.
   ! Its actual dt-integrated sublimation is owned by open33, not by SoilWater.
   dt=min(dt,first_dt);peva=0d0;empreva=0d0;epond=0d0
  elseif(any([ssnow,slw]/=0d0))then
   error stop 'E49 bare original phase join'
  endif
 end subroutine
 subroutine attempt49()
  use variables,only:dt,pond,runon
  use mod_snow,only:melt,subl
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0)error stop 'E49 invalid hydraulic attempt'
  if(working%bare_ready)then
   melt=0d0;subl=0d0;attempt_dt=dt;attempt_liquid=0d0;attempt_vapor=0d0;return
  endif
  if(dt>first_dt.or.any([pond,runon,nraidt,nird]/=0d0))error stop 'E49 first receiver unowned water route'
  attempt_dt=dt;attempt_vapor=10d0*saved_peva*dt
  attempt_liquid=working%phase%water%liquid+working%phase%water%ice-attempt_vapor
  if(.not.ieee_is_finite(attempt_liquid).or.attempt_liquid<=0d0)error stop 'E49 unsupported exhausted phase before heat'
  ! MELT and SUBL are original rates in cm/day. Recompute on every real retry.
  melt=attempt_liquid/(10d0*dt);subl=attempt_vapor/(10d0*dt)
 end subroutine''')
 # Replace skin function only; no fake bulk phase temperature is exposed.
 start=s.index(' real(real64) function skin49()');end=s.index(' end function',start)+len(' end function')
 s=s[:start]+''' real(real64) function skin49()result(t)
  if(.not.pending.or.working%steps<=day_start_steps)error stop 'E49 no accepted interval skin'
  if(working%last_kind==1)then
   t=working%last_phase%interface_temperature_c
  else
   t=working%bare%last%bare%surface_temperature
  endif
 end function'''+s[end:]
 replace_sub('solve49', ''' subroutine solve49(r,result,dt)
  use variables,only:t1900,reva,runots,qtop,pond,runon
  use atmosphere_interface,only:tav
  type(soil_energy08_request_t),intent(inout)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in)::dt
  type(bare_surface15_forcing_t)::f
  type(open_water33_forcing_t)::of
  type(atmosphere39_forcing_t)::a,bad_atmos
  type(phase_bare49_trial_t)::direct,bad
  integer(int64),allocatable::direct_words(:),retry_words(:),discard(:)
  integer::status,u
  result=soil_energy08_result_t();result%status=O49_PREFIX;prospective=phase_bare49_trial_t()
  if(.not.pending.or..not.working%ready)return
  if(any(.not.ieee_is_finite([t1900,dt,reva,runots,qtop,tav])).or.dt<=0d0.or.min(reva,runots)<0d0)return
  if(tav/=required_air.or.dt/=attempt_dt)return
  if(r%heat_into(1)/=0d0.or.r%gas_face(1)/=0d0)return
  r%water_face(1)=-qtop*dt;r%contact(1)=0d0;r%contact_t(1)=0d0;r%water_boundary_t(1)=0d0
  r%contact_available(1)=.false.;r%water_boundary_available(1)=.false.
  f=bare_surface15_forcing_t();f%rain=0d0;f%rain_temperature=15d0;f%evaporation=reva*dt;f%runoff=runots;f%soil_contact=contact49(dt)
  f%forcing_available=.true.;f%rain_temperature_available=.true.;f%actual_water_fluxes=.true.;f%bare_massless_domain_declared=.true.
  a=daily_atmosphere;a%shortwave_j_m2=a%shortwave_j_m2*dt;a%longwave_down_j_m2=a%longwave_down_j_m2*dt
  a%duration_seconds=86400d0*dt;a%air_contact_j_m2_K=a%air_contact_j_m2_K*dt;a%air_temperature_c=tav
  current_water=f;observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=0
  if(.not.working%bare_ready)then
   if(any([reva,runots,pond,runon]/=0d0))return
   if(abs(10d0*r%water_face(1)-attempt_liquid)>1d-12)return
   of=open_water33_forcing_t(0d0,0d0,initial_phase_t,15d0,0d0,attempt_vapor,0d0,.true.,.true.,.true.,'ACTUAL_ORIGINAL_PEVA_AND_DT49')
   call trial_phase49(context,working,r,of,a,contact49(dt),t1900,dt,prospective,observe_phase49)
  else
   if(working%steps+1==probe_step)then
    if(working%steps<=day_start_steps)error stop 'E49 probe requires earlier accepted interval'
    call trial_bare49(context,working,r,f,a,t1900,dt,direct)
    if(.not.direct%produced)error stop 'E49 clean direct probe unavailable'
    call snapshot49('energy49-probe-before.bin')
    bad_atmos=a;bad_atmos%shortwave_j_m2=10000000d0;observed_atmosphere=bad_atmos;stage=1
    call trial_bare49(context,working,r,f,bad_atmos,t1900,dt,bad,observe49)
    if(bad%produced.or.bad%status/=O49_PARENT.or.bad%parent_status/=4704.or.bad%parent_calls/=2)error stop 'E49 real hot refusal role'
    call encode_phase_bare49(context,bad%candidate,discard,status)
    if(status==C49_OK.or.size(discard)/=0)error stop 'E49 rejected probe partial candidate'
    call snapshot49('energy49-probe-after.bin')
    if(file_bytes49('energy49-probe-before.bin')/=file_bytes49('energy49-probe-after.bin'))error stop 'E49 published pending state mutated'
    stage=0;observed_atmosphere=a
   endif
   call trial_bare49(context,working,r,f,a,t1900,dt,prospective,observe49)
   if(working%steps+1==probe_step.and.prospective%produced)then
    call encode_phase_bare49(context,direct%candidate,direct_words,status)
    if(status/=C49_OK)error stop 'E49 direct encoding'
    call encode_phase_bare49(context,prospective%candidate,retry_words,status)
    if(status/=C49_OK.or.size(direct_words)/=size(retry_words))error stop 'E49 retry shape'
    if(any(direct_words/=retry_words))error stop 'E49 retry differs without owned restore'
    open(newunit=u,file='energy49-probe-result.txt',status='new',action='write')
    write(u,'(a,4(1x,i0))')'REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT',working%steps+1,bad%status,bad%parent_status,bad%parent_calls;close(u)
   endif
  endif
  if(.not.prospective%produced)then
   write(*,'(a,4(1x,i0),2(1x,es26.17e3))')'E49_ACTUAL_INTERVAL_REFUSAL',prospective%status,prospective%parent_status,prospective%physical_parent_status,prospective%parent_calls,t1900,dt
   result%status=prospective%status;return
  endif
  if(prospective%candidate%last_kind==1)then
   result=prospective%candidate%last_phase%soil
   r%contact(1)=contact49(dt);r%contact_t(1)=prospective%candidate%last_phase%interface_temperature_c
  else
   result=prospective%candidate%bare%last%bare%soil
   r%contact(1)=f%soil_contact;r%contact_t(1)=prospective%candidate%bare%last%bare%surface_temperature
  endif
  r%water_boundary_t(1)=r%contact_t(1);r%contact_available(1)=.true.;r%water_boundary_available(1)=.true.
 end subroutine''')
 replace_sub('step49', ''' subroutine step49(r,result,clock,dt,status)
  use mod_snow,only:ssnow,slw,melt,subl
  use mod_meteo,only:peva,empreva,epond
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  integer(int64),allocatable::words(:)
  integer::u
  character(100)::path
  status=O49_PREFIX
  if(.not.pending.or..not.prospective%produced.or..not.result%produced)return
  if(clock/=working%clock.or.prospective%candidate%clock/=clock+dt)return
  if(any(r%water0/=working%water).or.any(r%temperature0/=working%temperature))return
  if(any(r%water1/=prospective%candidate%water).or.any(result%temperature/=prospective%candidate%temperature))return
  if(r%contact(1)/=contact49(dt).or.r%water_boundary_t(1)/=r%contact_t(1))return
  if(trace==0)open(newunit=trace,file='energy49-steps.txt',status='new',action='write')
  write(trace,'(a,4(1x,i0),2(1x,es26.17e3))')'STEP49',working%steps+1,prospective%candidate%last_kind,prospective%parent_calls,days+1,clock,dt
  write(trace,'(a,8(1x,es26.17e3))')'ATMOS49',observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4,observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(trace,'(a,8(1x,es26.17e3))')'PORTS49',melt,subl,saved_peva,current_water%evaporation,current_water%runoff, &
   r%contact_t(1),attempt_liquid,attempt_vapor
  write(trace,'(a,9(1x,es46.35e4))')'ORIGIN49',phase_bare49_stock(context,working),phase_bare49_stock(context,prospective%candidate), &
   prospective%exterior_energy,prospective%interval_energy,prospective%candidate%energy_origin,prospective%candidate%energy_exterior, &
   prospective%origin_energy,prospective%origin_water,prospective%exterior_water
  call write_energy08_request(trace,r);call write_energy08_result(trace,result);flush(trace)
  call encode_phase_bare49(context,prospective%candidate,words,u)
  if(u/=C49_OK)error stop 'E49 accepted interval full cache refused'
  write(path,'(a,i0,a)')'energy49-step-',working%steps+1,'.bin'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted');write(u)words;close(u)
  day_elapsed=day_elapsed+real(dt,real128);working=prospective%candidate
  if(working%last_kind==1)then
   if(abs(working%last_phase%phase%liquid_export-attempt_liquid)>1d-12.or. &
    abs(working%last_phase%phase%vapor_export-attempt_vapor)>1d-12)error stop 'E49 actual hydraulic caloric transfer join'
   ssnow=(working%phase%water%ice+working%phase%water%liquid)/10d0;slw=working%phase%water%liquid/10d0
   ! Restore the previously recorded alternative bare demands only after the
   ! accepted endpoint. The original Integral sees the same accepted SSNOW/MELT.
   peva=saved_peva;empreva=saved_empreva;epond=saved_epond;restored_bare_demands=.true.
  endif
  status=O49_OK
 end subroutine''')
 replace_sub('finish49', ''' subroutine finish49(clock)
  use variables,only:theta
  use mod_soiltemperature,only:tsoil
  use mod_grid,only:numnod
  use mod_snow,only:ssnow,slw
  real(real64),intent(in)::clock
  integer(int64),allocatable::words(:)
  integer::status,u
  real(real128)::stock,day_residual,day_water_residual
  type(phase_bare49_state_t)::closed
  if(.not.pending.or.origin_clock+days+1/=clock)error stop 'E49 daily clock join'
  if(abs(day_elapsed-1)>128*epsilon(1d0))error stop 'E49 actual closed-day duration'
  if(abs(working%clock-clock)>real(working%steps-day_start_steps+1,real64)*spacing(clock))error stop 'E49 accumulated clock bound'
  if(any(working%water/=theta(1:numnod)).or.any(working%temperature/=tsoil(1:numnod)))error stop 'E49 actual daily physical join'
  if(abs(10d0*ssnow-working%phase%water%ice-working%phase%water%liquid)>1d-12.or. &
   abs(10d0*slw-working%phase%water%liquid)>1d-12)error stop 'E49 original phase day join'
  stock=phase_bare49_stock(context,working)
  day_residual=stock-day_start_energy-(working%energy_exterior-day_start_exterior)
  if(abs(day_residual)>1.e-9_real128)error stop 'E49 fresh daily exterior budget'
  day_water_residual=phase_bare49_mass(context,working)-day_start_water-(working%water_exterior-accepted%water_exterior)
  if(abs(day_water_residual)>1.e-12_real128)error stop 'E49 fresh daily mass budget'
  closed=working;closed%clock=clock
  if(closed%bare_ready)closed%bare%clock=clock
  call encode_phase_bare49(context,closed,words,status)
  if(status/=C49_OK)error stop 'E49 full daily origin or cache budget'
  open(newunit=u,file=day_path49(days+1),status='new',action='write')
  write(u,'(a,2(1x,i0),1x,es26.17e3,5(1x,es46.35e4))')'DAY49',days+1,working%steps-day_start_steps,clock, &
   stock,working%energy_origin,working%energy_exterior,day_residual,day_water_residual;close(u)
  accepted=closed;working=closed;days=days+1;pending=.false.
 end subroutine''')
 # Original native outer calendar framing is retained under the new caller's
 # S5EW4901 magic. Its complete payload is now the phase-plus-bare codec.
 s=s.replace('count>10000','count>100000')
 replace_sub('snapshot49', ''' subroutine snapshot49(path)
  use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot
  use mod_snow,only:ssnow,slw,melt,subl
  use mod_meteo,only:peva,empreva,epond
  character(*),intent(in)::path
  integer(int64),allocatable::a(:),w(:)
  integer::u,status
  call encode_phase_bare49(context,accepted,a,status);if(status/=C49_OK)error stop 'E49 snapshot accepted'
  call encode_phase_bare49(context,working,w,status);if(status/=C49_OK)error stop 'E49 snapshot pending'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted')
  write(u)binding,days,origin_clock,pending,import_pending,day_start_steps,day_start_energy,day_start_exterior,day_start_water,day_elapsed
  write(u)saved_peva,saved_empreva,saved_epond,restored_bare_demands,attempt_dt,attempt_liquid,attempt_vapor,ssnow,slw,melt,subl,peva,empreva,epond
  write(u)size(a),a,size(w),w,allocated(import_words)
  if(allocated(import_words))write(u)size(import_words),import_words
  write(u)tsoil,heacon,heacap,tetop,tebot,ipos_qtop,ipos_tetop,ipos_tebot;close(u)
 end subroutine''')
 # Additional diagnostics save every actual phase parent, including unavailable
 # and incomplete-drain proposals; they never replace physical work.
 extra=''' subroutine observe_phase49(stage,r,soil,p,prior,f,initial,phase)
  integer,intent(in)::stage
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::soil
  type(pure_water31_properties_t),intent(in)::p
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::f
  type(pure_water31_result_t),intent(in)::initial
  type(open_water33_result_t),intent(in)::phase
  character(100)::path
  integer::unit
  if(phase_trace==0)open(newunit=phase_trace,file='energy49-phase-parents.txt',status='new',action='write')
  if(stage==1)phase_soil_serial=phase_soil_serial+1
  if(stage>=2)phase_parent_serial=phase_parent_serial+1
  write(phase_trace,'(a,6(1x,i0),3(1x,l1))')'PHASE_PARENT49',stage,phase_soil_serial,phase_parent_serial,initial%status,soil%status,phase%status, &
   initial%candidate_available,soil%produced,phase%candidate_available
  write(phase_trace,'(a,10(1x,es26.17e3))')'PHASE_FORCING49',f%snow,f%rain,f%snow_t,f%rain_t,f%heat,f%sublimation,f%retention,prior%water%liquid,prior%water%ice,prior%water%temperature
  if(stage==0)then
   open(newunit=unit,file='energy49-initial-phase.bin',status='new',access='stream',form='unformatted')
   call save_initial49(unit,initial);close(unit)
  endif
  if(stage>=2)then
   write(path,'(a,i0,a)')'energy49-phase-parent-',phase_parent_serial,'.bin';call save_phase49(path,phase)
  endif
  if(stage==1)then
   call write_energy08_request(phase_trace,r);call write_energy08_result(phase_trace,soil)
  endif
  flush(phase_trace)
 end subroutine
'''
 s=s.removesuffix('end module\n')+extra+'end module\n'
 # All physical meaning is in the replaced routines. Retained configure,
 # material, native outer framing and bare observer bodies have explicit names.
 target=ROOT/'app/soil_energy49/runtime.f90'
 if target.exists():assert H(target.read_bytes())==json.loads((ROOT/'tests/nomacro_energy49/RUNTIME_DERIVATION_V1.json').read_bytes())['new_sha256']
 target.write_text(s,encoding='utf-8',newline='\n')
 (ROOT/'tests/nomacro_energy49/RUNTIME_DERIVATION_V1.json').write_text(json.dumps(dict(old_source='app/soil_energy47/runtime.f90',old_sha256=H(original),new_sha256=H(target.read_bytes()),token_mapping=mapping,replaced_subroutines=changes,model_calls=0,qualified=False,original_water_numerical_bodies_changed=False,original_B1_body_changed=False,excluded_pair_actual_selections=0),indent=2,sort_keys=True)+'\n')
if __name__=='__main__':generate()
