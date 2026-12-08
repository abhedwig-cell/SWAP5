! Explicit opt-in physical-model extension, outside the legacy and E08 kernels.
! GNU wrapping leaves the original temperature.o and every B1 source byte intact.
module mod_energy14_original_temperature
 use iso_c_binding,only:c_int
 implicit none
 private
 integer,parameter,public::E14_OK=0,E14_DOMAIN=101,E14_MATERIAL=102,E14_LOOKUP=103,E14_RESULT=104,E14_CACHE=105
 public::energy14_try_temperature
 contains
subroutine energy14_try_temperature(task,trial_status)
 use iso_c_binding,only:c_int
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soiltemperature,only:tsoil,heacon,heacap,tetop,tebot,fquartz,fclay,forg,swtopbhea,swbotbhea
 use mod_soiltemperature,only:tgtoptab,ntgtoptab,ipos_qtop
 use mod_soiltemperature,only:tembottab,ntembottab,ipos_tebot
 use mod_soiltemperature,only:temtoptab,ntemtoptab,ipos_tetop
 use mod_grid,only:numnod,dz,disnod,layer
 use mod_swap_base,only:swcalt,swmacro
 use mod_snow,only:ssnow
 use mod_frost,only:rfcp
 use variables,only:theta,thetm1,thetas,t1900,dt,q,qtop,qrot,qimmob
 use mod_drain,only:qdra,nrlevs
 use mod_irrigation,only:qssdi
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters,LMSS_OK
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_original_surface16,only:trial_original_surface16,E16_DOMAIN
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t,bare_surface15_result_t
 use mod_restricted_soil_temperature,only:soil_temperature_parameters_t, &
  initialize_soil_temperature_parameters,evaluate_soil_temperature_material,SOIL_TEMP_OK
 implicit none
 integer(c_int),intent(in)::task
 integer(c_int),intent(out)::trial_status
 real(real64)::saved_tsoil(size(tsoil)),saved_heacon(size(heacon)),saved_heacap(size(heacap))
 real(real64)::saved_tetop,saved_tebot
 integer::saved_qtop,saved_tetop_pos,saved_tebot_pos
 type(soil_energy08_request_t)::r
 type(soil_energy08_result_t)::result
 type(bare_surface15_forcing_t)::surface_forcing
 type(bare_surface15_result_t)::surface_result
 real(real64)::surface_atmosphere(3),surface_contact
 type(soil_temperature_parameters_t)::thermal_material
 real(real64)::old(numnod),solid,incoming,root_in,drain_in,irrig_in,change
 real(real64)::heat_flux
 real(real64)::constraint_temperature,original_first_temperature,surface_temperature
 real(real64)::material_cp(numnod),material_k(numnod),bottom_temperature
 real(real64),save::donor_t(6),reservoir_t(2)
 integer,save::trace=0,boundary_mode=0
 integer,save::boundary_trace=0
 integer,save::bottom_trace=0
 integer,save::constraint_trace=0
 logical,save::configured=.false.,enabled=.false.,surface_enabled=.false.
 integer,save::surface_trace=0
 integer::i,unit,ios,status
 integer::heat_cursor
 integer::bottom_cursor
 integer::surface_cursor
 character(len=2048)::path
 character(len=64)::selection,header
 interface
  subroutine original_temperature(t)bind(C,name='__real___mod_soiltemperature_MOD_soiltemperature')
   import c_int
   integer(c_int),intent(in)::t
  end subroutine
 end interface
 trial_status=E14_OK
 if(.not.configured)then
  call get_environment_variable('SWAP5_ENERGY08',selection)
  enabled=trim(selection)=='1';configured=.true.
  call get_environment_variable('SWAP5_ENERGY16',selection)
  surface_enabled=trim(selection)=='1'
  if(surface_enabled.and..not.enabled)error stop 'Energy16 requires explicit Energy08 bridge selection'
  if(enabled)then
   call get_environment_variable('SWAP5_ENERGY08_CONFIG',path,status=ios)
   if(ios/=0.or.len_trim(path)==0)error stop 'Explicit energy08 forcing contract is required'
   open(newunit=unit,file=trim(path),status='old',action='read',iostat=ios)
   if(ios/=0)error stop 'Energy08 forcing contract cannot be opened'
   read(unit,'(a)',iostat=ios)header
   if(ios/=0)error stop 'Missing explicit energy forcing model'
   if(surface_enabled)then
    if(trim(header)/='ENERGY16_BARE_SURFACE_V1')error stop 'Energy16 requires its explicit gross-inlet forcing model'
   else
    if(trim(header)/='ENERGY08_LOCAL_DISPLACEMENT_V1')error stop 'Unknown energy08 forcing model'
   end if
   read(unit,*,iostat=ios)boundary_mode
   if(ios/=0.or.(boundary_mode/=0.and.boundary_mode/=1))error stop 'Energy08 boundary mode must be explicit'
   read(unit,*,iostat=ios)donor_t
   if(ios/=0.or.any(.not.ieee_is_finite(donor_t)))error stop 'All energy08 donor temperatures are required'
   read(unit,*,iostat=ios)reservoir_t;close(unit)
   if(ios/=0.or.any(.not.ieee_is_finite(reservoir_t)))error stop 'Energy08 reservoir temperatures are required'
  end if
 end if
 if(.not.enabled)then
  call original_temperature(task);return
 end if
 if(swmacro/=0.or.swcalt/=2)error stop 'Energy08 original bridge requires nonmacro numerical heat'
 if(task==2)then
  old=tsoil(1:numnod);heat_cursor=ipos_qtop;bottom_cursor=ipos_tebot;surface_cursor=ipos_tetop
  saved_tsoil=tsoil;saved_heacon=heacon;saved_heacap=heacap
  saved_tetop=tetop;saved_tebot=tebot
  saved_qtop=ipos_qtop;saved_tetop_pos=ipos_tetop;saved_tebot_pos=ipos_tebot
 end if
 thermal_trial:block
 call original_temperature(task)
 if((swtopbhea==3.or.swtopbhea==4).and.boundary_mode/=0)then
  trial_status=E14_DOMAIN;exit thermal_trial
 end if
 if(swbotbhea==2.and.boundary_mode/=0)then
  trial_status=E14_DOMAIN;exit thermal_trial
 end if
 if(task/=2)then
  if(boundary_mode==1.and.(task==1.or.task==11))tetop=reservoir_t(1)
  return
 end if
 if(surface_enabled.and.(swtopbhea/=1.or.boundary_mode/=0))then
  trial_status=E16_DOMAIN;exit thermal_trial
 end if
 if(abs(ssnow)>0d0.or.any(rfcp(1:numnod)/=1d0).or.any(qimmob(1:numnod)/=0d0)) &
  then
  trial_status=E14_DOMAIN;exit thermal_trial
 end if
 if((swtopbhea<1.or.swtopbhea>4).or.(swbotbhea/=1.and.swbotbhea/=2)) &
  then
  trial_status=E14_DOMAIN;exit thermal_trial
 end if
 allocate(r%material(numnod),r%dz(numnod),r%water0(numnod),r%water1(numnod),r%temperature0(numnod), &
  r%conductance(numnod-1),r%water_face(numnod+1),r%gas_face(numnod+1),r%water_in(numnod),r%water_out(numnod), &
  r%gas_in(numnod),r%gas_out(numnod),r%water_source_t(numnod),r%gas_source_t(numnod), &
  r%water_source_available(numnod),r%gas_source_available(numnod))
 r%dz=dz(1:numnod);r%water0=thetm1(1:numnod);r%water1=theta(1:numnod);r%temperature0=old
 r%water_face=-q(1:numnod+1)*dt;r%gas_face=0d0
 r%conductance=dt*heacon(2:numnod)/disnod(2:numnod)
 r%water_boundary_t=donor_t(1:2);r%gas_boundary_t=donor_t(6);r%gas_source_t=donor_t(6)
 r%water_boundary_available=.true.;r%gas_boundary_available=.true.;r%water_source_available=.true.;r%gas_source_available=.true.
 r%heat_into=0d0;r%heat_available=.true.;r%contact_available=.true.
 r%contact=[dt*heacon(1)/disnod(1),0d0];r%contact_t=[tetop,tebot]
 if(boundary_mode==1)r%contact_t=reservoir_t
 if(swbotbhea==2)then
  call initialize_soil_temperature_parameters(dz(1:numnod),disnod(1:numnod),thetas(1:numnod), &
   fquartz(layer(1:numnod)),fclay(layer(1:numnod)),forg(layer(1:numnod)),thermal_material,status)
  if(status/=SOIL_TEMP_OK)then
  trial_status=E14_MATERIAL;exit thermal_trial
 end if
  call evaluate_soil_temperature_material(thermal_material,0.5d0*(theta(1:numnod)+thetm1(1:numnod)), &
   material_cp,material_k,status)
  if(status/=SOIL_TEMP_OK)then
  trial_status=E14_MATERIAL;exit thermal_trial
 end if
  if(maxval(abs(material_cp-heacap(1:numnod)))>1d-10.or.abs(material_k(1)-heacon(1))>1d-10) &
   then
  trial_status=E14_MATERIAL;exit thermal_trial
 end if
  if(maxval(abs(0.5d0*(material_k(2:numnod)+material_k(1:numnod-1))-heacon(2:numnod)))>1d-10) &
   then
  trial_status=E14_MATERIAL;exit thermal_trial
 end if
  call afgen_2(tembottab,2*ntembottab,t1900+dt,bottom_temperature,bottom_cursor)
  if(bottom_cursor/=ipos_tebot.or..not.ieee_is_finite(bottom_temperature).or.bottom_temperature/=tebot) &
   then
  trial_status=E14_LOOKUP;exit thermal_trial
 end if
  r%contact(2)=dt*material_k(numnod)/(0.5d0*dz(numnod));r%contact_t(2)=bottom_temperature
 end if
 if(swtopbhea==3.or.swtopbhea==4)then
  call afgen_2(tgtoptab,2*ntgtoptab,t1900,heat_flux,heat_cursor)
  if(heat_cursor/=ipos_qtop.or..not.ieee_is_finite(heat_flux))then
  trial_status=E14_LOOKUP;exit thermal_trial
 end if
  if(.not.ieee_is_finite(heacon(1)).or.heacon(1)<=0d0)then
  trial_status=E14_MATERIAL;exit thermal_trial
 end if
  heat_flux=heat_flux*8.64d0
  r%contact(1)=0d0
  if(swtopbhea==3)then
   r%heat_into(1)=heat_flux*dt
  else
   call afgen_2(temtoptab,2*ntemtoptab,t1900,surface_temperature,surface_cursor)
   if(surface_cursor/=ipos_tetop.or..not.ieee_is_finite(surface_temperature).or.surface_temperature/=tetop) &
    then
  trial_status=E14_LOOKUP;exit thermal_trial
 end if
   original_first_temperature=tsoil(1)
   constraint_temperature=surface_temperature-disnod(1)/heacon(1)*heat_flux
   if(constraint_temperature/=original_first_temperature)then
  trial_status=E14_LOOKUP;exit thermal_trial
 end if
  end if
 end if
 do i=1,numnod
  solid=fquartz(layer(i))*2.128d0+fclay(layer(i))*2.385d0+forg(layer(i))*2.496d0
  call initialize_linear_mixture_sensible_storage_parameters(thetas(i),solid,4.18d0,.001212d0,0d0,r%material(i),status)
  if(status/=LMSS_OK)then
  trial_status=E14_MATERIAL;exit thermal_trial
 end if
  drain_in=-sum(min(qdra(1:nrlevs,i),0d0));root_in=max(-qrot(i),0d0);irrig_in=max(qssdi(i),0d0)
  incoming=drain_in+root_in+irrig_in;r%water_in(i)=dt*incoming
  r%water_out(i)=dt*(sum(max(qdra(1:nrlevs,i),0d0))+max(qrot(i),0d0)+max(-qssdi(i),0d0))
  r%water_source_t(i)=0d0
  if(incoming>0d0)r%water_source_t(i)=(drain_in*donor_t(5)+root_in*donor_t(4)+irrig_in*donor_t(3))/incoming
  change=dz(i)*(theta(i)-thetm1(i));r%gas_in(i)=max(-change,0d0);r%gas_out(i)=max(change,0d0)
 end do
 if(surface_enabled)then
  ! headcalc owns qtop at the surface. fluxes reconstructs q(1) backwards
  ! from cell inventories and the lower boundary; accumulated roundoff there
  ! is not a second atmospheric water exchange. Preserve both original fields.
  r%water_face(1)=-qtop*dt
  surface_contact=r%contact(1);r%contact(1)=0d0
  call trial_original_surface16(r,donor_t(1),surface_contact,surface_forcing,surface_result,surface_atmosphere,status)
  if(status/=0.or..not.surface_result%produced)then
   ! Refused worker diagnostics are not an accepted trace or a balancing flux.
   if(surface_forcing%forcing_available)write(*,'(a,i0,8(1x,es26.17e3))')'ENERGY16_REJECTED_SURFACE ',status, &
    t1900,dt,r%water_face(1),surface_forcing%rain,surface_forcing%evaporation,surface_forcing%runoff, &
    surface_forcing%rain-r%water_face(1)-surface_forcing%evaporation-surface_forcing%runoff,surface_forcing%air_temperature
   trial_status=status;if(trial_status==0)trial_status=E14_RESULT
   exit thermal_trial
  end if
  result=surface_result%soil
  ! Existing soil trace owns the actual physical boundary Ts after the coupled
  ! solve; the separate surface trace owns radiation and gross phase enthalpies.
  r%contact(1)=surface_contact;r%contact_t(1)=surface_result%surface_temperature
  r%water_boundary_t(1)=surface_result%surface_temperature
 else if(swtopbhea==4)then
  call trial_soil_energy08(r,result,top_node_temperature_c=constraint_temperature)
  if(result%produced)then
   if(.not.result%top_temperature_constrained.or.result%top_reaction_energy/=result%conductive_energy(1)) &
    then
  trial_status=E14_RESULT;exit thermal_trial
 end if
   r%heat_into(1)=result%top_reaction_energy
  end if
 else
  call trial_soil_energy08(r,result)
 end if
 if(result%status/=E08_OK.or..not.result%produced)then
  trial_status=result%status
  if(trial_status==E14_OK)trial_status=E14_RESULT
  exit thermal_trial
 end if
 tsoil(1:numnod)=result%temperature
 if(surface_enabled)then
  tetop=surface_result%surface_temperature
 else if(swtopbhea==3)then
  tetop=tsoil(1)+heat_flux*0.5d0*dz(1)/heacon(1)
  if(.not.ieee_is_finite(tetop))then
   trial_status=E14_CACHE;exit thermal_trial
  end if
 else if(boundary_mode==1)then
  tetop=r%contact_t(1)
 end if
 if(swbotbhea==1)tebot=tsoil(numnod)
 end block thermal_trial
 if(trial_status/=E14_OK)then
  if(task==2)then
   tsoil=saved_tsoil;heacon=saved_heacon;heacap=saved_heacap
   tetop=saved_tetop;tebot=saved_tebot
   ipos_qtop=saved_qtop;ipos_tetop=saved_tetop_pos;ipos_tebot=saved_tebot_pos
  end if
  return
 end if
 if(trace==0)open(newunit=trace,file='energy08-trace.txt',status='new',action='write')
 write(trace,'(a,2(1x,es26.17e3))')'ENERGY08_STEP',t1900,dt
 call write_energy08_request(trace,r);call write_energy08_result(trace,result);flush(trace)
 if(surface_enabled)then
  if(surface_trace==0)open(newunit=surface_trace,file='energy16-surface.txt',status='new',action='write')
  write(surface_trace,'(a,20(1x,es26.17e3))')'ENERGY16_SURFACE',t1900,dt,surface_atmosphere, &
   surface_forcing%radiation,surface_forcing%air_contact,surface_forcing%soil_contact, &
   surface_forcing%rain,surface_forcing%rain_temperature,surface_forcing%evaporation,surface_forcing%runoff, &
   surface_result%surface_temperature,surface_result%air_energy,surface_result%rain_energy, &
   surface_result%vapor_energy,surface_result%runoff_energy,surface_result%surface_mass_residual, &
   surface_result%surface_energy_residual,surface_result%combined_energy_residual
  flush(surface_trace)
 end if
 if(swtopbhea==4)then
  if(constraint_trace==0)open(newunit=constraint_trace,file='energy12-constraint.txt',status='new',action='write')
  write(constraint_trace,'(a,10(1x,es26.17e3),2(1x,i0))')'ENERGY12_CONSTRAINT', &
   t1900,dt,surface_temperature,heat_flux,disnod(1),heacon(1),constraint_temperature, &
   original_first_temperature,tsoil(1),result%top_reaction_energy,ipos_qtop,ipos_tetop
  flush(constraint_trace)
 end if
 if(swbotbhea==2)then
  if(bottom_trace==0)open(newunit=bottom_trace,file='energy11-bottom.txt',status='new',action='write')
  write(bottom_trace,'(a,6(1x,es26.17e3),1x,i0)')'ENERGY11_BOTTOM', &
   t1900,dt,material_k(numnod),dz(numnod),tsoil(numnod),tebot,ipos_tebot
  write(bottom_trace,'(*(es26.17e3,1x))')heacon(1:numnod)
  flush(bottom_trace)
 end if
 if(swtopbhea==3)then
  if(boundary_trace==0)open(newunit=boundary_trace,file='energy10-boundary.txt',status='new',action='write')
  write(boundary_trace,'(a,7(1x,es26.17e3),1x,i0)')'ENERGY10_BOUNDARY', &
   t1900,dt,heat_flux,heacon(1),dz(1),tsoil(1),tetop,ipos_qtop
  flush(boundary_trace)
 end if
end subroutine

end module mod_energy14_original_temperature

! Stable original entry. Managed refusal has already restored thermal physical
! state before the outer worker transaction reports the explicit fatal error.
subroutine energy08_temperature(task)bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')
 use iso_c_binding,only:c_int
 use mod_energy14_original_temperature,only:energy14_try_temperature,E14_OK
 implicit none
 integer(c_int),intent(in)::task
 integer(c_int)::status
 call energy14_try_temperature(task,status)
 if(status/=E14_OK)then
  write(*,'(a,i0)')'ENERGY08_REFUSAL ',status
  error stop 'Energy08 physical step refused; thermal state restored and accepted checkpoints remain authoritative'
 end if
end subroutine
