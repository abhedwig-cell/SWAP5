program compare_e08_closed94
 use iso_fortran_env,only:int64
 use mod_linear_mixture_sensible_storage
 use mod_soil_energy08
 implicit none
 type(soil_energy08_request_t)::r
 type(soil_energy08_result_t)::result
 integer::case_id,u,status,j
 integer(int64)::n,k
 real(8)::v(26),solid,cw,cg
 character(len=1024)::original,folder,name
 call get_command_argument(1,original);call get_command_argument(2,folder)
 if(len_trim(original)==0.or.len_trim(folder)==0)error stop 'Both input and output directories required'
 cw=4.18d0;cg=.001212d0
 do case_id=0,3
  write(name,'(a,"/case",i0,".bin")')trim(original),case_id
  open(newunit=u,file=trim(name),access='stream',form='unformatted',status='old',action='read');read(u)n,k,v;close(u)
  if(n/=2.or.k/=case_id.or.v(26)/=0d0)error stop 'Original closed-column identity'
  solid=(v(19)*(2660d0*800d0)+v(20)*(2650d0*900d0)+v(21)*(1300d0*1920d0))*1d-6
  r=soil_energy08_request_t()
  allocate(r%material(2),r%dz(2),r%water0(2),r%water1(2),r%temperature0(2),r%conductance(1), &
   r%water_face(3),r%gas_face(3),r%water_in(2),r%water_out(2),r%gas_in(2),r%gas_out(2), &
   r%water_source_t(2),r%gas_source_t(2),r%water_source_available(2),r%gas_source_available(2))
  do j=1,2
   call initialize_linear_mixture_sensible_storage_parameters(v(21+j),solid,cw,cg,0d0,r%material(j),status)
   if(status/=LMSS_OK)error stop 'Original material binding'
  enddo
  r%dz=v(2:3);r%water0=v(7:8);r%water1=v(9:10);r%temperature0=v(11:12)
  r%conductance(1)=v(1)*v(18)/v(5)
  r%water_face=0;r%water_face(2)=-r%dz(1)*(r%water1(1)-r%water0(1));r%gas_face=-r%water_face
  r%water_in=0;r%water_out=0;r%gas_in=0;r%gas_out=0;r%water_source_t=0;r%gas_source_t=0
  r%water_source_available=.false.;r%gas_source_available=.false.
  r%heat_available=.true.;r%heat_into=0;r%contact=0
  call trial_soil_energy08(r,result)
  if(result%status/=E08_OK.or..not.result%produced.or..not.result%complete_for_soil_contract)error stop 'Existing E08 closed trial refused'
  if(result%full_swap_energy_complete)error stop 'Illegal global qualification'
  write(name,'(a,"/case",i0,".bin")')trim(folder),case_id
  open(newunit=u,file=trim(name),access='stream',form='unformatted',status='new',action='write')
  write(u)2_int64,int(case_id,int64),int(result%status,int64),solid,cw,cg,r%conductance, &
   r%water_face,r%gas_face,result%temperature,result%storage_change,result%external_energy,result%residual, &
   result%cell_storage_change,result%cell_external_energy,result%cell_residual, &
   result%water_energy,result%gas_energy,result%conductive_energy
  close(u)
 enddo
 print '(a)','ACTUAL94_FOUR_UNCHANGED_E08_CLOSED_TRIALS_NO_ORIGINAL_MODEL_REPLAY'
end program
