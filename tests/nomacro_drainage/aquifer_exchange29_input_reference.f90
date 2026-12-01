! Independent original TTUTIL input bits; no decimal parser reimplementation.
program original_aquifer_input_reference
 use iso_fortran_env,only:real64
 use,intrinsic::ieee_arithmetic,only:ieee_is_finite
 implicit none
 character(len=2048)::input,dump
 real(real64)::values(5)
 call get_command_argument(1,input);call get_command_argument(2,dump)
 if(len_trim(input)==0.or.len_trim(dump)==0)error stop 'Missing original aquifer input reference arguments'
 call rdinit(31,6,trim(input))
 ! Literal original MOD_Solute_CDE.read_solute_cde calls and bounds.
 call rdsdor('daquif',0.0d0,10000.0d0,values(1))
 call rdsdor('poros',0.0d0,0.6d0,values(2))
 call rdsdor('kfsat',0.0d0,100.0d0,values(3))
 call rdsdor('decsat',0.0d0,10.0d0,values(4))
 call rdsdor('cdraini',0.0d0,100.0d0,values(5))
 if(.not.all(ieee_is_finite(values)))error stop 'Nonfinite original aquifer reader inputs'
 open(33,file=trim(dump),status='new',form='unformatted',access='stream')
 write(33)values
 close(33)
 write(*,'(a)')'ACTUAL_ORIGINAL_AQUIFER_INPUT_REFERENCE'
end program
