module mod_b2_micro_root_packet
 use iso_fortran_env,only:real64,iostat_end
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b110_default_mvg_provider,only:b110_default_mvg_parameters_t
 use mod_fmr_micro_mvg_table_binding,only:fmr_build_micro_mvg_tables
 use mod_b2_vegetation_root_composition,only:b2_vegetation_root_configuration_t
 use mod_wofost_oxygen_respiration,only:wofost_oxygen_respiration_t
 implicit none
 private
 public::read_b2_micro_root_packet,bind_b2_native_oxygen_respiration
contains
 subroutine read_b2_micro_root_packet(path,hydraulics,dz_cm,original_frost_switch,configuration,status)
  character(*),intent(in)::path
  type(b110_default_mvg_parameters_t),intent(in)::hydraulics
  real(real64),intent(in)::dz_cm(:)
  integer,intent(in)::original_frost_switch
  type(b2_vegetation_root_configuration_t),intent(out)::configuration
  integer,intent(out)::status
  type(b2_vegetation_root_configuration_t)::c
  character(80)::name
  character(24),parameter::names(20)=[character(24)::'ROOTRADIUS','KROOT','LSTEM_A0','LSTEM_A1', &
   'HLHALF','PCAMP','TOL_2','MYTOLX','TOLCONV','NTRIAL','SWO2ECT','SWTYPE_TRED','SWDROUGHT', &
   'SWOXYGEN','SWHYDRLIFT','SWALPTOT','SWMXDROUGHT','SWSALINITY','Q10_MICROBIAL','SPECIFIC_RESP_HUMUS']
  real(real64)::v(20)
  integer::u,io,i
  logical::ok
  configuration=b2_vegetation_root_configuration_t();status=1
  if(size(dz_cm)/=hydraulics%active_nodes.or.any(dz_cm<=0).or.any(.not.ieee_is_finite(dz_cm)))return
  open(newunit=u,file=path,status='old',action='read',iostat=io);if(io/=0)return
  read(u,'(a)',iostat=io)name;if(io/=0)goto 900
  if(trim(name)/='B2_MICRO_ROOTS_V1')goto 900
  do i=1,20
   read(u,*,iostat=io)name,v(i);if(io/=0)goto 900
   if(trim(name)/=trim(names(i)).or..not.ieee_is_finite(v(i)))goto 900
  enddo
  read(u,'(a)',iostat=io)name;if(io/=iostat_end)goto 900
  if(v(13)/=3.or.v(14)/=2.or.v(15)/=0.or.v(16)/=1.or.v(17)/=0.or.v(18)/=0)goto 900
  if(v(10)/=int(v(10)).or.v(11)/=1.or.v(12)/=1.or.original_frost_switch/=0)goto 900
  if(v(5)>=0)goto 900
  c%micro%root_radius_cm=v(1);c%micro%root_conductance_cm_per_day=v(2)
  c%micro%stem_a0_per_day=v(3);c%micro%stem_a1_per_cm=v(4)
  ! Native owner uses positive suction; original HLHALF is a signed pressure.
  c%micro%half_leaf_pressure_cm=-v(5);c%micro%campbell_exponent=v(6)
  c%micro%pressure_tolerance_cm=v(7);c%micro%newton_tolerance_cm=v(8)
  c%micro%residual_tolerance_cm_per_day=v(9);c%micro%max_iterations=int(v(10))
  c%micro%oxygen_mode=int(v(11));c%micro%reduction_mode=int(v(12))
  if(.not.c%micro%ready())goto 900
  c%drought_switch=3;c%oxygen_switch=2;c%dz_cm=dz_cm
  c%oxygen_crop%q10_microbial=v(19);c%oxygen_crop%specific_resp_humus=v(20)
  ! Exact O2_pars source constants. Root respiration remains unavailable until
  ! bound from the native prepared-assimilation owner below.
  c%oxygen_crop%microbial_shape_m=.9d0;c%oxygen_crop%root_shape_m=.9d0
  c%oxygen_crop%root_radius_m=v(1)*.01d0
  call fmr_build_micro_mvg_tables(hydraulics,c%tables,ok)
  if(.not.ok)goto 900
  configuration=c;status=0
900 close(u)
 end subroutine
 subroutine bind_b2_native_oxygen_respiration(respiration,configuration,status)
  type(wofost_oxygen_respiration_t),intent(in)::respiration
  type(b2_vegetation_root_configuration_t),intent(inout)::configuration
  integer,intent(out)::status
  status=1
  if(.not.all(ieee_is_finite([respiration%root_q10,respiration%root_maintenance_coefficient, &
   respiration%senescence_factor,respiration%maximum_respiration_factor])))return
  if(respiration%root_q10<=0.or.respiration%root_maintenance_coefficient<0.or. &
   respiration%senescence_factor<0.or.respiration%maximum_respiration_factor<0)return
  configuration%oxygen_crop%q10_root=respiration%root_q10
  configuration%oxygen_crop%c_mroot=respiration%root_maintenance_coefficient
  configuration%oxygen_crop%f_senes=respiration%senescence_factor
  configuration%oxygen_crop%max_resp_factor=respiration%maximum_respiration_factor
  status=0
 end subroutine
end module
