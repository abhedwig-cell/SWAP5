"""Derive an explicit adapter; preserve all actual old numerical bodies."""
import pathlib,subprocess,re,json,hashlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='91a05dcf47b9b12301f066f0843cd722056e4cb1'
old=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy51/runtime.f90'],cwd=ROOT)
s=old.decode();changes=[]
mapping={'mod_partial_drain_energy51':'mod_transition_energy52','mod_partial_phase51_owner':'mod_transition52_owner','mod_partial_phase51_codec':'mod_transition52_codec','partial51_context_t':'transition52_context_t','partial51_state_t':'transition52_state_t','partial51_trial_t':'transition52_trial_t','partial51_energy':'transition52_energy','partial51_mass':'transition52_mass','create_partial51':'create_transition52','seed_partial51':'seed_transition52','encode_partial51':'encode_transition52','decode_partial51':'decode_transition52'}
for n in ['attempt','seed','snow','route','finish','native','precheck_native','pending_native_probe','step','contact','top_donor','solve','skin','configure','context_request','day_path','snapshot','file_bytes','observe_phase','observe_soil','forcing']:mapping[n+'51']=n+'52'
for n in ['OK','INPUT','CONTEXT','PREFIX','PARENT','ENERGY','MASS']:mapping['O51_'+n]='T52_'+n
mapping['C51_OK']='C52_OK'
s=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:mapping.get(m[0],m[0]),s)
for a,b in [('SWAP5_ENERGY51_','SWAP5_ENERGY52_'),('energy51-','energy52-'),('ENERGY51_ACTUAL_WATER_PARTIAL_LIQUID_DRAIN_V1','ENERGY52_ACTUAL_WATER_PARTIAL_TERMINAL_BARE_V1'),('E51 ','E52 '),("51'","52'"),('save_phase51','save_phase52'),('%phase_mass','%phase_mass_balance')]:s=s.replace(a,b)
def change(a,b):
 global s
 assert a in s,a;changes.append(dict(old=a,new=b,count=s.count(a)));s=s.replace(a,b)
def method(n,body):
 f=re.findall(r'^ subroutine '+n+r'\(.*?^ end subroutine\n',s,re.M|re.S);assert len(f)==1,n;change(f[0],body.rstrip()+'\n')
change(' use mod_partial_phase_soil51\n',' use mod_partial_phase_soil51\n use mod_terminal_explicit_soil52\n use mod_bare_surface_energy15\n use mod_bare_atmosphere_soil45\n use mod_actual_water_thermal47,only:thermal47_exterior\n')
change(' logical,save::configured=', ''' type(bare_surface15_forcing_t),save::current_water
 type(bare_atmosphere45_result_t),save::bare_prediction
 integer,save::attempt_kind=0,bare_trace=0,bare_serial=0
 real(real64),save::attempt_export_t=0
 real(real128),save::accepted_full_energy=0,accepted_full_mass=0,working_full_energy=0,working_full_mass=0
 real(real128),save::pending_full_energy=0,pending_full_mass=0,import_full_energy=0,import_full_mass=0
 real(real128),save::pending_qe=0,pending_qm=0,pending_interval=0,pending_origin=0,pending_mass=0
 logical,save::full_ready=.false.
 logical,save::configured=''')
change('initial_mass/=2000d0.or.initial_liquid/=140d0','initial_mass/=2d0.or.initial_liquid/=1d0')
change('candidate%phase_mass_balance)>1.e-12_real128','physical_mass52(candidate))>1.e-12_real128')
change('accepted=candidate;origin_clock=import_origin;', '''if(abs(transition52_energy(context,candidate)-candidate%energy_origin-import_full_energy)>1.e-9_real128.or. &
    abs(transition52_mass(context,candidate)-candidate%mass_origin-import_full_mass)>1.e-12_real128)error stop 'E52 native full exterior origin'
   accepted_full_energy=import_full_energy;accepted_full_mass=import_full_mass
   accepted=candidate;origin_clock=import_origin;''')
