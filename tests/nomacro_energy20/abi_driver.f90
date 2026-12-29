program unchanged_old_skin_caller
 use iso_fortran_env,only:int64,real64
 use mod_bare_surface_energy15
 use mod_soil_energy08,only:soil_energy08_request_t
 use fixture_energy20
 implicit none
 type(soil_energy08_request_t)::r
 type(bare_surface15_forcing_t)::f
 type(bare_surface15_result_t)::result
 real(real64)::root(2),e
 integer::k,u
 open(newunit=u,file='OLD_PUBLIC_RESULTS.bin',status='replace',access='stream',form='unformatted')
 do k=1,10
  call soil_fixture(k,r,f,root,e)
  f%bare_massless_domain_declared=.true.;f%radiation=20d0+k;f%air_contact=2d0;f%air_temperature=20d0
  if(k==9)f%rain=f%rain+.01d0
  if(k==10)r%water1(1)=r%water1(1)+.01d0
  call trial_bare_surface15(r,f,result)
  if(result%produced.neqv.(k<=8))error stop 'UNEXPECTED_OLD_SKIN_CONTROL'
  write(u)k,result%status,result%produced,result%complete_for_bare_soil_contract,result%full_swap_energy_complete
  write(u)result%surface_temperature,result%air_energy,result%rain_energy,result%vapor_energy,result%runoff_energy, &
   result%surface_mass_residual,result%surface_energy_residual,result%combined_energy_residual
  write(u)result%soil%status,result%soil%produced,result%soil%complete_for_soil_contract, &
   result%soil%full_swap_energy_complete,result%soil%top_temperature_constrained,result%soil%top_reaction_energy
  write(u)result%soil%storage_change,result%soil%external_energy,result%soil%residual
  call append(result%soil%temperature);call append(result%soil%conductive_energy)
  call append(result%soil%water_energy);call append(result%soil%gas_energy)
  call append(result%soil%cell_storage_change);call append(result%soil%cell_external_energy);call append(result%soil%cell_residual)
  write(*,*)'OLD_SKIN',k,result%status,result%produced
 enddo
 close(u)
contains
 subroutine append(x)
  real(real64),allocatable,intent(in)::x(:)
  if(allocated(x))then
   write(u)size(x),x
  else
   write(u)0
  endif
 end subroutine
end program
