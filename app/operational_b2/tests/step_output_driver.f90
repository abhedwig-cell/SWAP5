program step_output_contract
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_operational_b2_step_output
 implicit none
 character(16)::mode
 character(*),parameter::header='clock_s,seconds,Twet_C,Tdry_C,Tskin_C,Tnode_C,soil_mm,potential_transpiration_mm,actual_transpiration_mm,canopy_vapor_mm,canopy_end_mm,surface_energy_W_m2,node_water_W_m2'
 real(real64)::record(13),bad(13),elapsed
 integer::i,status,u
 integer(int64)::first,last,rate
 call get_command_argument(1,mode)
 call system_clock(first,rate)
 if(mode=='old')then
  open(newunit=u,file='rows.csv',status='new',action='write')
  write(u,'(a)')header
  close(u)
 else
  call open_operational_step_output('rows.csv',header,status)
  if(status/=0)error stop 'step output open refused'
  call open_operational_step_output('duplicate.csv',header,status)
  if(status==0)error stop 'duplicate step output initialization'
  bad=0;bad(1)=ieee_value(0d0,ieee_quiet_nan)
  call append_operational_step_output(bad,status)
  if(status==0)error stop 'nonfinite accepted output'
 endif
 do i=1,10000
  record=[real(i-1,real64)*900d0,900d0,-0d0,-1.25d0,6.53d0,4.23d0, &
   .000059846d0,.023584d0,.014638d0,-.00001843d0,2.4d-310,1d-8,-1d-10]
  if(mode=='old')then
   open(newunit=u,file='rows.csv',status='old',position='append',action='write')
   write(u,'(*(g0,:,","))')record
   close(u)
  else
   call append_operational_step_output(record,status)
   if(status/=0)error stop 'accepted row refused'
   if(mod(i,96)==0)then
    call flush_operational_step_output(status)
    if(status/=0)error stop 'daily flush refused'
   endif
  endif
 enddo
 if(mode=='fatal')error stop 'deliberate terminal output preservation control'
 if(mode/='old')then
  call close_operational_step_output(status)
  if(status/=0)error stop 'final output close refused'
 endif
 call system_clock(last)
 elapsed=real(last-first,real64)/real(rate,real64)
 print *, 'ACCEPTED_STEP_IO_SECONDS',elapsed
end program
