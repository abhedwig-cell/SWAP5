program micro_campbell_overflow_driver
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_root_micro_de_willigen_process
 use mod_root_micro_matric_flux_table
 implicit none
 type(micro_de_willigen_parameters_t)::p
 type(micro_de_willigen_result_t)::r
 type(micro_matric_flux_table_t)::tables(2)
 real(real64)::head(2),dz(2),density(2),oxygen(2),samples(MICRO_TABLE_POINTS),hrel,exponent,potential,value
 integer(int64)::words(4)
 integer::s,i
 character(80)::mode,arg
 call get_command_argument(1,mode)
 if(trim(mode)=='scalar')then
  call get_command_argument(2,arg);read(arg,*)hrel
  call get_command_argument(3,arg);read(arg,*)exponent
  call get_command_argument(4,arg);read(arg,*)potential
  if(hrel<0)then
   value=potential
  else
   value=micro_dw_campbell_reduction(potential,hrel,exponent)
  endif
  if(.not.ieee_is_finite(value).or.value<0.or.value>potential)error stop 'invalid Campbell reduction'
  print '(es28.17e3)',value
  stop
 endif
 ! Actual original grass microscopic scalars; explicitly manufactured hydraulic
 ! tables/head and oxygen activity isolate a numerical primitive, not a region.
 p%root_radius_cm=.0075d0;p%root_conductance_cm_per_day=3.5d-5
 p%stem_a0_per_day=3.1844d-5;p%stem_a1_per_cm=.00017768d0
 p%half_leaf_pressure_cm=16000;p%campbell_exponent=5
 p%pressure_tolerance_cm=1d-6;p%newton_tolerance_cm=1d-5
 p%residual_tolerance_cm_per_day=.0001d0;p%max_iterations=500;p%oxygen_mode=1;p%reduction_mode=1
 head=[-100d0,-200d0];dz=10;density=[.5d0,.25d0];samples=.01d0
 call get_command_argument(2,arg);read(arg,*)oxygen(1);oxygen(2)=oxygen(1)
 ! Extreme controlled stress/dry-conductivity case reaches the large leaf
 ! bracket; neither quantity is an observation or a production floor.
 if(oxygen(1)<1d-20)samples=1d-300
 do i=1,2
  call build_micro_matric_flux_table(samples,samples(1),samples(1),tables(i),s)
  if(s/=MICRO_TABLE_OK)error stop 'native table construction'
 enddo
 call evaluate_micro_de_willigen(p,head,dz,density,oxygen,2,.3d0,tables,r)
 print *, 'NATIVE_STATUS',r%status
 if(r%status/=MICRO_DW_OK.and.r%status/=MICRO_DW_NO_CONVERGENCE)error stop 'unexpected native status'
 if(r%status==MICRO_DW_OK)then
  if(any(.not.ieee_is_finite(r%root_extraction_sink)))error stop 'nonfinite accepted native sink'
  words(1:2)=transfer(r%root_extraction_sink,[0_int64,0_int64])
  words(3)=transfer(r%actual_uptake_total,0_int64);words(4)=transfer(r%leaf_pressure_cm,0_int64)
  print '(a,4(z16.16,1x))','NATIVE_WORDS ',words
 endif
end program
