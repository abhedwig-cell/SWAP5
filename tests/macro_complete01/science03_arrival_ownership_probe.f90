program arrival_ownership_probe
  use,intrinsic::iso_fortran_env,only:real64
  use mod_macropore_signed_saturated_exchange,only:evaluate_signed_saturated_exchange
  implicit none
  real(real64)::dt,z,hl,dm,left,gu,u0,l0,det,hu,hr,ju,jl,face,at_left,lower_left
  logical::ok
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old');read(10,*)dt,z,hl,dm,left;close(10)
  gu=.12d0*(2-z);u0=.12d0*z*z/2;l0=.12d0*(z+.5d0)
  det=(.95d0+gu)*1.07d0-.95d0**2
  hu=((u0-.95d0)*1.07d0+.95d0*(.95d0+l0))/det
  hr=((.95d0+gu)*(.95d0+l0)+.95d0*(u0-.95d0))/det
  if(hu<=0.or.hr<=0)error stop 'right phase'
  call evaluate_signed_saturated_exchange(hu,z,1d0,z,10d0,1.5d0,1d0,.12d0,0,ju,ok)
  if(.not.ok)error stop 'upper signed source'
  call evaluate_signed_saturated_exchange(hr,1+z,1d0,1d0,10d0,1.5d0,1d0,.12d0,0,jl,ok)
  if(.not.ok)error stop 'lower signed source'
  face=.95d0*(hr-hu-1)
  if(max(abs(face+ju),abs(-face+jl))>2d-15)error stop 'right algebraic residual'
  call evaluate_signed_saturated_exchange(0d0,z,1d0,z,10d0,1.5d0,1d0,.12d0,0,at_left,ok)
  if(.not.ok)error stop 'upper left pressure closed source'
  call evaluate_signed_saturated_exchange(hl,1+z,1d0,1d0,10d0,1.5d0,1d0,.12d0,0,lower_left,ok)
  if(.not.ok)error stop 'lower left pressure closed source'
  if(dt*(left-at_left)<=1d-12)error stop 'missing left transfer discriminator'
  write(*,'(A,5ES27.17)')'OWNERSHIP_RIGHT ',hu,hr,ju,jl,face
  write(*,'(A,3ES27.17)')'OWNERSHIP_CLOSE_AT_LEFT ',at_left,lower_left,dt*(left-at_left)
  write(*,'(A,2ES27.17)')'OWNERSHIP_WRONG_PREVIOUS_ROWS ',dm-dt*(face+ju),-dt*(-face+jl)
  write(*,'(A)')'OWNERSHIP_NO_HOST_PUBLICATION'
end program
