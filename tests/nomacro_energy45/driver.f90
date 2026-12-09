program bare45_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_bare_atmosphere_soil45
 use mod_bare_surface_energy15
 use mod_atmosphere_phase_soil39,only:atmosphere39_forcing_t
 use mod_soil_energy08
 use mod_soil_energy08_packet
 implicit none
 type(soil_energy08_request_t)::r,good
 type(bare_surface15_forcing_t)::f,gf,linear
 type(atmosphere39_forcing_t)::a,ga
 type(bare_atmosphere45_result_t)::out,plain,baseline,retry,empty
 type(bare_surface15_result_t)::old
 integer(int64),allocatable::before(:)
 integer::caseid=0,ordinal=0,u,first_case=1
 character(32)::selection
 call get_command_argument(1,selection)
 if(len_trim(selection)>0)read(selection,*)first_case
 open(newunit=u,file='PARENTS.txt',status='new',action='write')

r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
good=r;gf=f;ga=a
call trial_bare_atmosphere45(good,gf,ga,baseline)
if(.not.baseline%produced)error stop 'BASE_REFUSED'
if(first_case<=1)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=1
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=2)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=2
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=3)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=0d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=3
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=4)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=4
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=5)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20100000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0.001d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0.001d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0.002d0
f%rain_temperature=12d0
f%evaporation=0.001d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=5
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=6)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.19900000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[-0.001d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0.001d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[15d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.true.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0.001d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=6
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=7)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20100000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0.001d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0.001d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0.002d0
f%rain_temperature=12d0
f%evaporation=0.001d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=7
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=8)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.40000000000000002d0
a%emissivity=0.90000000000000002d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=8
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=9)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.false.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=9
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=10)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.false.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=10
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=11)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner=''
caseid=11
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=12)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=ieee_value(0d0,ieee_quiet_nan)
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=12
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=13)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=-1d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=13
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=14)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=-1d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=14
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=15)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=0d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=15
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=16)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=-0.10000000000000001d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=16
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=17)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=1.1000000000000001d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=17
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=18)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=-0.10000000000000001d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=18
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=19)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=1.1000000000000001d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=19
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=20)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=0d0
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=20
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=21)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=-1d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=21
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=22)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=1d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=22
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=23)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=1d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=23
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=24)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0.001d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=24
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=25)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20100000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0.001d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0.001d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0.002d0
f%rain_temperature=12d0
f%evaporation=0.001d0
f%runoff=0d0
f%rain_temperature_available=.false.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=25
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=26)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.true.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=26
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=27)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.true.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=27
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=28)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[-1d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=28
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=29)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=400000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=0d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=29
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=30)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=10000000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0.97999999999999998d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=30
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=31)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0d0
f%rain_temperature=0d0
f%evaporation=0d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=40000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=31
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
if(first_case<=32)then
r=soil_energy08_request_t()
f=bare_surface15_forcing_t()
a=atmosphere39_forcing_t()
allocate(r%material(3))
r%material%theta_sat=.45d0
r%material%solid_heat_capacity_j_cm3_k=1.5d0
r%material%liquid_heat_capacity_j_cm3_k=4.18d0
r%material%gas_heat_capacity_j_cm3_k=.001212d0
r%material%reference_temperature_c=0d0
r%material%initialized=.true.
r%dz=[1d0,1d0,1d0]
r%water0=[0.20000000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%water1=[0.20100000000000001d0,0.20000000000000001d0,0.20000000000000001d0]
r%temperature0=[10d0,10d0,10d0]
r%conductance=[0.29999999999999999d0,0.40000000000000002d0]
r%water_face=[0.001d0,0d0,0d0,0d0]
r%gas_face=[0d0,0d0,0d0,0d0]
r%water_in=[0d0,0d0,0d0]
r%water_out=[0d0,0d0,0d0]
r%gas_in=[0d0,0d0,0d0]
r%gas_out=[0.001d0,0d0,0d0]
r%water_source_t=[0d0,0d0,0d0]
r%gas_source_t=[0d0,0d0,0d0]
r%water_source_available=[.false.,.false.,.false.]
r%gas_source_available=[.false.,.false.,.false.]
r%water_boundary_t=[0d0,0d0]
r%gas_boundary_t=[0d0,0d0]
r%water_boundary_available=[.true.,.true.]
r%gas_boundary_available=[.true.,.true.]
r%heat_into=[0d0,0d0]
r%heat_available=[.true.,.true.]
r%contact=[0d0,0.01d0]
r%contact_t=[0d0,10d0]
r%contact_available=[.true.,.true.]
r%phase_change_active=.false.
r%macro_active=.false.
f%radiation=0d0
f%air_contact=0d0
f%soil_contact=0.02d0
f%rain=0.002d0
f%rain_temperature=12d0
f%evaporation=0.001d0
f%runoff=0d0
f%rain_temperature_available=.true.
f%forcing_available=.true.
f%actual_water_fluxes=.true.
f%bare_massless_domain_declared=.true.
a%shortwave_j_m2=40000d0
a%longwave_down_j_m2=1080000d0
a%duration_seconds=3600d0
a%albedo=0.14999999999999999d0
a%emissivity=0d0
a%sigma_j_m2_s_K4=5.6699999999999998d-08
a%air_contact_j_m2_K=5000d0
a%air_temperature_c=15d0
a%forcing_available=.true.
a%properties_available=.true.
a%owner='LABELLED_CONTROL_NOT_HISTORICAL'
caseid=32
before=input_bits(r,f,a)
call trial_bare_atmosphere45(r,f,a,out,observe)
if(any(before/=input_bits(r,f,a)))error stop 'INPUT_CHANGED'
call trial_bare_atmosphere45(r,f,a,plain)
if(any(capture(out)/=capture(plain)))error stop 'OBSERVER_CHANGED'
if(any(before/=input_bits(r,f,a)))error stop 'UNOBSERVED_INPUT_CHANGED'
if(.not.out%produced)then
empty=bare_atmosphere45_result_t();empty%status=out%status;empty%parent_calls=out%parent_calls;empty%last_parent_status=out%last_parent_status;empty%iterations=out%iterations
if(any(capture(out)/=capture(empty)))error stop 'PARTIAL_CANDIDATE'
endif
call trial_bare_atmosphere45(good,gf,ga,retry)
if(any(capture(baseline)/=capture(retry)))error stop 'RETRY_CHANGED'
if(a%emissivity==0d0.and.out%produced)then
linear=f;linear%radiation=(1d0-a%albedo)*a%shortwave_j_m2/10000d0;linear%air_contact=a%air_contact_j_m2_K/10000d0;linear%air_temperature=a%air_temperature_c
call trial_bare_surface15(r,linear,old)
if(any(capture_bare(out%bare)/=capture_bare(old)))error stop 'LINEAR_ENTRY_CHANGED'
endif
write(*,'(a,5(1x,i0),2(1x,l1))')'CASE',caseid,out%status,out%parent_calls,out%last_parent_status,out%iterations,out%produced,out%whole_swap_energy_qualified
call write_energy08_request(6,r)
if(out%produced)then
write(*,'(a,13(1x,es26.17e3))')'JOINT',out%bare%surface_temperature,out%trial_skin_c,out%optical_used_j_m2,out%optical_actual_j_m2,out%optical_law_residual_j_m2,out%absorbed_shortwave_j_m2,out%absorbed_longwave_j_m2,out%outgoing_longwave_j_m2,out%sensible_air_j_m2,out%soil_stock_change_j_cm2,out%external_soil_j_cm2,out%skin_residual_j_cm2,out%combined_residual_j_cm2
call write_energy08_result(6,out%bare%soil)
endif
endif
close(u)
contains
subroutine observe(x,q,w,p)
 real(real64),intent(in)::x
 type(soil_energy08_request_t),intent(in)::q
 type(bare_surface15_forcing_t),intent(in)::w
 type(bare_surface15_result_t),intent(in)::p
 type(soil_energy08_request_t)::actual
 ordinal=ordinal+1
 write(u,'(a,3(1x,i0),1x,l1,1x,es26.17e3)')'PARENT',caseid,ordinal,p%status,p%produced,x
 write(u,'(a,8(1x,es26.17e3),4(1x,l1))')'FORCING',w%radiation,w%air_contact,w%air_temperature,w%soil_contact,w%rain,w%rain_temperature,w%evaporation,w%runoff,w%forcing_available,w%rain_temperature_available,w%actual_water_fluxes,w%bare_massless_domain_declared
 call write_energy08_request(u,q)
 if(p%produced)then
 write(u,'(a,8(1x,es26.17e3))')'BARE',p%surface_temperature,p%air_energy,p%rain_energy,p%vapor_energy,p%runoff_energy,p%surface_mass_residual,p%surface_energy_residual,p%combined_energy_residual
 actual=q;actual%contact(1)=w%soil_contact;actual%contact_t(1)=p%surface_temperature;actual%contact_available(1)=.true.
 actual%water_boundary_t(1)=p%surface_temperature;actual%water_boundary_available(1)=.true.
 call write_energy08_request(u,actual);call write_energy08_result(u,p%soil)
 endif
end subroutine
function bits(x)result(v)
 real(real64),intent(in)::x(:)
 integer(int64),allocatable::v(:)
 v=transfer(x,[0_int64],size(x))
end function
subroutine append(v,x)
 integer(int64),allocatable,intent(inout)::v(:)
 real(real64),allocatable,intent(in)::x(:)
 if(allocated(x))then
 v=[v,1_int64,int(size(x),int64),bits(x)]
 else
 v=[v,0_int64]
 endif
end subroutine

 function capture_soil(q)result(v)
  type(soil_energy08_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_soil_contract), &
   merge(1_int64,0_int64,q%full_swap_energy_complete),merge(1_int64,0_int64,q%top_temperature_constrained), &
   bits([q%top_reaction_energy,q%storage_change,q%external_energy,q%residual])]
  call append(v,q%temperature);call append(v,q%conductive_energy);call append(v,q%water_energy);call append(v,q%gas_energy)
  call append(v,q%cell_storage_change);call append(v,q%cell_external_energy);call append(v,q%cell_residual)
 end function

