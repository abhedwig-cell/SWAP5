program actual_water_e08_96
 use iso_fortran_env,only:int64
 use mod_linear_mixture_sensible_storage
 use mod_soil_energy08
 implicit none
 type(soil_energy08_request_t)::r
 type(soil_energy08_result_t)::result
 integer::u,j,index,count,status,positive,negative
 integer(int64)::magic,n,k,kind
 character(len=1024)::input,output,name,arg
 call get_command_argument(1,input);call get_command_argument(2,output);call get_command_argument(3,arg)
 read(arg,*)count
 if(count<1.or.len_trim(input)==0.or.len_trim(output)==0)error stop 'Explicit96 requests required'
 positive=0;negative=0
 do index=0,count-1
  block
   real(8),allocatable::dz(:),porosity(:),solid(:),w0(:),w1(:),t0(:),g(:),water(:),gas(:)
   write(name,'(a,"/case",i3.3,".bin")')trim(input),index
   open(newunit=u,file=trim(name),access='stream',form='unformatted',status='old',action='read')
   read(u)magic,n,k,kind
   if(magic/=9601.or.n<2.or.n>1000.or.k/=index.or.kind<0.or.kind>1)error stop 'Foreign96 request'
   allocate(dz(n),porosity(n),solid(n),w0(n),w1(n),t0(n),g(n-1),water(n+1),gas(n+1))
   read(u)dz,porosity,solid,w0,w1,t0,g,water,gas;close(u)
   r=soil_energy08_request_t()
   allocate(r%material(n),r%dz(n),r%water0(n),r%water1(n),r%temperature0(n),r%conductance(n-1), &
    r%water_face(n+1),r%gas_face(n+1),r%water_in(n),r%water_out(n),r%gas_in(n),r%gas_out(n), &
    r%water_source_t(n),r%gas_source_t(n),r%water_source_available(n),r%gas_source_available(n))
   do j=1,int(n)
    call initialize_linear_mixture_sensible_storage_parameters(porosity(j),solid(j),4.18d0,.001212d0,0d0,r%material(j),status)
    if(status/=LMSS_OK)error stop 'Original96 material binding refused'
   end do
   r%dz=dz;r%water0=w0;r%water1=w1;r%temperature0=t0;r%conductance=g;r%water_face=water;r%gas_face=gas
   r%water_in=0;r%water_out=0;r%gas_in=0;r%gas_out=0;r%water_source_t=0;r%gas_source_t=0
   r%water_source_available=.false.;r%gas_source_available=.false.
   r%heat_available=.true.;r%heat_into=0;r%contact=0
   call trial_soil_energy08(r,result)
   write(name,'(a,"/case",i3.3,".bin")')trim(output),index
   open(newunit=u,file=trim(name),access='stream',form='unformatted',status='new',action='write')
   write(u)9602_int64,n,k,kind,int(result%status,int64), &
    int(merge(1,0,result%produced),int64),int(merge(1,0,result%complete_for_soil_contract),int64), &
    int(merge(1,0,result%full_swap_energy_complete),int64)
   if(result%status==E08_OK)then
    write(u)result%storage_change,result%external_energy,result%residual,result%temperature, &
     result%cell_storage_change,result%cell_external_energy,result%cell_residual, &
     result%water_energy,result%gas_energy,result%conductive_energy
   end if
   close(u)
   if(result%full_swap_energy_complete)error stop 'Illegal96 global claim'
   if(kind==0)then
    if(result%status/=E08_OK.or..not.result%produced.or..not.result%complete_for_soil_contract)error stop 'Positive96 actual water correction refused'
    positive=positive+1
   else
    if(result%status/=E08_WATER.or.result%produced.or.result%complete_for_soil_contract)error stop 'Original96 water guard was not preserved'
    negative=negative+1
   end if
  end block
 end do
 print '(a,2i8)','ACTUAL96_UNCHANGED_E08_REAL_WATER_CORRECTIONS_AND_ORIGINAL_WATER_REFUSALS ',positive,negative
end program
