program heat_caloric_driver
 use iso_fortran_env,only:real64
 use mod_linear_mixture_sensible_storage
 use mod_soil_energy08
 use mod_b2_soil_heat_response
 implicit none
 type(soil_energy08_request_t)::r,p
 type(soil_energy08_result_t)::a,b
 type(b2_soil_heat_response_t)::response,default_response,false_response,bad
 real(real64)::g,liquid,expected,stock,external,c0,c1,err,skin,seconds,maxenergy,maxaffine,again
 integer::n,i,j,k,checks
 maxenergy=0;maxaffine=0;checks=0
 do n=1,5,2
  seconds=900d0
  do k=-1,1
   call setup(n,seconds,r)
   r%water1(1)=r%water0(1)+k*.01d0
   r%water_face(1)=k*.01d0;r%gas_face(1)=-r%water_face(1)
   call prepare_b2_soil_heat_response(r,seconds,response,.true.)
   if(.not.response%ready)stop 11
   call prepare_b2_soil_heat_response(r,seconds,default_response)
   call prepare_b2_soil_heat_response(r,seconds,false_response,.false.)
   if(.not.default_response%ready.or..not.false_response%ready)stop 12
   if(default_response%conductance_w_m2_k/=false_response%conductance_w_m2_k.or. &
    default_response%intercept_c/=false_response%intercept_c)stop 13
   do j=1,4
    skin=5d0*j
    call trial_b2_soil_heat_response(response,skin,a,g,liquid)
    if(.not.a%produced)stop 14
    expected=response%conductance_w_m2_k*(skin-response%intercept_c)
    err=abs(g-expected)
    expected=response%top_liquid_slope_w_m2_k*skin+response%top_liquid_intercept_w_m2
    err=max(err,abs(liquid-expected));maxaffine=max(maxaffine,err)
    if(err>1d-9)stop 15
    ! Independent direct native request: no response coefficient reconstruction.
    p=r;p%contact_t(1)=skin;p%water_boundary_t(1)=skin
    call trial_soil_energy08(p,b)
    if(.not.b%produced.or.any(a%temperature/=b%temperature))stop 16
    if(abs(liquid-b%water_energy(1)*1d4/seconds)>1d-12)stop 17
    stock=0;external=a%conductive_energy(1)-a%conductive_energy(n+1) &
     +a%water_energy(1)-a%water_energy(n+1)+a%gas_energy(1)-a%gas_energy(n+1)
    do i=1,n
     c0=1.2d0+4.18d0*r%water0(i)+.0012d0*(.5d0-r%water0(i))
     c1=1.2d0+4.18d0*r%water1(i)+.0012d0*(.5d0-r%water1(i))
     stock=stock+r%dz(i)*(c1*a%temperature(i)-c0*r%temperature0(i))
    enddo
    err=abs(stock-external);maxenergy=max(maxenergy,err)
    if(err>E08_ENERGY_LIMIT)stop 18
    if(k==0.and.liquid/=0)stop 19
    call trial_b2_soil_heat_response(default_response,skin,a,g)
    call trial_b2_soil_heat_response(false_response,skin,b,again)
    if(g/=again.or.any(a%temperature/=b%temperature))stop 20
    checks=checks+1
   enddo
   p=r;p%phase_change_active=.true.
   call prepare_b2_soil_heat_response(p,seconds,bad,.true.)
   if(bad%ready.or.bad%native_status/=E08_DOMAIN)stop 21
   call trial_b2_soil_heat_response(response,skin,a,g,liquid)
   call trial_b2_soil_heat_response(response,skin,b,again)
   if(g/=again.or.any(a%temperature/=b%temperature))stop 22
  enddo
 enddo
 write(*,'(a,i0,2(1x,es24.16))')'PASS ',checks,maxenergy,maxaffine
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
  r%water_boundary_available=.true.;r%gas_boundary_available=.true.
  r%water_boundary_t=15;r%gas_boundary_t=15
  r%water_source_t=0;r%gas_source_t=0;r%water_source_available=.false.;r%gas_source_available=.false.
 end subroutine
end program