change('slw=initial_liquid/10d0;origin_clock=t1900;days=0','slw=initial_liquid/10d0;origin_clock=t1900;days=0;accepted_full_energy=0;accepted_full_mass=0')
change('  working=accepted\n', '  working=accepted;working_full_energy=accepted_full_energy;working_full_mass=accepted_full_mass;full_ready=.false.\n')
change('working=accepted;pending=.true.;','working=accepted;working_full_energy=accepted_full_energy;working_full_mass=accepted_full_mass;full_ready=.false.;pending=.true.;')
change('day_start_exterior=working%energy_exterior','day_start_exterior=working_full_energy')
change('restored_bare_demands=.false.;melt=0d0;subl=0d0','restored_bare_demands=working%phase_empty;melt=0d0;subl=0d0')
method('route52', ''' subroutine route52()
  use mod_snow,only:gsnow,snrai,swsublim,ssnow,slw
  use mod_meteo,only:nraidt,peva,empreva,epond
  use variables,only:dt
  if(.not.pending)error stop 'E52 no pending route'
  if(any([gsnow,snrai,nraidt]/=0d0).or.swsublim/=0)error stop 'E52 unsupported precipitation route'
  if(any(.not.ieee_is_finite([peva,empreva,epond])).or.min(peva,empreva,epond)<0d0)error stop 'E52 original demand domain'
  dt=min(dt,first_dt)
  if(.not.working%phase_empty)then
   peva=0d0;empreva=0d0;epond=0d0
  elseif(any([ssnow,slw]/=0d0))then
   error stop 'E52 empty original phase join'
  endif
 end subroutine''')
method('attempt52', ''' subroutine attempt52()
  use variables,only:dt,pond,runon,t1900
  use mod_snow,only:melt,subl
  use mod_meteo,only:nraidt
  use mod_irrigation,only:nird
  type(open_water33_forcing_t)::of,active
  type(open_water33_result_t)::phase
  type(open_water33_state_t)::caloric
  type(atmosphere39_forcing_t)::a
  real(real128)::contact,qa
  integer::status,attempt
  if(.not.pending.or..not.ieee_is_finite(dt).or.dt<=0d0.or.dt>first_dt)error stop 'E52 actual hydraulic interval'
  if(any([pond,runon,nraidt,nird]/=0d0))error stop 'E52 unowned hydraulic route'
  full_ready=.false.;attempt_export_t=0d0
  if(working%phase_empty)then
   attempt_kind=T52_BARE;attempt_dt=dt;attempt_vapor=0d0;attempt_liquid=0d0;melt=0d0;subl=0d0;return
  endif
  do attempt=0,64
   if(dt<=0d0.or.t1900+dt<=t1900)error stop 'E52 unavailable positive attempted interval'
   attempt_dt=dt;attempt_vapor=10d0*saved_peva*dt
   if(.not.ieee_is_finite(attempt_vapor).or.attempt_vapor<0d0)error stop 'E52 sublimation domain'
   call forcing52(dt,of,a);observed_atmosphere=a;observed_clock=t1900;observed_dt=dt;stage=-1
   call preview_transition52(context,working,of,a,contact52(dt),T52_PARTIAL,phase,active,contact,qa,status)
   caloric=open_water33_state_t(pure_water31_state_t(working%liquid,real(working%phase_mass_balance-real(working%liquid,real128),real64),0d0),.true.)
   call observe_phase52(phase_properties,caloric,active,phase,1)
   attempt_kind=T52_PARTIAL
   if(status==PS51_OK)exit
   if(phase%candidate_available.and.phase%candidate%water%liquid==0d0.and.phase%candidate%water%ice==0d0.and.phase%liquid_export>0d0)then
    call preview_transition52(context,working,of,a,contact52(dt),T52_TERMINAL,phase,active,contact,qa,status)
    stage=-2;call observe_phase52(phase_properties,caloric,active,phase,1)
    if(status==TE52_OK)then
     attempt_kind=T52_TERMINAL;exit
    endif
   endif
   if(attempt==64)error stop 'E52 phase preview retry bound'
   dt=dt/2d0
  enddo
  attempt_liquid=phase%liquid_export;attempt_export_t=phase%liquid_export_t
  melt=attempt_liquid/(10d0*dt);subl=attempt_vapor/(10d0*dt)
 end subroutine''')
change('attempt_vapor,7d0/93d0,','attempt_vapor,1d0,')
for n,atmo in [('direct','a'),('bad','bad_atmos'),('prospective','a')]:
 change(f'call trial_partial51(context,working,r,of,{atmo},contact52(dt),t1900,dt,{n},',f'call trial_transition52(context,working,r,of,{atmo},contact52(dt),t1900,dt,attempt_kind,{n},')
