program driver
 use iso_fortran_env,only:real64
 use mod_open_water_phase33
 use mod_pure_water_phase31
 use mod_phase_energy13
 implicit none
 type(pure_water31_properties_t)::p,gp
 type(open_water33_state_t)::s,gs
 type(open_water33_forcing_t)::f,gf,bf
 type(open_water33_result_t)::r,again,bad,good
 integer::n,i,k,o,tk,fk,fo,sk,rk,u
 character(128)::name
 gp=pure_water31_properties_t(2100d0,-50d0,50d0,.true.,'LABELLED_CONTROL_NOT_HISTORICAL')
 gs%water=pure_water31_state_t(0d0,10d0,-5d0);gs%temperature_available=.true.
 gf%available=.true.;gf%owner='LABELLED_INDEPENDENT_CONTROL';gf%heat=100000d0;gf%retention=.1d0
 call trial_open_water33(gp,gs,gf,good)
 if(.not.good%candidate_available)error stop 'OPEN33 fixed baseline unavailable'
 call save('baseline.bin',good)
 read(*,*)n
 do i=1,n
  read(*,*)p%ice_cp,p%tmin,p%tmax,k,o,s%water%liquid,s%water%ice,s%water%temperature,tk, &
   f%snow,f%rain,f%snow_t,f%rain_t,f%heat,f%sublimation,f%retention,fk,fo,sk,rk
  p%available=k==1;p%owner='';if(o==1)p%owner='LABELLED_CONTROL_NOT_HISTORICAL'
  f%available=fk==1;f%owner='';if(fo==1)f%owner='LABELLED_INDEPENDENT_CONTROL'
  s%temperature_available=tk==1;f%snow_t_known=sk==1;f%rain_t_known=rk==1
  write(name,'(a,i0,a)')'input-before-',i,'.bin';call input_image(name)
  call trial_open_water33(p,s,f,r)
  write(name,'(a,i0,a)')'input-after-',i,'.bin';call input_image(name)
  write(name,'(a,i0,a)')'result-',i,'.bin';call save(name,r)
  bf=f;bf%available=.false.;call trial_open_water33(p,s,bf,bad)
  if(bad%candidate_available.or.bad%export_available.or.bad%status==OW33_OK)error stop 'OPEN33 missing input accepted'
  call trial_open_water33(p,s,f,again)
  write(name,'(a,i0,a)')'retry-',i,'.bin';call save(name,again)
  write(name,'(a,i0,a)')'input-retry-',i,'.bin';call input_image(name)
  call trial_open_water33(gp,gs,gf,again)
  write(name,'(a,i0,a)')'baseline-retry-',i,'.bin';call save(name,again)
  write(*,'(a,4(1x,i0),3(1x,l1))')'CASE',i,r%status,r%parent_status,r%completed_stages, &
   r%candidate_available,r%export_available,r%candidate%temperature_available
  write(*,'(a,3(1x,es26.17e3))')'MIX',r%mixed%liquid,r%mixed%ice,r%mixed%temperature
  write(*,'(a,3(1x,es26.17e3))')'SUB',r%after_sublimation%liquid,r%after_sublimation%ice,r%after_sublimation%temperature
  write(*,'(a,3(1x,es26.17e3))')'HOT',r%heated%liquid,r%heated%ice,r%heated%temperature
  write(*,'(a,11(1x,es26.17e3))')'OUTPUT',r%candidate%water%liquid,r%candidate%water%ice,r%candidate%water%temperature, &
   r%liquid_export,r%liquid_export_t,r%vapor_export,r%vapor_export_t,r%allocated_sublimation_heat,r%remaining_heat, &
   r%full_mass_residual,r%full_energy_residual
  call show('MIX_LEDGER',r%mix_ledger);call show('SUB_LEDGER',r%sublimation_ledger)
  call show('THERMAL_LEDGER',r%thermal_inverse%ledger);call show('DRAIN_LEDGER',r%drain_ledger)
 enddo
 contains
 subroutine show(label,v)
  character(*),intent(in)::label
  type(phase_energy13_result_t),intent(in)::v
  write(*,'(a,1x,i0,2(1x,l1),3(1x,es26.17e3))')label,v%status,v%evaluated,v%admissible, &
   v%water_column,v%dry_gas_column,v%energy_column
 end subroutine
 subroutine input_image(path)
  character(*),intent(in)::path
  integer::unit
  open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='new',action='write')
  write(unit)p%ice_cp,p%tmin,p%tmax,p%available,p%owner,s%water%liquid,s%water%ice,s%water%temperature,s%temperature_available
  write(unit)f%snow,f%rain,f%snow_t,f%rain_t,f%heat,f%sublimation,f%retention, &
   f%available,f%snow_t_known,f%rain_t_known,f%owner
  close(unit)
 end subroutine
 subroutine save(path,v)
  character(*),intent(in)::path
  type(open_water33_result_t),intent(in)::v
  integer::unit
  open(newunit=unit,file=trim(path),access='stream',form='unformatted',status='new',action='write')
  write(unit)v%status,v%parent_status,v%completed_stages,v%candidate_available,v%export_available
  write(unit)v%candidate%water%liquid,v%candidate%water%ice,v%candidate%water%temperature,v%candidate%temperature_available
  write(unit)v%mixed%liquid,v%mixed%ice,v%mixed%temperature,v%after_sublimation%liquid, &
   v%after_sublimation%ice,v%after_sublimation%temperature,v%heated%liquid,v%heated%ice,v%heated%temperature
  write(unit)v%liquid_export,v%liquid_export_t,v%vapor_export,v%vapor_export_t,v%full_mass_residual, &
   v%full_energy_residual,v%allocated_sublimation_heat,v%remaining_heat,v%mix_reference_mass,v%mix_reference_heat
  call request(unit,v%mix_request);call request(unit,v%sublimation_request);call request(unit,v%drain_request)
  call ledger(unit,v%mix_ledger);call ledger(unit,v%sublimation_ledger);call ledger(unit,v%drain_ledger)
  call phase(unit,v%mix_inverse);call phase(unit,v%thermal_inverse)
  close(unit)
 end subroutine
 subroutine phase(unit,v)
  integer,intent(in)::unit
  type(pure_water31_result_t),intent(in)::v
  write(unit)v%status,v%evaluated,v%candidate_available,v%soil_freezing_curve_qualified,v%whole_swap_energy_qualified, &
   v%candidate%liquid,v%candidate%ice,v%candidate%temperature
  call ledger(unit,v%ledger)
 end subroutine
 subroutine ledger(unit,v)
  integer,intent(in)::unit
  type(phase_energy13_result_t),intent(in)::v
  write(unit)v%status,v%evaluated,v%admissible,v%phase_equilibrium_qualified,v%whole_swap_energy_qualified, &
   v%water_column,v%dry_gas_column,v%energy_column
  call r2(unit,v%mass_residual);call r1(unit,v%phase_column);call r1(unit,v%energy_residual)
  call r1(unit,v%u0);call r1(unit,v%u1);call r2(unit,v%phase_energy_face);call r1(unit,v%net_energy)
 end subroutine
 subroutine request(unit,v)
  integer,intent(in)::unit
  type(phase_energy13_request_t),intent(in)::v
  write(unit)v%tref,v%tmin,v%tmax,v%properties_available,v%conduction_role,v%solid_role,v%phase_owner,v%conduction_owner
  call i1(unit,v%phase);call r1(unit,v%cp);call r1(unit,v%href);call r1(unit,v%t0);call r1(unit,v%t1);call r1(unit,v%solid)
  call r2(unit,v%m0);call r2(unit,v%m1);call r2(unit,v%face);call r2(unit,v%source_in);call r2(unit,v%source_out)
  call r2(unit,v%source_t);call r2(unit,v%boundary_t);call r3(unit,v%transfer);call r1(unit,v%conduction);call r1(unit,v%heat)
  call l2(unit,v%inventory_known);call l2(unit,v%source_t_known);call l2(unit,v%boundary_t_known)
  call l1(unit,v%solid_known);call l1(unit,v%conduction_known);call l1(unit,v%heat_known);call l1(unit,v%transfer_known)
 end subroutine
 ! Every allocatable is serialized with availability, shape and values.
 ! No derived-type padding, file handles or opaque process memory is evidence.
 subroutine r1(unit,x)
  integer,intent(in)::unit
  real(real64),allocatable,intent(in)::x(:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine r2(unit,x)
  integer,intent(in)::unit
  real(real64),allocatable,intent(in)::x(:,:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine r3(unit,x)
  integer,intent(in)::unit
  real(real64),allocatable,intent(in)::x(:,:,:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine l1(unit,x)
  integer,intent(in)::unit
  logical,allocatable,intent(in)::x(:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine l2(unit,x)
  integer,intent(in)::unit
  logical,allocatable,intent(in)::x(:,:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine

 subroutine i1(unit,x)
  integer,intent(in)::unit
  integer,allocatable,intent(in)::x(:)
  write(unit)allocated(x)
  if(allocated(x))then
   write(unit)shape(x)
   write(unit)x
  endif
 end subroutine
end program
