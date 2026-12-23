"""Derive a separate E51 adapter, recording exact inherited framework edits."""
import hashlib,json,pathlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='5476bb991ea392778a8204a0bfd1eeba378b5076'
old=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy50/runtime_v2.f90'],cwd=ROOT);s=old.decode();changes=[]
mapping={'mod_primary_phase_energy50_v2':'mod_partial_drain_energy51','mod_phase_storage50_v2_owner':'mod_partial_phase51_owner','mod_phase_storage50_v2_codec':'mod_partial_phase51_codec','mod_persistent_phase_soil50':'mod_partial_phase_soil51',
 'phase_storage50_v2_context_t':'partial51_context_t','phase_storage50_v2_state_t':'partial51_state_t','phase_storage50_v2_trial_t':'partial51_trial_t',
 'phase_storage50_v2_stock':'partial51_energy','phase_storage50_v2_mass':'partial51_mass','encode_phase_storage50_v2':'encode_partial51','decode_phase_storage50_v2':'decode_partial51',
 'phase_mass_kg_m2':'phase_mass','water_exterior':'mass_exterior','initial_ice':'initial_mass'}
for n in ['attempt','seed','snow','route','finish','native','precheck_native','pending_native_probe','step','contact','top_donor','solve','skin','configure','context_request','day_path','snapshot','file_bytes','observe_phase','save_phase','save_initial']:mapping[n+'50_v2']=n+'51'
for n in ['OK','INPUT','CONTEXT','PREFIX','PARENT','ENERGY','WATER','MODE']:mapping['O50V2_'+n]='O51_'+('MASS'if n=='WATER'else n)
mapping['C50V2_OK']='C51_OK'
s=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:mapping.get(m[0],m[0]),s)
def change(a,b):
 global s
 assert a in s,a;changes.append(dict(old=a,new=b,count=s.count(a)));s=s.replace(a,b)
def method(name,body):
 pattern=r'^ subroutine '+name+r'\(.*?^ end subroutine\n';found=re.findall(pattern,s,re.M|re.S);assert len(found)==1,name
 change(found[0],body.rstrip()+chr(10))
change('SWAP5_ENERGY50_V2_','SWAP5_ENERGY51_');change('ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_PRIMARY_MASS_V2','ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1');change('energy50v2-','energy51-');change("'E50 ","'E51 ");change("'E50V2 ","'E51 ")
change(' use mod_bare_surface_energy15\n','');change(' use mod_bare_atmosphere_soil45\n','');change(' type(bare_surface15_forcing_t),save::current_water\n','')
change('save_phase51=>save,save_initial51=>initial_packet','save_phase51=>save')
change('initial_mass=0,initial_phase_t=0','initial_mass=0,initial_liquid=0,initial_phase_t=0')
change('read(u,*,iostat=ios)initial_mass,initial_phase_t,phase_properties%ice_cp,first_dt','read(u,*,iostat=ios)initial_mass,initial_liquid,initial_phase_t,phase_properties%ice_cp,first_dt')
change('[initial_mass,initial_phase_t,phase_properties%ice_cp,first_dt]','[initial_mass,initial_liquid,initial_phase_t,phase_properties%ice_cp,first_dt]')
change('initial_mass/=2000d0.or.initial_phase_t/=-5d0','initial_mass/=2000d0.or.initial_liquid/=140d0.or.initial_phase_t/=0d0')
method('seed51', ''' subroutine seed51()
  use variables,only:t1900
  use mod_snow,only:ssnow,slw
  type(soil_energy08_request_t)::r
  type(partial51_state_t)::candidate
  type(open_water33_state_t)::phase
  integer::status
  call configure51();if(pending)error stop 'E51 seed during pending day'
  call context_request51(r);call create_partial51(r,phase_properties,binding,context,status)
  if(status/=O51_OK)error stop 'E51 original context unavailable'
  if(import_pending)then
   if(import_clock/=t1900)error stop 'E51 native original clock join'
   call decode_partial51(context,import_words,candidate,status)
   if(status/=C51_OK)error stop 'E51 native full physical state refused'
   if(candidate%clock/=t1900.or.any(candidate%water/=r%water0).or.any(candidate%temperature/=r%temperature0))error stop 'E51 native physical join'
   if(import_origin+import_days/=t1900)error stop 'E51 native calendar join'
   if(abs(10*real(ssnow,real128)-candidate%phase_mass)>1.e-12_real128.or. &
    abs(10*real(slw,real128)-real(candidate%liquid,real128))>1.e-12_real128)error stop 'E51 native actual phase join'
   accepted=candidate;origin_clock=import_origin;days=import_days;import_pending=.false.;deallocate(import_words)
  elseif(.not.accepted%ready)then
   if(abs(10d0*ssnow-initial_mass)>1d-12.or.slw/=0d0)error stop 'E51 declared original total phase input join'
   phase=open_water33_state_t(pure_water31_state_t(initial_liquid,initial_mass-initial_liquid,initial_phase_t),.true.)
   call seed_partial51(context,r,phase,t1900,accepted,status)
   if(status/=O51_OK)error stop 'E51 explicit manufactured partition unavailable'
   slw=initial_liquid/10d0;origin_clock=t1900;days=0
  else
   if(accepted%clock/=t1900.or.any(accepted%water/=r%water0).or.any(accepted%temperature/=r%temperature0))error stop 'E51 duplicate seed mismatch'
  endif
  working=accepted
 end subroutine''')