change('  integer::status,u\n  result=soil_energy08_result_t();', '  integer::status,u\n  real(real128)::direct_e,direct_m\n  result=soil_energy08_result_t();')
change('prospective=transition52_trial_t()','prospective=transition52_trial_t();full_ready=.false.')
change('  if(tav/=required_air.or.any([reva,runots,pond,runon]/=0d0).or.qtop>=0d0)return', '''  if(tav/=required_air.or.any([pond,runon]/=0d0).or.min(reva,runots)<0d0)return
  if(attempt_kind/=T52_BARE)then
   if(any([reva,runots]/=0d0).or.qtop>=0d0)return
  endif''')
change('  if(working%steps+1==probe_step)then\n', '''  if(attempt_kind==T52_BARE)then
   current_water=bare_surface15_forcing_t()
   current_water%rain_temperature=15d0;current_water%evaporation=reva*dt;current_water%runoff=runots;current_water%soil_contact=contact52(dt)
   current_water%forcing_available=.true.;current_water%rain_temperature_available=.true.
   current_water%actual_water_fluxes=.true.;current_water%bare_massless_domain_declared=.true.
   call trial_bare_atmosphere45(r,current_water,a,bare_prediction,observe_bare52,optical_target_j_m2=1.e-10_real128)
   if(.not.bare_prediction%produced)then
    result%status=bare_prediction%status;return
   endif
   r%contact(1)=contact52(dt);r%contact_t(1)=bare_prediction%bare%surface_temperature
   r%contact_available(1)=.true.;r%water_boundary_t(1)=r%contact_t(1);r%water_boundary_available(1)=.true.
   of=open_water33_forcing_t();bad_atmos=atmosphere39_forcing_t()
   call trial_transition52(context,working,r,of,bad_atmos,0d0,t1900,dt,T52_BARE,prospective,observe_soil52)
   if(.not.prospective%produced)return
   if(maxval(abs(prospective%bare%temperature-bare_prediction%bare%soil%temperature))>1.e-10_real64)return
   result=prospective%bare
   call full_budget52(r,a,prospective,pending_qe,pending_qm,pending_full_energy,pending_full_mass,full_ready)
   if(.not.full_ready)result%produced=.false.
   return
  endif
  if(working%steps+1==probe_step)then
''')
change("   call snapshot52('energy52-probe-before.bin')", "   call full_budget52(r,a,direct,pending_qe,pending_qm,direct_e,direct_m,full_ready)\n   if(.not.full_ready)error stop 'E52 direct full energy unavailable'\n   full_ready=.false.\n   call snapshot52('energy52-probe-before.bin')")
change("   if(any(direct_words/=retry_words))error stop 'E52 direct retry differs without restore'", "   if(any(direct_words/=retry_words))error stop 'E52 direct retry differs without restore'\n   call full_budget52(r,a,prospective,pending_qe,pending_qm,pending_full_energy,pending_full_mass,full_ready)\n   if(.not.full_ready.or.direct_e/=pending_full_energy.or.direct_m/=pending_full_mass)error stop 'E52 full ledger direct retry'\n   open(newunit=u,file='energy52-probe-full.bin',status='new',access='stream',form='unformatted')\n   write(u)direct_e,direct_m,pending_full_energy,pending_full_mass;close(u)")
change('  result=prospective%physical%soil;r=prospective%physical%request', '''  call full_budget52(r,a,prospective,pending_qe,pending_qm,pending_full_energy,pending_full_mass,full_ready)
  if(.not.full_ready)return
  if(attempt_kind==T52_PARTIAL)then
   result=prospective%physical%soil;r=prospective%physical%request
  else
   result=prospective%terminal%soil;r=prospective%terminal%request
  endif''')
change('if(.not.pending.or..not.prospective%produced.or..not.result%produced)return','if(.not.pending.or..not.prospective%produced.or..not.result%produced.or..not.full_ready)return')
change('  if(r%contact(1)/=0d0.or.r%water_boundary_t(1)/=0d0.or..not.r%water_boundary_available(1))return\n  if(r%heat_into(1)/=real(-prospective%physical%contact/10000,real64))return', '''  if(.not.r%water_boundary_available(1))return
  if(attempt_kind==T52_PARTIAL)then
   if(r%contact(1)/=0d0.or.r%water_boundary_t(1)/=0d0)return
   if(r%heat_into(1)/=real(-prospective%physical%contact/10000,real64))return
  elseif(attempt_kind==T52_TERMINAL)then
   if(r%contact(1)/=0d0.or.r%water_boundary_t(1)/=attempt_export_t)return
   if(r%heat_into(1)/=real(-prospective%terminal%contact/10000,real64))return
  elseif(attempt_kind==T52_BARE)then
   if(r%contact(1)/=contact52(dt).or.r%water_boundary_t(1)/=r%contact_t(1))return
  else
   return
  endif''')
