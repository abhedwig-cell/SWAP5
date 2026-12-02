program typed_coeff_probe
  use,intrinsic::iso_fortran_env,only:real64
  use mod_b110_default_mvg_provider
  implicit none
  type(b110_default_mvg_parameters_t),target::p
  type(b110_default_mvg_provider_t)::hyd
  real(real64)::input(42,8),h(8),theta(8),k(8),cap(8),dk(8)
  integer::i,j
  character(2048)::path
  call get_command_argument(1,path)
  open(10,file=trim(path),status='old',action='read')
  do i=1,8
    read(10,*)input(:,i)
  enddo
  close(10)
  call initialize_b110_default_mvg_parameters(p,input)
  call bind_b110_default_mvg_provider(hyd,p,1d-6)
  do j=1,3
    h=-real(j,real64)/2
    call hyd%evaluate(h,theta,k,cap,dk)
    do i=1,8
      if(cap(i)<=0.or.theta(i)>input(2,i))error stop 'stable native wet branch'
      write(*,'(2I4,5ES27.17)')i,j,p%cofgen(41:42,i),theta(i),k(i),cap(i)
    enddo
  enddo
end program
