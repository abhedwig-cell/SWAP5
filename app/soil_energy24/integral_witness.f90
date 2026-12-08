! GNU link wrapper: the original integral body and its actual stock update remain literal.
subroutine energy24_integral(task)bind(C,name='__wrap___mod_integral_MOD_integral')
 use iso_c_binding,only:c_int
 use iso_fortran_env,only:real64
 use variables,only:t1900,dt
 use plant_interface,only:sicact,siccap,crsflx_in,crsflx_out,siccaploss
 use mod_canopy_state24,only:observe_inventory24
 implicit none
 integer(c_int),intent(in)::task
 real(real64)::before
 integer::status
 character(8)::selection
 interface
  subroutine original_integral(task)bind(C,name='__real___mod_integral_MOD_integral')
   import c_int
   integer(c_int),intent(in)::task
  end subroutine
 end interface
 call get_environment_variable('SWAP5_ENERGY24',selection)
 if(trim(selection)/='1'.or.task/=3)then
  call original_integral(task);return
 endif
 before=sicact
 call original_integral(task)
 call observe_inventory24(t1900,dt,before,sicact,crsflx_in,crsflx_out,siccaploss,siccap,status)
 if(status/=0)error stop 'Energy24 unowned or overlapping original interception-stock update'
end subroutine
