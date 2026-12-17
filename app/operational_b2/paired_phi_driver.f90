program paired_phi_native_words
 use iso_fortran_env,only:real64
 use mod_b2_atmospheric_transfer
 implicit none
 real(real64),parameter::zeta(18)=[-1d6,-100d0,-1d0,-.01d0,-1d-12,-tiny(1d0),-0d0,0d0, &
  tiny(1d0),1d-12,.01d0,.5d0,1d0,100d0,1999.999999999d0,2000d0,2000.000000001d0,1d6]
 type(b2_transfer_parameters_t)::p
 type(b2_transfer_geometry_t)::g
 type(b2_transfer_result_t)::y
 real(real64)::v(2),u(2),a,b,il,len,c1,c2,start,finish,total
 integer::i,j,k,n,status,scalar,both
 logical::status_ok
 character(16)::mode
 call get_command_argument(1,mode)
 open(91,file='words.dat',status='replace',access='stream',form='unformatted')
 do i=1,size(zeta)
  write(91)phi(zeta(i),.false.),phi(zeta(i),.true.)
 enddo
 ! Both logical combinations, all native branches, multiple panels and decay.
 do n=1,3
  a=.01d0;b=merge(30d0,.25d0,n==1);len=0;c1=0;c2=0
  if(n==3)then
   a=.83d0;b=32.527808538669532d0;len=4.6004d0;c1=-.257d0;c2=.379d0
  endif
  do i=1,size(zeta)
   il=zeta(i)/b
   do scalar=0,1
    do both=0,1
     call log_integrals(a,b,il,scalar==1,len,c1,c2,both==1,v)
     write(91)v
    enddo
   enddo
  enddo
 enddo
 ! Complete native records at exact stable/unstable/neutral inverses, plus
 ! original public solve with prepared paired and unpaired geometries.
 do n=1,3
  p=b2_transfer_parameters_t();p%canopy_active=n/=1;p%bonan_ground_and_beta=n==3
  p%height_m=10;p%reference_height_m=32.527808538669532d0
  p%source_height_m=7.8966666666666665d0;p%wind_m_s=.87080504728149144d0
  p%lai=8.6934000000000005d0;p%leaf_width_m=.05d0;p%blh_m=137.546142578125d0
  p%ground_air_layer_reference_m=.25d0
  if(n==1)then
   p%height_m=0;p%lai=0;p%source_height_m=0
  endif
  do j=0,1
   call prepare_b2_transfer_geometry(p,g,status,paired_quadrature=j==1)
   if(status/=0)error stop 'native geometry refused'
   do i=3,14
    il=zeta(i)/p%reference_height_m
    call at_stability(p,il,y,status_ok, .false.,g)
    write(91)status_ok,y
   enddo
   do k=-1,1
    call trial_b2_atmospheric_transfer(p,20d0,.01d0,20d0+real(k,real64),.01d0,y,g)
    write(91)y
   enddo
  enddo
 enddo
 close(91)
 if(trim(mode)=='bench')then
  total=0;call cpu_time(start)
  do i=1,20000
   il=real(mod(i,101)-50,real64)/10000d0
   call log_integrals(.01d0,30d0,il,.false.,4.6004d0,-.257d0,.379d0,.true.,v)
   total=total+sum(v)
  enddo
  call cpu_time(finish)
  print *, 'PAIRED_NATIVE_LOG_INTEGRALS_20000_CPU_S',finish-start,total
 endif
 print *, 'PASS native phi/quadrature/transfer words'
end program
