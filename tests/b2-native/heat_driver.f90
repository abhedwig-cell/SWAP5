program heat_driver
 use iso_fortran_env,only:real64
 use mod_linear_mixture_sensible_storage
 use mod_soil_energy08
 use mod_b2_soil_heat_response
 implicit none
 type(soil_energy08_request_t)::r
 type(soil_energy08_result_t)::a,b
 type(b2_soil_heat_response_t)::response,bad
 real(real64)::seconds,g,expected,stock,external,capacity0,capacity1,maxmass,maxaffine,skin
 integer::n,i,j,k,status,checks
 maxmass=0;maxaffine=0;checks=0
 do n=1,5,2
  do k=1,3
   seconds=900d0*k
   call setup(n,seconds,r)
   if(k==2)r%temperature0=[(10d0+i,i=1,n)]
   if(k==3)then
    ! Actual changing inventories + downward advected liquid, displaced gas.
    r%water1(1)=r%water0(1)+.01d0
    r%water_face(1)=r%dz(1)*.01d0;r%gas_face(1)=-r%water_face(1)
    r%water_boundary_t(1)=15;r%water_boundary_available(1)=.true.
   endif
   call prepare_b2_soil_heat_response(r,seconds,response)
   if(.not.response%ready.or.response%status/=B2_HEAT_OK)stop 11
   do j=1,3
    skin=5d0+5*j
    call trial_b2_soil_heat_response(response,skin,a,g)
    if(.not.a%produced)stop 12
    expected=response%conductance_w_m2_k*(skin-response%intercept_c)
    maxaffine=max(maxaffine,abs(g-expected))
    if(abs(g-expected)>1d-9)stop 13
    ! Independent inventory and external ledger, not the native residual field.
    stock=0;external=a%conductive_energy(1)-a%conductive_energy(n+1) &
     +a%water_energy(1)-a%water_energy(n+1)+a%gas_energy(1)-a%gas_energy(n+1)
    do i=1,n
     capacity0=r%material(i)%solid_heat_capacity_j_cm3_k+4.18d0*r%water0(i) &
      +.0012d0*(r%material(i)%theta_sat-r%water0(i))
     capacity1=r%material(i)%solid_heat_capacity_j_cm3_k+4.18d0*r%water1(i) &
      +.0012d0*(r%material(i)%theta_sat-r%water1(i))
     stock=stock+r%dz(i)*(capacity1*a%temperature(i)-capacity0*r%temperature0(i))
    enddo
    maxmass=max(maxmass,abs(stock-external))
    if(abs(stock-external)>E08_ENERGY_LIMIT)stop 14
    if(k==1.and.j==2.and.maxval(abs(a%temperature-15d0))>1d-10)stop 15
    call trial_b2_soil_heat_response(response,skin,b,expected)
    if(any(a%temperature/=b%temperature).or.g/=expected)stop 16
    checks=checks+1
   enddo
   r%snow_active=.true.
   call prepare_b2_soil_heat_response(r,seconds,bad)
   if(bad%ready.or.bad%native_status/=E08_DOMAIN)stop 17
   call trial_b2_soil_heat_response(response,skin,b,expected)
   if(any(a%temperature/=b%temperature).or.g/=expected)stop 18
   call prepare_b2_soil_heat_response(r,-1d0,bad)
   if(bad%ready)stop 19
  enddo
 enddo
 write(*,'(a,i0,2(1x,es24.16))')'PASS ',checks,maxmass,maxaffine
contains
 subroutine setup(n,seconds,r)
  integer,intent(in)::n
  real(real64),intent(in)::seconds
  type(soil_energy08_request_t),intent(out)::r
  integer::i,status
  r=soil_energy08_request_t()
  allocate(r%material(n),r%dz(n),r%water0(n),r%water1(n),r%temperature0(n),r%conductance(n-1))
  allocate(r%water_face(n+1),r%gas_face(n+1),r%water_in(n),r%water_out(n),r%gas_in(n),r%gas_out(n))
  allocate(r%water_source_t(n),r%gas_source_t(n),r%water_source_available(n),r%gas_source_available(n))
  do i=1,n
   call initialize_linear_mixture_sensible_storage_parameters(.5d0,1.2d0,4.18d0,.0012d0,0d0,r%material(i),status)
   if(status/=0)stop 10
  enddo
  r%dz=1;r%water0=.2d0;r%water1=r%water0;r%temperature0=15
  r%conductance=.000075d0*seconds
  r%contact=.00015d0*seconds;r%contact_t=15;r%contact_available=.true.;r%heat_available=.true.
  r%water_face=0;r%gas_face=0;r%water_in=0;r%water_out=0;r%gas_in=0;r%gas_out=0
  r%water_source_t=0;r%gas_source_t=0;r%water_source_available=.false.;r%gas_source_available=.false.
 end subroutine
end program
