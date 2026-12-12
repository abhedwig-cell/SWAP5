program energy08_driver
 use iso_fortran_env,only:real64
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters,LMSS_OK
 use mod_soil_energy08
 implicit none
 type(soil_energy08_request_t)::r
 type(soil_energy08_result_t)::answer
 real(real64),allocatable::porosity(:),solid(:)
 real(real64)::reference,cw,cg
 integer::n,i,status,u,out,flags(5),available(2)
 character(len=2048)::input,output
 call get_command_argument(1,input);call get_command_argument(2,output)
 open(newunit=u,file=trim(input),status='old',action='read');read(u,*)n,reference,cw,cg
 if(n<1.or.n>10000)error stop 'invalid energy grid'
 allocate(r%material(n),r%dz(n),r%water0(n),r%water1(n),r%temperature0(n),r%conductance(n-1), &
  r%water_face(n+1),r%gas_face(n+1),r%water_in(n),r%water_out(n),r%gas_in(n),r%gas_out(n), &
  r%water_source_t(n),r%gas_source_t(n),r%water_source_available(n),r%gas_source_available(n), &
  porosity(n),solid(n))
 read(u,*)r%dz;read(u,*)porosity;read(u,*)solid;read(u,*)r%water0;read(u,*)r%water1;read(u,*)r%temperature0
 if(n>1)read(u,*)r%conductance
 read(u,*)r%water_face;read(u,*)r%gas_face;read(u,*)r%water_in;read(u,*)r%water_out
 read(u,*)r%gas_in;read(u,*)r%gas_out;read(u,*)r%water_source_t;read(u,*)r%gas_source_t
 do i=1,n
  read(u,*)available;r%water_source_available(i)=available(1)==1;r%gas_source_available(i)=available(2)==1
  call initialize_linear_mixture_sensible_storage_parameters(porosity(i),solid(i),cw,cg,reference,r%material(i),status)
  if(status/=LMSS_OK)error stop 'invalid energy material'
 end do
 read(u,*)r%water_boundary_t;read(u,*)r%gas_boundary_t
 read(u,*)available;r%water_boundary_available=available==1
 read(u,*)available;r%gas_boundary_available=available==1
 read(u,*)r%heat_into;read(u,*)r%contact;read(u,*)r%contact_t
 read(u,*)available;r%heat_available=available==1
 read(u,*)available;r%contact_available=available==1
 read(u,*)flags;r%phase_change_active=flags(1)==1;r%vapor_active=flags(2)==1;r%snow_active=flags(3)==1
 r%macro_active=flags(4)==1;r%mechanical_active=flags(5)==1;close(u)
 call trial_soil_energy08(r,answer)
 open(newunit=out,file=trim(output),status='new',action='write')
 write(out,'(a,1x,i0,3(1x,l1))')'STATUS',answer%status,answer%produced,answer%complete_for_soil_contract,answer%full_swap_energy_complete
 if(answer%produced)then
  write(out,'(a,3(1x,es26.17e3))')'BALANCE',answer%storage_change,answer%external_energy,answer%residual
  do i=1,n
   write(out,'(a,1x,i0,4(1x,es26.17e3))')'NODE',i,answer%temperature(i),answer%cell_storage_change(i),answer%cell_external_energy(i),answer%cell_residual(i)
  end do
  do i=1,n+1
   write(out,'(a,1x,i0,3(1x,es26.17e3))')'FACE',i,answer%conductive_energy(i),answer%water_energy(i),answer%gas_energy(i)
  end do
 end if
 close(out)
end program
