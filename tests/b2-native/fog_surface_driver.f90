program fog_surface_driver
 use iso_fortran_env,only:real64
 use mod_b2_shared_surface_energy
 use mod_b2_surface_phase_pool
 use mod_b2_air_condensate_export
 use mod_b2_saturation_vapor
 implicit none
 type(b2_surface_request_t)::r,control
 type(b2_surface_result_t)::y,old,seeded
 type(b2_phase_pool_parameters_t)::p
 type(b2_phase_pool_state_t)::ground0
 type(b2_phase_pool_forcing_t)::ground_forcing
 type(b2_phase_pool_result_t)::ground1
 real(real64)::q0,qa,qg,ea,es,c,hc,hv,hva,lo,hi,mid,res,external,land,hg,initial,final,g_loss
 integer::st,i,j,trace_unit,ios,branch,certificate_status
 logical::certified,found
 character(1024)::line
 character(64)::label
 p%phase%available=.true.;p%phase%owner='focused native stationary air graph'
 p%phase%ice_cp=2100;p%phase%tmin=-50;p%phase%tmax=50
 p%retention=.05d0;p%pond_capacity=100;p%snow_density=200;p%ice_density=917;p%water_density=1000
 p%snow_k=.25d0;p%ice_k=2.2d0;p%water_k=.6d0
 r%air_phase_parameters=p;r%air_condensate_export=.true.;r%saturation_model=2
 r%experimental_enabled=.true.;r%caloric_mode=.true.;r%caloric_inputs_available=.true.
 r%ground_phase_active=.true.;r%ground_ice=.true.;r%ground_vapor_capacity_mm=10
 r%seconds=60;r%sw_down=0;r%lw_down=300;r%ra=100;r%rb=60;r%rf=100
 r%hydraulic%active_nodes=1;r%hydraulic%pressure_head=[-500d0];r%hydraulic%water_content=[.3d0]
 r%root_donor_c=[-2d0]
 do i=1,3
  if(i==1.or.i==3)then
   r%air_c=4;r%ground_temperature_c=0
  else
   r%air_c=-4;r%ground_temperature_c=-10
  endif
  call b2_saturation_specific_humidity(2,r%air_c,r%pressure_pa,r%air_c<0,r%air_q,st)
  if(st/=0)error stop 'native reference saturation'
  if(i==3)then
   ! Independent construction of a genuine mixed fog root atTnode0,chi.35.
   call b2_saturation_specific_humidity(2,0d0,r%pressure_pa,.false.,q0,st)
   call observe_b2_condensate_enthalpy(p,0d0,.35d0,hc,hv,st)
   hva=2501000d0+1819*r%air_c
   ea=r%air_density*(q0-r%air_q)/r%ra
   lo=-6;hi=-3
   do j=1,60
    mid=(lo+hi)/2
    call b2_saturation_specific_humidity(2,mid,r%pressure_pa,.true.,qg,st)
    es=r%air_density*(qg-q0)/r%rf;c=es-ea
    res=r%air_density*1005*(mid/r%rf+r%air_c/r%ra)+es*hv-ea*hva-c*hc
    if(res<0)then
     lo=mid
    else
     hi=mid
    endif
   enddo
   r%ground_temperature_c=mid
  endif
  control=r;control%air_condensate_export=.false.
  call trial_b2_shared_surface(control,old)
  if(old%produced)error stop 'fixture must prove genuine old supersaturation'
  call trial_b2_shared_surface(r,y)
  print *, 'FOG_RESULT',i,y%produced,y%status,y%solver_reason,y%temperature,y%node_q, &
   y%condensate_air_mm,y%condensate_air_liquid_mm,y%condensate_air_ice_mm,y%residual
  if(.not.y%produced)error stop 'native closed atmospheric condensate graph'
  call trial_b2_shared_surface_from_previous(r,y,seeded)
  if(.not.seeded%produced.or..not.seeded%previous_seed_accepted)error stop 'native fog previous coordinate'
  if(maxval(abs(seeded%residual))>=1d-5.or.seeded%condensate_air_mm<=0)error stop 'seeded fog original gates'
  if(maxval(abs(seeded%temperature-y%temperature))>1d-5)error stop 'seeded fog different root'
  if(i==3.and.(seeded%temperature(4)/=0.or.min(seeded%condensate_air_liquid_mm,seeded%condensate_air_ice_mm)<=0)) &
   error stop 'native mixed air enthalpy coordinate lost'
  if(any(seeded%air_condensate%phase%caloric%m1/=0))error stop 'seed created atmospheric inventory'
  if(i==1)then
   control=r;control%air_q=.001d0
   call trial_b2_shared_surface(control,old)
   if(.not.old%produced.or.old%condensate_air_mm/=0)error stop 'clear transition fixture'
   call trial_b2_shared_surface_from_previous(control,y,seeded)
   if(.not.seeded%produced.or.seeded%previous_seed_accepted.or.seeded%condensate_air_mm/=0) &
    error stop 'wrong previous fog branch admitted'
   if(any(old%temperature/=seeded%temperature).or.old%node_q/=seeded%node_q)error stop 'fog fallback changed reference'
  endif
  if(y%condensate_air_mm<=0)error stop 'active export mass'
  if(maxval(abs(y%residual))>=1d-5)error stop 'original raw gate'
  call b2_saturation_specific_humidity(2,y%temperature(4),r%pressure_pa,y%temperature(4)<0,q0,st)
  if(abs(q0-y%node_q)>1d-16)error stop 'saturation complementarity'
  land=y%interception_mm+y%soil_mm+y%transpiration_mm-y%dew_mm
  if(abs(land-y%reference_vapor_mm-y%condensate_air_mm)>1d-10)error stop 'independent land/atmosphere water'
  if(abs(y%surface_sensible_w_m2+sum(y%vapor_surface_w_m2)-y%h-y%vapor_air_w_m2- &
   y%condensate_air_w_m2)>1d-5)error stop 'independent node material enthalpy'
  if(any(y%air_condensate%phase%caloric%m1/=0))error stop 'hidden atmospheric stock'
  ! Close a real native ground PW31 store at its prescribed boundary T.
  ! Its physical nonadvective heat minus native phase demand is heat to the
  ! deeper external substrate; no copied soil heat solver is used.
  ground0=b2_phase_pool_state_t();ground0%water%ice=10
  ground0%water%temperature=r%ground_temperature_c
  hg=-333580d0+2100*r%ground_temperature_c;initial=10*hg
  ground_forcing=b2_phase_pool_forcing_t()
  ground_forcing%vapor_export=y%soil_mm;ground_forcing%vapor_donor_c=y%temperature(4)
  ground_forcing%heat_j_m2=y%vapor_surface_w_m2(3)*r%seconds-y%soil_mm*hg
  call trial_b2_surface_phase_pool(p,ground0,ground_forcing,ground1)
  if(.not.ground1%produced)error stop 'actual native ground caloric owner'
  if(abs(ground1%candidate%water%temperature-r%ground_temperature_c)>1d-9)error stop 'ground phase T'
  final=ground1%candidate%water%liquid*4180*ground1%candidate%water%temperature+ &
   ground1%candidate%water%ice*(-333580d0+2100*ground1%candidate%water%temperature)
  g_loss=y%ground_nonadvective_w_m2-ground_forcing%heat_j_m2/r%seconds
  external=r%seconds*(y%rn-y%h-y%vapor_air_w_m2-y%condensate_air_w_m2-g_loss)
  if(abs(final-initial-external)>.001d0)error stop 'independent whole ground/air exterior caloric ledger'
  if(abs(ground1%candidate%water%liquid+ground1%candidate%water%ice-10+ &
   y%reference_vapor_mm+y%condensate_air_mm)>1d-10)error stop 'independent whole water ledger'
  open(newunit=trace_unit,status='scratch',action='readwrite')
  call trace_b2_saturated_air_reduction(r,trace_unit,y%temperature)
  rewind(trace_unit);found=.false.
  do
   read(trace_unit,'(a)',iostat=ios)line
   if(ios/=0)exit
   if(index(line,'SATURATED_NODE_REDUCTION_RESULT ')>0)then
    read(line,*)label,branch,certified,certificate_status
    if(certified.and.certificate_status==0)found=.true.
   endif
  enddo
  close(trace_unit)
  if(.not.found)error stop 'native reduced graph failed known full root'
  if(i==1.and.y%condensate_air_ice_mm/=0)error stop 'warm fog ice'
  if(i==2.and.y%condensate_air_liquid_mm/=0)error stop 'cold fog liquid'
  if(i==3)then
   if(y%temperature(4)/=0.or.min(y%condensate_air_liquid_mm,y%condensate_air_ice_mm)<=0) &
    error stop 'native mixed fog plateau'
   if(abs(y%condensate_air_ice_mm/y%condensate_air_mm-.35d0)>1d-7)error stop 'native mixed chi'
  endif
 enddo
 r%air_q=r%air_q*.5d0
 control=r;control%air_condensate_export=.false.
 call trial_b2_shared_surface(control,old)
 call trial_b2_shared_surface(r,y)
 if(.not.old%produced.or..not.y%produced.or.y%condensate_air_mm/=0)error stop 'clear air zero branch'
 if(any(y%temperature/=old%temperature).or.y%node_q/=old%node_q.or.y%soil_mm/=old%soil_mm.or. &
  y%vapor_air_w_m2/=old%vapor_air_w_m2)error stop 'clear air changed arithmetic'
 control=r;control%saturation_model=1
 call trial_b2_shared_surface(control,y)
 if(y%produced)error stop 'unsupported saturation/export pairing'
 control=r;deallocate(control%air_phase_parameters)
 call trial_b2_shared_surface(control,y)
 if(y%produced)error stop 'unbound native phase owner'
 print '(a)','B2_NATIVE_CLOSED_AIR_CONDENSATE_GRAPH=PASS'
end program