function capture_bare(q)result(v)
 type(bare_surface15_result_t),intent(in)::q
 integer(int64),allocatable::v(:)
 v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_bare_soil_contract),merge(1_int64,0_int64,q%full_swap_energy_complete),capture_soil(q%soil),bits([q%surface_temperature,q%air_energy,q%rain_energy,q%vapor_energy,q%runoff_energy,q%surface_mass_residual,q%surface_energy_residual,q%combined_energy_residual])]
end function
function capture(q)result(v)
 type(bare_atmosphere45_result_t),intent(in)::q
 integer(int64),allocatable::v(:)
 v=[int([q%status,q%parent_calls,q%last_parent_status,q%iterations],int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%whole_swap_energy_qualified),capture_bare(q%bare),bits([q%trial_skin_c,q%optical_used_j_m2,q%optical_actual_j_m2,q%optical_law_residual_j_m2,q%absorbed_shortwave_j_m2,q%absorbed_longwave_j_m2,q%outgoing_longwave_j_m2,q%sensible_air_j_m2,q%soil_stock_change_j_cm2,q%external_soil_j_cm2,q%skin_residual_j_cm2,q%combined_residual_j_cm2])]
end function
function input_bits(r,f,a)result(v)
 type(soil_energy08_request_t),intent(in)::r
 type(bare_surface15_forcing_t),intent(in)::f
 type(atmosphere39_forcing_t),intent(in)::a
 integer(int64),allocatable::v(:)
 v=[bits([r%material%theta_sat,r%material%solid_heat_capacity_j_cm3_k,r%material%liquid_heat_capacity_j_cm3_k,r%material%gas_heat_capacity_j_cm3_k,r%material%reference_temperature_c]),merge(1_int64,0_int64,r%material%initialized)]

