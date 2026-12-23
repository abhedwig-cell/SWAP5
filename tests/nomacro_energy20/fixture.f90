module fixture_energy20
 use iso_fortran_env,only:real64
 use mod_soil_energy08,only:soil_energy08_request_t
 use mod_bare_surface_energy15,only:bare_surface15_forcing_t
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters
 implicit none
contains
 subroutine soil_fixture(k,r,f,roots,e)
  integer,intent(in)::k
  type(soil_energy08_request_t),intent(out)::r
  type(bare_surface15_forcing_t),intent(out)::f
  real(real64),intent(out)::roots(2),e
  integer::i,status
  real(real64)::change,gas
  r=soil_energy08_request_t();f=bare_surface15_forcing_t()
  allocate(r%material(2))
  do i=1,2
   call initialize_linear_mixture_sensible_storage_parameters(.45d0,1.5d0,4.18d0,.001212d0,0d0,r%material(i),status)
   if(status/=0)error stop 'MANUFACTURED_MATERIAL_INVALID'
  enddo
  r%dz=[2d0,3d0];r%water0=[.3d0,.25d0];r%temperature0=[15d0,25d0];r%conductance=[.8d0]
  r%water_face=[0d0,0d0,0d0];r%gas_face=[0d0,0d0,0d0]
  r%water_in=[0d0,0d0];r%water_out=[0d0,0d0];r%gas_in=[0d0,0d0];r%gas_out=[0d0,0d0]
  r%water_source_t=[25d0,25d0];r%gas_source_t=[20d0,20d0]
  r%water_source_available=[.true.,.true.];r%gas_source_available=[.true.,.true.]
  r%water_boundary_t=[15d0,30d0];r%gas_boundary_t=[20d0,22d0]
  r%water_boundary_available=.true.;r%gas_boundary_available=.true.
  r%heat_available=.true.;r%contact_available=.true.
  f%soil_contact=1.5d0;f%rain_temperature=18d0
  f%forcing_available=.true.;f%rain_temperature_available=.true.;f%actual_water_fluxes=.true.
  roots=[.00008d0,.00012d0];e=.0002d0
  select case(k)
  case(2);r%temperature0=[25d0,35d0]
  case(3);roots=0;e=0
  case(6);f%rain=.0005d0;f%evaporation=.0001d0;f%runoff=.0001d0;r%water_face=[.0003d0,.0001d0,0d0]
  case(7);r%water_face(3)=-.00005d0;r%gas_face(3)=.00002d0;r%contact(2)=.2d0;r%contact_t(2)=18d0;r%heat_into(2)=.005d0
  case(8);roots=[0d0,.0002d0]
  case(20);roots=[.004d0,.006d0];e=.01d0
  end select
  r%water_out=roots+[.00001d0,.00002d0]
  r%water1=r%water0+([r%water_face(1)-r%water_face(2),r%water_face(2)-r%water_face(3)]+r%water_in-r%water_out)/r%dz
  do i=1,2
   change=r%dz(i)*(r%water1(i)-r%water0(i));gas=-change-(r%gas_face(i)-r%gas_face(i+1))
   r%gas_in(i)=max(gas,0d0);r%gas_out(i)=max(-gas,0d0)
  enddo
 end subroutine
end module
