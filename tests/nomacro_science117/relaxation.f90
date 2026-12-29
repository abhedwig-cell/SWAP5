program finite_tissue_relaxation117
 use iso_fortran_env,only:real64
 use mod_dry_canopy_energy19
 use mod_finite_canopy_tissue117
 implicit none
 type(finite_tissue117_request_t)::r
 type(finite_tissue117_result_t)::out
 type(finite_canopy24_result_t)::massless
 integer::n,i,k
 real(real64)::accepted
 do k=1,3
  n=2**(k+3);accepted=10d0
  do i=1,n
   r=finite_tissue117_request_t()
   r%finite_tissue_domain_declared=.true.;r%material_inventory_owned=.true.;r%material_ports_owned=.true.
   r%caloric_properties_available=.true.;r%caloric_identity='6c6177539e520a8280fd8f0309568e3405ba5e86b81070ce3d2582f8ade7b6f5'
   r%inventory_caloric_identity=r%caloric_identity;r%port_caloric_identity=r%caloric_identity
   r%heat_capacity_J_g_K=2d0;r%mass0_g_cm2=.5d0;r%mass1_g_cm2=.5d0;r%temperature0_C=accepted
   r%water%finite_water_warm_leaf_declared=.true.;r%water%actual_interception_owned=.true.;r%water%rain_donor_available=.true.
   r%water%actual_inventory_owned=.true.;r%water%initial_temperature_available=.true.
   r%water%leaf%forcing_available=.true.;r%water%leaf%actual_water_owned=.true.;r%water%leaf%donors_available=.true.
   r%water%leaf%caloric_range_available=.true.;r%water%leaf%temperature_range=[0d0,80d0]
   r%water%leaf%root_withdrawal=[0d0];r%water%leaf%soil_withdrawal=[0d0];r%water%leaf%donor_temperature=[20d0]
   r%water%leaf%air_contact=1d0/n;r%water%leaf%air_temperature=20d0
   call trial_finite_tissue117(r,out)
   if(.not.out%produced.or.out%whole_crop_energy_complete.or.out%full_swap_energy_complete)error stop 'Relaxation refused or promoted'
   if(r%temperature0_C/=accepted.or.out%temperature_C<=accepted.or.out%temperature_C>=20d0)error stop 'Thermal state ownership/response'
   write(*,*)'RELAX117',n,i
   write(*,'(*(es26.17e3,1x))')r%heat_capacity_J_g_K,r%mass0_g_cm2,r%mass1_g_cm2,r%temperature0_C, &
    r%water%leaf%air_contact,r%water%leaf%air_temperature,out%temperature_C,out%air_energy, &
    out%material_storage0,out%material_storage1,out%material_storage_change,out%energy_residual
   if(i==1)then
    call trial_finite_canopy24(r%water,massless)
    if(.not.massless%produced.or.massless%leaf%leaf_temperature/=20d0)error stop 'Literal massless control unavailable'
    write(*,'(a,1x,i0,1x,es26.17e3)')'MASSLESS117',n,massless%leaf%leaf_temperature
   endif
   accepted=out%temperature_C
  enddo
 enddo
end program
