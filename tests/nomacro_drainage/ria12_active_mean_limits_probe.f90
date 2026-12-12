! Real original external hcomean plus byte-exact internal dkmean body.
! Controlled operator interfaces, not an original historical project file.
program original_mean_limit_probe
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 integer::scenario,method,j,g
 character(len=8)::argument
 character(len=2048)::input
 real(8),external::hcomean
 real(8)::values(4),k1,k2,z1,z2,value,derivative
 call get_command_argument(1,argument);read(argument,*)scenario
 call get_command_argument(2,input)
 open(31,file=trim(input),status='old');read(31,*)values;close(31)
 if(scenario==1)then
  do method=1,6
   do j=1,4
    k1=values(j);k2=values(5-j)
    do g=1,2
     z1=1d0;z2=1d0;if(g==2)z2=2d0
     value=hcomean(method,k1,k2,z1,z2,2,-100d0,-100d0)
     derivative=ria12_mean_chain(1d0,method,k1,k2,z1,z2)
     if(.not.all(ieee_is_finite([value,derivative])))error stop 'Nonfinite positive original mean control'
     write(*,'(a,3(1x,i0),6(1x,es25.17e3))')'ACTUAL_ORIGINAL_HYDRAULIC',method,j,g,k1,k2,z1,z2,value,derivative
    end do
   end do
  end do
 else
  method=min(6,scenario+1);k1=0d0;k2=values(4)
  if(scenario==7)method=3
  if(scenario==6)k2=0d0
  write(*,'(a,2(1x,i0),2(1x,es25.17e3))')'ACTIVE_RIA_ZERO_K_MEAN_QUERY',scenario,method,k1,k2
  flush(6)
  value=hcomean(method,k1,k2,1d0,2d0,2,-1d7,-100d0)
  write(*,'(a,1x,es25.17e3)')'ACTIVE_RIA_ZERO_K_MEAN_VALUE',value
  flush(6)
  if(scenario==7)then
   derivative=ria12_mean_chain(1d0,method,k1,k2,1d0,2d0)
  else
   derivative=ria12_mean_chain(0d0,method,k1,k2,1d0,2d0)
  end if
  write(*,'(a,1x,es25.17e3)')'ACTIVE_RIA_ZERO_K_DERIVATIVE_VALUE',derivative
  if(.not.all(ieee_is_finite([value,derivative])))error stop 'Nonfinite original zero-K interface'
 end if
contains
! INSERT_EXACT_PRODUCTION_MEAN_PROCEDURES
end program