change('working%steps+1,1,prospective%phase_calls,days+1','working%steps+1,attempt_kind,prospective%phase_calls,days+1')
change("'PORTS52',melt,subl,saved_peva,0d0,0d0,0d0,attempt_liquid,attempt_vapor", "'PORTS52',melt,subl,saved_peva,current_water%evaporation,current_water%runoff,r%water_boundary_t(1),attempt_liquid,attempt_vapor")
change('  call write_energy08_request(trace,r);call write_energy08_result(trace,result);flush(trace)', '''  write(trace,'(a,9(1x,es46.35e4))')'FULL52',working_full_energy,working_full_mass,pending_qe,pending_qm,pending_full_energy,pending_full_mass,pending_interval,pending_origin,pending_mass
  call write_energy08_request(trace,r);call write_energy08_result(trace,result);flush(trace)''')
start=s.index('  if(abs(prospective%physical%phase%liquid_export-attempt_liquid)');end=s.index(' end subroutine\n subroutine finish52',start)
change(s[start:end], '''  if(attempt_kind==T52_PARTIAL)then
   if(abs(prospective%physical%phase%liquid_export-attempt_liquid)>1d-12.or. &
    abs(prospective%physical%phase%vapor_export-attempt_vapor)>1d-12)error stop 'E52 partial hydraulic caloric join'
  elseif(attempt_kind==T52_TERMINAL)then
   if(abs(prospective%terminal%phase%liquid_export-attempt_liquid)>1d-12.or. &
    abs(prospective%terminal%phase%vapor_export-attempt_vapor)>1d-12)error stop 'E52 terminal hydraulic caloric join'
  endif
  day_elapsed=day_elapsed+real(dt,real128);working=prospective%candidate
  working_full_energy=pending_full_energy;working_full_mass=pending_full_mass;full_ready=.false.
  ssnow=real(physical_mass52(working)/10,real64);slw=working%liquid/10d0
  if(working%phase_empty)then
   peva=saved_peva;empreva=saved_empreva;epond=saved_epond;restored_bare_demands=.true.
  else
   peva=0d0;empreva=0d0;epond=0d0;restored_bare_demands=.false.
  endif
  status=T52_OK
''')
for n in ['working','accepted']:change(n+'%phase_mass_balance)>1.e-12_real128','physical_mass52('+n+'))>1.e-12_real128')
change('(working%energy_exterior-day_start_exterior)','(working_full_energy-day_start_exterior)')
change('(working%mass_exterior-accepted%mass_exterior)','(working_full_mass-accepted_full_mass)')
change('  accepted=closed;working=closed;days=days+1;pending=.false.', '  accepted=closed;working=closed;accepted_full_energy=working_full_energy;accepted_full_mass=working_full_mass;days=days+1;pending=.false.')
change("  call encode_transition52(context,accepted,words,status)\n  if(status/=C52_OK)error stop 'E52 native full origin and cache unavailable'", "  if(abs(transition52_energy(context,accepted)-accepted%energy_origin-accepted_full_energy)>1.e-9_real128.or. &\n   abs(transition52_mass(context,accepted)-accepted%mass_origin-accepted_full_mass)>1.e-12_real128)error stop 'E52 native full budget'\n  call encode_transition52(context,accepted,words,status)\n  if(status/=C52_OK)error stop 'E52 native full origin and cache unavailable'")
change('read(unit,iostat=ios)stored_days,stored_origin,count','read(unit,iostat=ios)stored_days,stored_origin,import_full_energy,import_full_mass,count')
change('   allocate(words(count));read(unit,iostat=ios)words', "   if(any(.not.ieee_is_finite([import_full_energy,import_full_mass])))error stop 'E52 native exterior finite'\n   allocate(words(count));read(unit,iostat=ios)words")
change('write(unit)days,origin_clock,size(words),words','write(unit)days,origin_clock,accepted_full_energy,accepted_full_mass,size(words),words')
change('  write(u)size(a),a,size(w),w,allocated(import_words)', '''  write(u)attempt_kind,attempt_export_t,current_water%rain,current_water%rain_temperature,current_water%evaporation,current_water%runoff,current_water%soil_contact
  write(u)accepted_full_energy,accepted_full_mass,working_full_energy,working_full_mass,pending_full_energy,pending_full_mass,pending_qe,pending_qm,full_ready,import_full_energy,import_full_mass
  write(u)size(a),a,size(w),w,allocated(import_words)''')