change('restored_bare_demands=working%bare_ready','restored_bare_demands=.false.')
change('t=0d0 ! Inactive before E45 owns the actual skin. No incoming gross water here.', 't=0d0 ! Actual positive-liquid/ice coexistence donor, owned by E51.')
method('route51',''' subroutine route51()
  use mod_snow,only:gsnow,snrai,swsublim
  use mod_meteo,only:nraidt,peva,empreva,epond
  use variables,only:dt
  if(.not.pending.or.working%phase_mass<=real(working%liquid,real128))error stop 'E51 persistent ice required'
  if(any([gsnow,snrai,nraidt]/=0d0).or.swsublim/=0)error stop 'E51 unsupported precipitation route'
  if(any(.not.ieee_is_finite([peva,empreva,epond])).or.min(peva,empreva,epond)<0d0)error stop 'E51 original demand domain'
  dt=min(dt,first_dt);peva=0d0;empreva=0d0;epond=0d0
 end subroutine''')
method('attempt51',''' subroutine attempt51()
  use variables,only:dt,pond,runon,t1900
  use mod_snow,only:melt,subl
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  type(partial_phase51_proposal_t)::proposal
  type(open_water33_forcing_t)::of,active
  type(open_water33_result_t)::phase
  type(open_water33_state_t)::caloric
  type(atmosphere39_forcing_t)::a
  real(real128)::contact,qa
  integer::status,calls
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0.or.dt>first_dt)error stop 'E51 actual hydraulic interval'
  if(any([pond,runon,nraidt,nird]/=0d0))error stop 'E51 unowned hydraulic route'
  attempt_dt=dt;attempt_vapor=10d0*saved_peva*dt
  if(.not.ieee_is_finite(attempt_vapor).or.attempt_vapor<0d0.or. &
   real(attempt_vapor,real128)>=working%phase_mass-real(working%liquid,real128))error stop 'E51 unavailable ice for actual sublimation'
  call forcing51(dt,of,a);observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=-1
  call preview_partial51(context,working,of,a,contact51(dt),proposal,status)
  call inspect_partial_phase51(proposal,status,phase,active,contact,qa,calls)
  caloric=open_water33_state_t(pure_water31_state_t(working%liquid,real(working%phase_mass-real(working%liquid,real128),real64),0d0),.true.)
  call observe_phase51(phase_properties,caloric,active,phase,calls)
  if(status/=PS51_OK)error stop 'E51 actual attempted phase delivery unavailable'
  attempt_liquid=phase%liquid_export
  melt=attempt_liquid/(10d0*dt);subl=attempt_vapor/(10d0*dt)
 end subroutine
 subroutine forcing51(dt,of,a)
  use atmosphere_interface,only:tav
  real(real64),intent(in)::dt
  type(open_water33_forcing_t),intent(out)::of
  type(atmosphere39_forcing_t),intent(out)::a
  a=daily_atmosphere;a%shortwave_j_m2=a%shortwave_j_m2*dt;a%longwave_down_j_m2=a%longwave_down_j_m2*dt
  a%duration_seconds=86400d0*dt;a%air_contact_j_m2_K=a%air_contact_j_m2_K*dt;a%air_temperature_c=tav
  of=open_water33_forcing_t(0d0,0d0,0d0,15d0,0d0,attempt_vapor,7d0/93d0,.true.,.true.,.true.,'ACTUAL_ORIGINAL_PEVA_AND_DT51')
 end subroutine''')
