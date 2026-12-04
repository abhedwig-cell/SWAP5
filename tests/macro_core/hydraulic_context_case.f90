program hydraulic_context_case
  use,intrinsic::iso_fortran_env,only:int64,real64
  use mod_b110_default_mvg_provider
  implicit none
  type(b110_default_mvg_parameters_t),target::p
  type(b110_default_mvg_provider_t)::provider
  integer,parameter::n=112
  real(real64)::coefficients(42,n),heads(n,2),theta(n,2),conductivity(n,2),capacity(n),slope(n),area(n)
  character(1024)::packet,output
  integer::u,j
  call get_command_argument(1,packet);call get_command_argument(2,output)
  open(newunit=u,file=trim(packet),access='stream',form='unformatted',status='old')
  read(u)coefficients,heads,area;close(u)
  call initialize_b110_default_mvg_parameters(p,coefficients(:24,:))
  call bind_b110_default_mvg_provider(provider,p,1d-5)
  do j=1,2
    call provider%evaluate(heads(:,j),theta(:,j),conductivity(:,j),capacity,slope)
  enddo
  open(newunit=u,file=trim(output),access='stream',form='unformatted',status='new')
  write(u)heads,theta,conductivity,area;close(u)
  write(*,*)'ORIGINAL_HYDRAULIC_CONTEXT ',48,heads(48,:),theta(48,:),conductivity(48,:),area(48)
end program
