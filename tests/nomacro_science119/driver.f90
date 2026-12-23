program coupled_tissue119
 use iso_fortran_env,only:int8,int64,real64
 use mod_soil_tissue_energy119
 use mod_soil_energy08,only:soil_energy08_result_t
 use mod_soil_canopy_energy20,only:soil_canopy20_request_t
 use mod_finite_tissue_state118
 use mod_finite_canopy_tissue117,only:finite_tissue117_request_t
 use mod_dry_canopy_energy19,only:dry_canopy19_request_t
 use mod_pmdirect_swetr0_process,only:pmdirect_swetr0_weather_t,pmdirect_swetr0_site_t,pmdirect_swetr0_canopy_t
 use fixture_energy20
 implicit none
 type(soil_tissue119_request_t)::r,good
 type(soil_tissue119_result_t)::result,direct,retry,empty
 type(tissue_material118_t)::material
 type(tissue_state118_t)::state,saved,copy_state
 type(tissue_view118_t)::view
 integer(int8),allocatable::before(:),after(:),accepted(:),base_accepted(:)
 integer(int64),allocatable::input_before(:),direct_bits(:)
 integer::k,status
 character(64),parameter::identity='8b145bbc97f0ab362b5358c7b7c04a25e448416a73a6d884778a2a4cbfb8563d'
 call declare_material118(identity,2d0,[0d0,80d0],material,status)
 if(status/=0)error stop 'MATERIAL_DECLARATION'
 call initialize_state118(material,.5d0,10d0,0d0,state,status)
 if(status/=0)error stop 'STATE_INITIALIZATION'
 saved=state;call fixture(1);good=r
 call trial_soil_tissue119(good,state,direct)
 if(.not.direct%produced)then
  write(*,*)'BASE_FAILURE',direct%status,direct%soil_status,direct%tissue_status
  error stop 'BASE_REFUSED'
 endif
 direct_bits=capture_result(direct)
 copy_state=state;call commit_state118(copy_state,direct%tissue_candidate,status)
 if(status/=0)error stop 'BASE_COMMIT'
 call encode_state118(copy_state,base_accepted,status)
 do k=1,24
  state=saved;call fixture(k);input_before=capture_input119(r);call encode_state118(state,before,status)
  call trial_soil_tissue119(r,state,result)
  call encode_state118(state,after,status)
  if(any(before/=after))error stop 'TRIAL_MUTATED_COMMITTED_TISSUE'
  if(any(input_before/=capture_input119(r)))error stop 'TRIAL_MUTATED_COUPLED_INPUT'
  if(result%produced.neqv.(k<=10))then
   write(*,*)'UNEXPECTED_CASE',k,result%status,result%soil_status,result%tissue_status
   error stop 'UNEXPECTED_ADMISSION'
  endif
  if(result%full_swap_energy_complete.or.result%whole_crop_energy_complete.or.result%joint_native_publication_qualified) &
   error stop 'SCOPE_PROMOTION'
  if(result%produced.neqv.result%complete_for_declared_sensible_inventory)error stop 'INCOMPLETE_INVENTORY'
  if(k==12.or.k==13.or.k==14.or.k==15.or.k==16.or.k==17.or.k==21.or.k==23.or.k==24)then
   if(.not.result%soil_trial_produced.or..not.result%tissue_trial_attempted)error stop 'MISSING_ACTUAL_LATE_REFUSAL'
  endif
  write(*,*)'COUPLED119',k,result%status,result%produced,result%soil_trial_produced,result%tissue_trial_attempted, &
   result%soil_status,result%tissue_status
  if(result%produced)then
   call emit(r,result)
   if(k==10.and.any(capture_result(result)/=direct_bits))error stop 'SPOOFED_LEAF_FIELDS_USED'
   copy_state=state;call commit_state118(copy_state,result%tissue_candidate,status)
   if(status/=0)error stop 'VALID_CANDIDATE_COMMIT'
   call view_state118(copy_state,view,status)
   if(status/=0.or.view%temperature/=result%tissue%temperature_C.or.view%mass/=r%tissue%mass1_g_cm2.or. &
    view%clock/=r%time1.or.view%generation/=1_int64)error stop 'ACCEPTED_TISSUE_STATE'
   call encode_state118(copy_state,accepted,status)
   if(k==10.and.any(accepted/=base_accepted))error stop 'SPOOFED_CANDIDATE_CHANGED'
   call commit_state118(copy_state,result%tissue_candidate,status)
   if(status==0)error stop 'DUPLICATE_COMMIT_ACCEPTED'
  else
   if(allocated(result%soil%temperature).or.result%tissue%produced.or.result%skin_temperature/=0d0.or. &
    any(result%net/=0d0).or.result%combined_residual/=0d0)error stop 'LATE_REFUSAL_PUBLISHED_SOME_CANDIDATE'
   empty=soil_tissue119_result_t();empty%status=result%status;empty%soil_status=result%soil_status
   empty%tissue_status=result%tissue_status;empty%soil_trial_produced=result%soil_trial_produced
   empty%tissue_trial_attempted=result%tissue_trial_attempted
   if(any(capture_result(result)/=capture_result(empty)))error stop 'OTHER_REFUSAL_OUTPUT_MUTATION'
   copy_state=state;call commit_state118(copy_state,result%tissue_candidate,status)
   if(status==0)error stop 'REFUSED_COUPLED_CANDIDATE_COMMITTED'
   call encode_state118(copy_state,after,status)
   if(any(before/=after))error stop 'REFUSED_COMMIT_MUTATION'
  endif
  call trial_soil_tissue119(good,saved,retry)
  if(any(capture_result(retry)/=direct_bits))error stop 'COMPLETE_COUPLED_DIRECT_RETRY_CHANGED'
 enddo