oldfun=re.search(r'^ real\(real64\) function skin51\(\).*?^ end function\n',s,re.M|re.S)[0]
change(oldfun,''' real(real64) function skin51()result(t)
  if(.not.pending.or.working%steps<=day_start_steps)error stop 'E51 no accepted interval'
  t=0d0 ! Explicit positive-liquid/ice coexistence domain, not an unknown donor.
 end function
''')
method('solve51',''' subroutine solve51(r,result,dt)
  use variables,only:t1900,reva,runots,qtop,pond,runon
  use atmosphere_interface,only:tav
  type(soil_energy08_request_t),intent(inout)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in)::dt
  type(open_water33_forcing_t)::of
  type(atmosphere39_forcing_t)::a,bad_atmos
  type(partial51_trial_t)::direct,bad
  integer(int64),allocatable::direct_words(:),retry_words(:),discard(:)
  integer::status,u
  result=soil_energy08_result_t();result%status=O51_PREFIX;prospective=partial51_trial_t()
  if(.not.pending.or..not.working%ready)return
  if(any(.not.ieee_is_finite([t1900,dt,reva,runots,qtop,tav])).or.dt<=0d0.or.dt/=attempt_dt)return
  if(tav/=required_air.or.any([reva,runots,pond,runon]/=0d0).or.qtop>=0d0)return
  if(r%heat_into(1)/=0d0.or.r%gas_face(1)/=0d0)return
  r%water_face(1)=-qtop*dt;r%contact(1)=0d0;r%contact_t(1)=0d0;r%water_boundary_t(1)=0d0
  r%contact_available(1)=.false.;r%water_boundary_available(1)=.false.
  call forcing51(dt,of,a);observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=0
  if(working%steps+1==probe_step)then
   if(working%steps<=day_start_steps)error stop 'E51 probe requires earlier acceptance'
   stage=1
   call trial_partial51(context,working,r,of,a,contact51(dt),t1900,dt,direct,observe_soil51,observe_phase51)
   if(.not.direct%produced)error stop 'E51 direct valid phase probe unavailable'
   call snapshot51('energy51-probe-before.bin')
   bad_atmos=a;bad_atmos%shortwave_j_m2=1000000000d0;observed_atmosphere=bad_atmos;stage=2
   call trial_partial51(context,working,r,of,bad_atmos,contact51(dt),t1900,dt,bad,observe_soil51,observe_phase51)
   if(bad%produced.or.bad%status/=O51_PARENT.or.bad%parent_status/=PS51_PHASE.or.bad%phase_status/=OW33_THERMAL.or.bad%phase_calls/=1) &
    error stop 'E51 genuine excessive-enthalpy refusal required'
   call encode_partial51(context,bad%candidate,discard,status)
   if(status==C51_OK.or.size(discard)/=0)error stop 'E51 refused probe partial candidate'
   call snapshot51('energy51-probe-after.bin')
   if(file_bytes51('energy51-probe-before.bin')/=file_bytes51('energy51-probe-after.bin'))error stop 'E51 accepted or pending bytes mutated'
   stage=3;observed_atmosphere=a
  endif
  call trial_partial51(context,working,r,of,a,contact51(dt),t1900,dt,prospective,observe_soil51,observe_phase51)
  if(working%steps+1==probe_step.and.prospective%produced)then
   call encode_partial51(context,direct%candidate,direct_words,status)
   if(status/=C51_OK)error stop 'E51 direct encoding'
   call encode_partial51(context,prospective%candidate,retry_words,status)
   if(status/=C51_OK.or.size(direct_words)/=size(retry_words))error stop 'E51 retry shape'
   if(any(direct_words/=retry_words))error stop 'E51 direct retry differs without restore'
   open(newunit=u,file='energy51-probe-result.txt',status='new',action='write')
   write(u,'(a,4(1x,i0))')'REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT',working%steps+1,bad%status,bad%parent_status,bad%phase_status;close(u)
  endif
  if(.not.prospective%produced)then
   write(*,'(a,4(1x,i0),2(1x,es26.17e3))')'E51_ACTUAL_INTERVAL_REFUSAL',prospective%status,prospective%parent_status,prospective%phase_status,prospective%phase_calls,t1900,dt
   result%status=prospective%status;return
  endif
  result=prospective%physical%soil;r=prospective%physical%request
 end subroutine''')
