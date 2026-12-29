! Invoke the literal original TTUTIL numeric decoder; no SWAP model execution.
program input_driver66
 use iso_fortran_env,only:int64,real64
 implicit none
 character(128)::token
 real(real64)::value
 integer::i,status,warning
 i=0
 do
  read(*,'(A)',iostat=status)token
  if(status<0)exit
  if(status/=0)error stop 6601
  i=i+1
  call decdou(warning,trim(token),value)
  if(warning/=0)error stop 6602
  write(*,'(I0,1X,A,1X,Z16.16,1X,ES26.17E3)')i,trim(token),transfer(value,0_int64),value
 enddo
 if(i==0)error stop 6603
end program