contains
 subroutine fixture(k)
  integer,intent(in)::k
  integer::soil_case
  real(real64)::roots(2)
  soil_case=1
  if(k==2)soil_case=2
  if(k==3)soil_case=3
  if(k==4)soil_case=6
  if(k==5)soil_case=7
  r=soil_tissue119_request_t();call soil_fixture(soil_case,r%coupled%soil,r%coupled%skin,roots,r%coupled%transpiration)
  r%coupled%root_withdrawal=roots
  r%coupled%weather=pmdirect_swetr0_weather_t(150,18d6,10d0,22d0,1.4d0,2d0,0d0)
  r%coupled%site=pmdirect_swetr0_site_t(52d0,7d0,2d0,2d0,.25d0,.5d0,1d0,100d0)
  r%coupled%canopy=pmdirect_swetr0_canopy_t(.true.,2d0,.4d0,0d0,.23d0,70d0,0d0,1d0,.false.,0d0)
  r%coupled%duration_days=.01d0;r%coupled%temperature_range=[0d0,80d0]
  r%coupled%actual_root_water_owned=.true.;r%coupled%caloric_range_available=.true.
  r%time0=0d0;r%time1=.01d0;r%declared_warm_soil_skin_tissue_domain=.true.
  r%tissue%finite_tissue_domain_declared=.true.;r%tissue%material_inventory_owned=.true.
  r%tissue%material_ports_owned=.true.;r%tissue%caloric_properties_available=.true.
  r%tissue%caloric_identity=identity;r%tissue%inventory_caloric_identity=identity;r%tissue%port_caloric_identity=identity
  r%tissue%heat_capacity_J_g_K=2d0;r%tissue%mass0_g_cm2=.5d0;r%tissue%mass1_g_cm2=.5d0
  r%tissue%temperature0_C=10d0;r%tissue%in_temperature_C=20d0
  r%tissue%water%actual_interception_owned=.true.;r%tissue%water%rain_donor_available=.true.
  r%tissue%water%actual_inventory_owned=.true.;r%tissue%water%initial_temperature_available=.true.
  r%tissue%water%finite_water_warm_leaf_declared=.true.;r%tissue%water%temperature0=10d0
  r%tissue%water%rain_temperature=18d0
  select case(k)
  case(6);r%tissue%in_g_cm2=.125d0;r%tissue%mass1_g_cm2=.625d0
  case(7);r%tissue%out_g_cm2=.125d0;r%tissue%mass1_g_cm2=.375d0
  case(8);r%tissue%water%water0=.001d0;r%tissue%water%water1=.001d0
  case(9)
   r%tissue%water%water0=.001d0;r%tissue%water%interception_in=.00005d0;r%tissue%water%interception_vapor=.00002d0
   r%tissue%water%water1=r%tissue%water%water0+r%tissue%water%interception_in-r%tissue%water%interception_vapor
  case(10)
   r%tissue%water%leaf%radiation=1d100;r%tissue%water%leaf%air_contact=1d100
   r%tissue%water%leaf%air_temperature=-1d100;r%tissue%water%leaf%donor_temperature=[1d100,1d100]
   r%tissue%water%leaf%root_withdrawal=[1d100,1d100];r%tissue%water%leaf%soil_withdrawal=[1d100,1d100]
   r%tissue%water%leaf%transpiration=1d100
  case(11);r%coupled%actual_root_water_owned=.false.
  case(12);r%tissue%material_ports_owned=.false.
  case(13);r%time0=.01d0;r%time1=.02d0
  case(14);r%coupled%transpiration=.00025d0
  case(15);r%tissue%port_caloric_identity=repeat('0',64)
  case(16);r%tissue%temperature0_C=11d0
  case(17);r%coupled%temperature_range=[0d0,5d0]
  case(18);r%coupled%soil%phase_change_active=.true.
  case(19);r%coupled%soil%water1(1)=r%coupled%soil%water1(1)+.01d0
  case(20);r%coupled%weather%day_of_year=0
  case(21);r%tissue%chemical_energy_active=.true.
  case(22);r%time1=.02d0
  case(23);r%tissue%mass1_g_cm2=-.5d0
  case(24);r%tissue%heat_capacity_J_g_K=3d0
  end select
 end subroutine
 subroutine emit(q,v)
  type(soil_tissue119_request_t),intent(in)::q
  type(soil_tissue119_result_t),intent(in)::v
  write(*,'(*(es26.17e3,1x))')q%coupled%soil%material%theta_sat,q%coupled%soil%material%solid_heat_capacity_j_cm3_k, &
   q%coupled%soil%material%liquid_heat_capacity_j_cm3_k,q%coupled%soil%material%gas_heat_capacity_j_cm3_k,q%coupled%soil%material%reference_temperature_c
  write(*,'(*(es26.17e3,1x))')q%coupled%soil%dz,q%coupled%soil%water0,q%coupled%soil%water1,q%coupled%soil%temperature0,q%coupled%soil%conductance
  write(*,'(*(es26.17e3,1x))')q%coupled%soil%water_face,q%coupled%soil%gas_face,q%coupled%soil%water_in,q%coupled%soil%water_out, &
   q%coupled%soil%gas_in,q%coupled%soil%gas_out,q%coupled%soil%water_source_t,q%coupled%soil%gas_source_t
  write(*,'(*(es26.17e3,1x))')q%coupled%soil%water_boundary_t,q%coupled%soil%gas_boundary_t,q%coupled%soil%heat_into,q%coupled%soil%contact,q%coupled%soil%contact_t
  write(*,'(*(es26.17e3,1x))')q%coupled%duration_days,q%coupled%transpiration,q%coupled%root_withdrawal,q%coupled%temperature_range, &
   q%coupled%skin%soil_contact,q%coupled%skin%rain,q%coupled%skin%rain_temperature,q%coupled%skin%evaporation,q%coupled%skin%runoff
  write(*,'(*(es26.17e3,1x))')v%raw_net,v%net,v%contact,v%air_temperature
  write(*,'(*(es26.17e3,1x))')v%skin_temperature,v%tissue%temperature_C,v%soil%temperature
  write(*,'(*(es26.17e3,1x))')v%soil_storage_change,v%external_except_root,v%root_internal_energy, &
   v%skin_air_energy,v%skin_vapor_energy,v%rain_energy,v%runoff_energy,v%combined_residual
  write(*,'(*(es26.17e3,1x))')v%soil%conductive_energy,v%soil%water_energy,v%soil%gas_energy, &
   v%soil%cell_storage_change,v%soil%cell_external_energy,v%soil%cell_residual
  write(*,'(*(es26.17e3,1x))')q%tissue%heat_capacity_J_g_K,q%tissue%mass0_g_cm2,q%tissue%mass1_g_cm2,q%tissue%in_g_cm2, &
   q%tissue%out_g_cm2,q%tissue%temperature0_C,q%tissue%in_temperature_C,q%tissue%water%water0,q%tissue%water%water1, &
   q%tissue%water%temperature0,q%tissue%water%interception_in,q%tissue%water%interception_vapor,q%tissue%water%rain_temperature
  write(*,'(*(es26.17e3,1x))')v%tissue%root_energy,v%tissue%air_energy,v%tissue%rain_energy,v%tissue%vapor_energy, &
   v%tissue%water_storage0,v%tissue%water_storage1,v%tissue%water_storage_change, &
   v%tissue%material_storage0,v%tissue%material_storage1,v%tissue%material_storage_change, &
   v%tissue%material_in_energy,v%tissue%material_out_energy,v%tissue%root_mass_residual,v%tissue%water_mass_residual, &
   v%tissue%material_mass_residual,v%tissue%energy_residual
 end subroutine
 ! Generated caller helpers are included from a literal earlier test source,
 ! with only result119 capture and explicit new request words added.
 include 'capture119.inc'
end program