method('step51',''' subroutine step51(r,result,clock,dt,status)
  use mod_snow,only:ssnow,slw,melt,subl
  use mod_meteo,only:peva,empreva,epond
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::result
  real(real64),intent(in)::clock,dt
  integer,intent(out)::status
  integer(int64),allocatable::words(:)
  integer::u
  character(100)::path
  status=O51_PREFIX
  if(.not.pending.or..not.prospective%produced.or..not.result%produced)return
  if(clock/=working%clock.or.prospective%candidate%clock/=clock+dt)return
  if(any(r%water0/=working%water).or.any(r%temperature0/=working%temperature))return
  if(any(r%water1/=prospective%candidate%water).or.any(result%temperature/=prospective%candidate%temperature))return
  if(r%contact(1)/=0d0.or.r%water_boundary_t(1)/=0d0.or..not.r%water_boundary_available(1))return
  if(r%heat_into(1)/=real(-prospective%physical%contact/10000,real64))return
  if(trace==0)open(newunit=trace,file='energy51-steps.txt',status='new',action='write')
  write(trace,'(a,4(1x,i0),2(1x,es26.17e3))')'STEP51',working%steps+1,1,prospective%phase_calls,days+1,clock,dt
  write(trace,'(a,8(1x,es26.17e3))')'ATMOS51',observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4,observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(trace,'(a,8(1x,es26.17e3))')'PORTS51',melt,subl,saved_peva,0d0,0d0,0d0,attempt_liquid,attempt_vapor
  write(trace,'(a,9(1x,es46.35e4))')'ORIGIN51',partial51_energy(context,working),partial51_energy(context,prospective%candidate), &
   prospective%exterior_energy,prospective%interval_energy,prospective%candidate%energy_origin,prospective%candidate%energy_exterior, &
   prospective%origin_energy,prospective%origin_mass,prospective%exterior_mass
  write(trace,'(a,4(1x,es46.35e4))')'PRIMARY51',working%phase_mass,prospective%candidate%phase_mass, &
   real(working%liquid,real128),real(prospective%candidate%liquid,real128)
  call write_energy08_request(trace,r);call write_energy08_result(trace,result);flush(trace)
  call encode_partial51(context,prospective%candidate,words,u)
  if(u/=C51_OK)error stop 'E51 accepted interval physical state refused'
  write(path,'(a,i0,a)')'energy51-step-',working%steps+1,'.bin'
  open(newunit=u,file=path,status='new',access='stream',form='unformatted');write(u)words;close(u)
  if(abs(prospective%physical%phase%liquid_export-attempt_liquid)>1d-12.or. &
   abs(prospective%physical%phase%vapor_export-attempt_vapor)>1d-12)error stop 'E51 actual hydraulic caloric transfer join'
  day_elapsed=day_elapsed+real(dt,real128);working=prospective%candidate
  ssnow=real(working%phase_mass/10,real64);slw=working%liquid/10d0
  if(working%phase_mass<=real(working%liquid,real128))error stop 'E51 persistent ice lost'
  peva=0d0;empreva=0d0;epond=0d0;restored_bare_demands=.false.;status=O51_OK
 end subroutine''')