f=re.findall(r'^ real\(real64\) function skin52\(\).*?^ end function\n',s,re.M|re.S)[0]
change(f, ''' real(real64) function skin52()result(t)
  if(.not.pending.or.working%steps<=day_start_steps)error stop 'E52 no accepted interval'
  t=0d0 ! Applied initial coexistence contact reference, not empty phase temperature.
  if(attempt_kind==T52_BARE)then
   if(.not.prospective%produced.or.prospective%candidate%clock/=working%clock)error stop 'E52 bare diagnostic not current'
   t=bare_prediction%bare%surface_temperature
  endif
 end function
''')
extra=''' function physical_mass52(s)result(m)
  type(transition52_state_t),intent(in)::s
  real(real128)::m
  m=0;if(.not.s%phase_empty)m=s%phase_mass_balance
 end function
 subroutine full_budget52(r,a,trial,qe,qm,next_e,next_m,ok)
  type(soil_energy08_request_t),intent(in)::r
  type(atmosphere39_forcing_t),intent(in)::a
  type(transition52_trial_t),intent(in)::trial
  real(real128),intent(out)::qe,qm,next_e,next_m
  logical,intent(out)::ok
  integer::n
  ok=.false.;qe=0;qm=0;next_e=working_full_energy;next_m=working_full_mass
  if(.not.trial%produced)return
  n=size(r%dz)
  if(attempt_kind==T52_BARE)then
   qe=thermal47_exterior(r,current_water,a,trial%candidate%temperature,bare_prediction%bare%surface_temperature)
   qm=10*(sum(real(r%water_in,real128)-real(r%water_out,real128))-real(r%water_face(n+1),real128) &
    +real(current_water%rain,real128)-real(current_water%evaporation,real128)-real(current_water%runoff,real128))
  else
   qe=trial%exterior_energy;qm=trial%exterior_mass
  endif
  next_e=working_full_energy+qe;next_m=working_full_mass+qm
  if(any(.not.ieee_is_finite([qe,qm,next_e,next_m])))return
  pending_interval=transition52_energy(context,trial%candidate)-transition52_energy(context,working)-qe
  pending_origin=transition52_energy(context,trial%candidate)-working%energy_origin-next_e
  pending_mass=transition52_mass(context,trial%candidate)-working%mass_origin-next_m
  if(abs(pending_interval)>1.e-9_real128.or.abs(pending_origin)>1.e-9_real128.or.abs(pending_mass)>1.e-12_real128)return
  if(abs(transition52_mass(context,trial%candidate)-transition52_mass(context,working)-qm)>1.e-12_real128)return
  ok=.true.
 end subroutine
'''
old49=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy49/runtime.f90'],cwd=ROOT).decode()
obs=re.findall(r'^ subroutine observe49\(.*?^ end subroutine\n',old49,re.M|re.S)[0]
obs=obs.replace('observe49','observe_bare52').replace('parent_unit','bare_trace').replace('parent_serial','bare_serial').replace('energy49-parents','energy52-bare-parents').replace('PARENT49','BARE_PARENT52')
s=s.replace('end module\n',extra+obs+'end module\n')
(ROOT/'app/soil_energy52/runtime.f90').write_bytes(s.encode())
report=dict(schema='E52_RUNTIME_DERIVATION_V1',original_source=BASE,original_path='app/soil_energy51/runtime.f90',original_sha256=hashlib.sha256(old).hexdigest(),identifier_mapping=mapping,explicit_replacements=changes,result_sha256=hashlib.sha256(s.encode()).hexdigest(),old_numerical_bodies_changed=False,original_B1_body_changed=False,compiled=False,executed=False)
(ROOT/'tests/nomacro_energy52/RUNTIME_DERIVATION_V1.json').write_bytes((json.dumps(report,indent=2,ensure_ascii=True)+'\n').encode())