call append(v,r%dz)
call append(v,r%water0)
call append(v,r%water1)
call append(v,r%temperature0)
call append(v,r%conductance)
call append(v,r%water_face)
call append(v,r%gas_face)
call append(v,r%water_in)
call append(v,r%water_out)
call append(v,r%gas_in)
call append(v,r%gas_out)
call append(v,r%water_source_t)
call append(v,r%gas_source_t)
v=[v,bits([r%water_boundary_t,r%gas_boundary_t,r%heat_into,r%contact,r%contact_t])]
v=[v,merge(1_int64,0_int64,r%water_source_available)]
v=[v,merge(1_int64,0_int64,r%gas_source_available)]
v=[v,merge(1_int64,0_int64,r%water_boundary_available)]
v=[v,merge(1_int64,0_int64,r%gas_boundary_available)]
v=[v,merge(1_int64,0_int64,r%heat_available)]
v=[v,merge(1_int64,0_int64,r%contact_available)]
v=[v,merge(1_int64,0_int64,r%phase_change_active)]
v=[v,merge(1_int64,0_int64,r%vapor_active)]
v=[v,merge(1_int64,0_int64,r%snow_active)]
v=[v,merge(1_int64,0_int64,r%macro_active)]
v=[v,merge(1_int64,0_int64,r%mechanical_active)]
v=[v,bits([f%radiation,f%air_contact,f%air_temperature,f%soil_contact,f%rain,f%rain_temperature,f%evaporation,f%runoff])]
v=[v,bits([a%shortwave_j_m2,a%longwave_down_j_m2,a%duration_seconds,a%albedo,a%emissivity,a%sigma_j_m2_s_K4,a%air_contact_j_m2_K,a%air_temperature_c])]
v=[v,merge(1_int64,0_int64,f%forcing_available)]
v=[v,merge(1_int64,0_int64,f%rain_temperature_available)]
v=[v,merge(1_int64,0_int64,f%actual_water_fluxes)]
v=[v,merge(1_int64,0_int64,f%bare_massless_domain_declared)]
v=[v,merge(1_int64,0_int64,a%forcing_available)]
v=[v,merge(1_int64,0_int64,a%properties_available)]
v=[v,transfer(a%owner,[0_int64],16)]
end function
end program