change('real(working%phase%water%liquid,real128)','real(working%liquid,real128)')
change('real(accepted%phase%water%liquid,real128)','real(accepted%liquid,real128)')
change("  if(closed%bare_ready)error stop 'E51 unowned bare daily endpoint'\n",'')
change("'DAY50V2'","'DAY51'")
method('observe_phase51',''' subroutine observe_phase51(p,prior,f,phase,calls)
  type(pure_water31_properties_t),intent(in)::p
  type(open_water33_state_t),intent(in)::prior
  type(open_water33_forcing_t),intent(in)::f
  type(open_water33_result_t),intent(in)::phase
  integer,intent(in)::calls
  character(100)::path
  if(phase_trace==0)open(newunit=phase_trace,file='energy51-phase-parents.txt',status='new',action='write')
  phase_parent_serial=phase_parent_serial+1
  write(phase_trace,'(a,5(1x,i0))')'PHASE_PARENT51',phase_parent_serial,working%steps+1,stage,calls,phase%status
  write(phase_trace,'(a,11(1x,es26.17e3))')'PHASE_CONTEXT51',observed_clock,observed_dt,contact51(observed_dt), &
   observed_atmosphere%shortwave_j_m2,observed_atmosphere%longwave_down_j_m2,observed_atmosphere%duration_seconds, &
   observed_atmosphere%albedo,observed_atmosphere%emissivity,observed_atmosphere%sigma_j_m2_s_K4, &
   observed_atmosphere%air_contact_j_m2_K,observed_atmosphere%air_temperature_c
  write(phase_trace,'(a,13(1x,es26.17e3))')'PHASE_FORCING51',p%ice_cp,p%tmin,p%tmax,prior%water%liquid,prior%water%ice,prior%water%temperature, &
   f%snow,f%rain,f%snow_t,f%rain_t,f%heat,f%sublimation,f%retention
  write(phase_trace,'(5(l1,1x))')p%available,prior%temperature_available,f%available,f%snow_t_known,f%rain_t_known
  write(path,'(a,i0,a)')'energy51-phase-parent-',phase_parent_serial,'.bin';call save_phase51(path,phase);flush(phase_trace)
 end subroutine
 subroutine observe_soil51(r,soil)
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(in)::soil
  if(parent_unit==0)open(newunit=parent_unit,file='energy51-soil-parents.txt',status='new',action='write')
  parent_serial=parent_serial+1
  write(parent_unit,'(a,4(1x,i0))')'SOIL_PARENT51',parent_serial,working%steps+1,stage,soil%status
  call write_energy08_request(parent_unit,r);call write_energy08_result(parent_unit,soil);flush(parent_unit)
 end subroutine''')
assert not any(w in s for w in ['%bare_ready','%last_phase','%last_kind','%parent_calls','%physical_parent_status','%phase%water','O51_MODE','O51_WATER'])
change('bad_atmos%shortwave_j_m2=1000000000d0','bad_atmos%shortwave_j_m2=2000000000d0')
target=ROOT/'app/soil_energy51/runtime.f90';target.write_text(s,encoding='utf8',newline='\n')
record=dict(schema='E51_SEPARATE_ACTUAL_WATER_ADAPTER_DERIVATION_V1',literal_framework_source=BASE,original_path='app/soil_energy50/runtime_v2.f90',original_sha256=hashlib.sha256(old).hexdigest(),result_path='app/soil_energy51/runtime.f90',result_sha256=hashlib.sha256(s.encode()).hexdigest(),whole_identifier_mapping=mapping,ordered_edits_after_namespace=changes,source_before_derivation=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
(ROOT/'tests/nomacro_energy51/RUNTIME_DERIVATION_V1.json').write_text(json.dumps(record,indent=2)+chr(10));print('Separate E51 adapter derived; no compiler or model executed')
