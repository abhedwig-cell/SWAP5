! Experimental shared-air, massless warm surfaces. No production dispatch.
module mod_b2_shared_surface_energy
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_b2_canopy_interval
 use mod_restricted_surface_evaporation
 use mod_root_water_uptake_process
 use mod_process_hydraulic_view,only:process_hydraulic_view_t
 implicit none
 private
 integer,parameter,public::B2_ENERGY_OK=0,B2_ENERGY_INPUT=1,B2_ENERGY_DOMAIN=2,B2_ENERGY_SOLVE=3
 real(real64),parameter::sigma=5.670374419d-8,cp=1005d0,lv=2.45d6
 type,public::b2_surface_request_t
  real(real64)::seconds=0,air_c=0,pressure_pa=101325,air_q=0,air_density=1.2d0
  real(real64)::sw_down=0,lw_down=0,cover=0,lai=0,canopy_capacity_mm=0,storage_mm=0,rain_mm=0
  real(real64)::ra=0,rb=0,rf=0,stomatal=0
  ! G = conductance*(Tskin - intercept); eliminate the native heat system first.
  real(real64)::heat_conductance=0,heat_intercept_c=0,hydraulic_capacity_mm=0
  type(boesten_evaporation_parameters_t)::boesten_parameters
  type(boesten_evaporation_state_t)::boesten_state
  type(root_water_uptake_parameters_t)::root_parameters
  type(root_water_uptake_request_t)::root_request
  type(process_hydraulic_view_t)::hydraulic
  logical::experimental_enabled=.false.,frost=.false.,snow=.false.,ponding=.false.
 end type
 type,public::b2_surface_result_t
  integer::status=B2_ENERGY_INPUT,iterations=0
  logical::produced=.false.
  real(real64)::temperature(4)=0,node_q=0,residual(5)=0
  real(real64)::rn=0,h=0,le=0,g=0,energy_residual=0
  real(real64)::interception_mm=0,dew_mm=0,soil_mm=0,transpiration_mm=0,potential_transpiration_mm=0
  real(real64)::net_rain_mm=0,storage_end_mm=0,mean_wet_fraction=0,canopy_water_residual_mm=0
  real(real64),allocatable::root_sink_cm_day(:)
  type(boesten_evaporation_state_t)::boesten_candidate
 end type
 public::trial_b2_shared_surface
contains
 real(real64) function qsat(t,p) result(q)
  real(real64),intent(in)::t,p
  real(real64)::e
  e=610.78d0*exp(17.2694d0*t/(t+237.3d0))
  q=.622d0*e/(p-.378d0*e)
 end function
 subroutine radiation(r,t,f,rw,rd,rs,rn)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::t(3),f
  real(real64),intent(out)::rw,rd,rs,rn
  real(real64)::fs,fl,re,tr,a,down,up,sc,ss,su,b(3),bc,cw,cd,sl,lu
  fs=1-exp(-.4875d0*r%lai);fl=1-exp(-.5d0*r%lai)
  re=fs*.15d0;tr=1-fs;a=fs*.85d0
  down=tr*r%sw_down/(1-re*.15d0);up=.15d0*down
  sc=a*(r%sw_down+up);ss=.85d0*down;su=re*r%sw_down+tr*up
  b=sigma*(t+273.15d0)**4;bc=f*b(1)+(1-f)*b(2)
  re=fl*.02d0;tr=1-fl;a=fl*.98d0
  down=(tr*r%lw_down+re*.98d0*b(3)+a*bc)/(1-re*.02d0)
  up=.98d0*b(3)+.02d0*down
  cw=a*(r%lw_down+up-2*b(1));cd=a*(r%lw_down+up-2*b(2))
  sl=.98d0*(down-b(3));lu=re*r%lw_down+tr*up+a*bc
  rw=sc+cw;rd=sc+cd;rs=ss+sl;rn=r%sw_down-su+r%lw_down-lu
 end subroutine
 subroutine conditional_wet_temperature(r,x,f,soil,t,ok)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::x(5),f
  logical,intent(in)::soil
  real(real64),intent(out)::t
  logical,intent(out)::ok
  real(real64)::lo,hi,rl,rh,rm
  integer::i
  lo=-50;hi=65
  rl=balance(lo);rh=balance(hi);ok=rl*rh<=0
  if(.not.ok)return
  do i=1,48
   t=(lo+hi)/2;rm=balance(t)
   if(rm>0)then
    lo=t
   else
    hi=t
   endif
  enddo
 contains
  real(real64) function balance(v)result(bal)
   real(real64),intent(in)::v
   real(real64)::t3(3),rw,rd,rs,rn,resist
   t3=x(1:3)
   if(soil)then
    t3(3)=v;resist=r%rf
   else
    t3(2)=v;resist=r%rb+r%stomatal
   endif
   call radiation(r,t3,f,rw,rd,rs,rn)
   if(soil)then
    bal=rs-r%air_density*cp*(v-x(4))/r%rf-lv*r%air_density*(qsat(v,r%pressure_pa)-x(5)/1000)/resist &
       -r%heat_conductance*(v-r%heat_intercept_c)
   else
    bal=rd-r%air_density*cp*(v-x(4))/r%rb-lv*r%air_density*(qsat(v,r%pressure_pa)-x(5)/1000)/resist
   endif
  end function
 end subroutine
 subroutine evaluate(r,x,y)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::x(5)
  type(b2_surface_result_t),intent(out)::y
  type(b2_canopy_interval_result_t)::can
  type(boesten_evaporation_forcing_t)::bf
  type(boesten_evaporation_result_t)::br
  type(root_water_uptake_request_t)::rr
  type(root_water_uptake_flux_result_t)::root
  type(root_water_uptake_diagnostics_t)::diag
  real(real64)::ew,ed,es,hw,hd,hs,rw,rd,rs,f,tswet,tdwet,ep,soilpot,ha,ea,dryle
  logical::ok
  y=b2_surface_result_t();y%status=B2_ENERGY_DOMAIN
  ew=r%air_density*(qsat(x(1),r%pressure_pa)-x(5)/1000)/r%rb
  call trial_b2_canopy_interval(r%storage_mm,r%cover*r%rain_mm,ew*r%seconds,r%canopy_capacity_mm,can)
  if(can%status/=B2_CANOPY_OK)return
  f=can%mean_wet_fraction
  call radiation(r,x(1:3),f,rw,rd,rs,y%rn)
  call conditional_wet_temperature(r,x,f,.false.,tdwet,ok)
  if(.not.ok)return
  ep=max(0d0,r%air_density*(qsat(tdwet,r%pressure_pa)-x(5)/1000)/(r%rb+r%stomatal))
  rr=r%root_request;rr%potential_transpiration=(1-f)*ep*8640d0
  call evaluate_macro_feddes_drought_uptake(r%root_parameters,r%hydraulic,rr,root,diag)
  if(diag%status/=ROOT_UPTAKE_OK)return
  ed=root%actual_uptake_total/8640d0
  y%root_sink_cm_day=root%root_extraction_sink
  y%potential_transpiration_mm=rr%potential_transpiration*r%seconds/8640d0
  y%transpiration_mm=ed*r%seconds
  call conditional_wet_temperature(r,x,f,.true.,tswet,ok)
  if(.not.ok)return
  soilpot=max(0d0,r%air_density*(qsat(tswet,r%pressure_pa)-x(5)/1000)/r%rf)
  y%net_rain_mm=(1-r%cover)*r%rain_mm+can%overflow_mm
  bf%potential_bare_soil_evaporation=soilpot*8640d0
  bf%wetting_rate=y%net_rain_mm/r%seconds*8640d0
  call evaluate_boesten_evaporation_reduction(r%boesten_parameters,r%boesten_state,bf,r%seconds/86400d0,br)
  if(br%status/=BOESTEN_EVAP_AVAILABLE)return
  es=r%air_density*(qsat(x(3),r%pressure_pa)-x(5)/1000)/r%rf
  ! Signed soil dew bypasses nonnegative empirical/hydraulic evaporation limits.
  es=min(es,br%empirical_bare_soil_evaporation_demand/8640d0,r%hydraulic_capacity_mm/r%seconds)
  hw=r%air_density*cp*(x(1)-x(4))/r%rb
  hd=r%air_density*cp*(x(2)-x(4))/r%rb
  hs=r%air_density*cp*(x(3)-x(4))/r%rf
  ha=r%air_density*cp*(x(4)-r%air_c)/r%ra
  ea=r%air_density*(x(5)/1000-r%air_q)/r%ra
  y%h=f*hw+(1-f)*hd+hs;y%le=lv*(f*ew+ed+es)
  y%g=r%heat_conductance*(x(3)-r%heat_intercept_c)
  y%residual(1)=rw-hw-lv*ew
  if(1-f>1d-8)then
   dryle=lv*ed/(1-f);y%residual(2)=rd-hd-dryle
  else
   y%residual(2)=x(2)-tdwet
  endif
  y%residual(3)=rs-hs-lv*es-y%g
  y%residual(4)=y%h-ha;y%residual(5)=lv*(f*ew+ed+es-ea)
  y%energy_residual=y%rn-y%h-y%le-y%g
  y%temperature=x(1:4);y%node_q=x(5)/1000;y%mean_wet_fraction=f
  y%interception_mm=can%evaporation_mm;y%dew_mm=can%dew_mm;y%storage_end_mm=can%storage_end_mm
  y%soil_mm=es*r%seconds;y%boesten_candidate=br%candidate_state
  y%canopy_water_residual_mm=r%storage_mm+r%cover*r%rain_mm+can%dew_mm-can%evaporation_mm-can%overflow_mm-can%storage_end_mm
  y%status=B2_ENERGY_OK
 end subroutine
 subroutine trial_b2_shared_surface(r,y)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(out)::y
  type(b2_surface_result_t)::base,plus,minus,candidate
  type(root_water_uptake_request_t)::probe
  type(root_water_uptake_flux_result_t)::probe_flux
  type(root_water_uptake_diagnostics_t)::probe_diagnostic
  real(real64)::x(5),xp(5),xm(5),a(5,6),delta(5),norm,scale,pivot,factor,tmp(6)
  integer::it,j,k,m,back
  y=b2_surface_result_t()
  if(.not.r%experimental_enabled)return
  y%status=B2_ENERGY_DOMAIN
  if(r%frost.or.r%snow.or.r%ponding)return
  y%status=B2_ENERGY_INPUT
  if(.not.all(ieee_is_finite([r%seconds,r%air_c,r%pressure_pa,r%air_q,r%air_density,r%sw_down,r%lw_down, &
   r%cover,r%lai,r%canopy_capacity_mm,r%storage_mm,r%rain_mm,r%ra,r%rb,r%rf,r%stomatal, &
   r%heat_conductance,r%heat_intercept_c,r%hydraulic_capacity_mm])))return
  if(r%seconds<=0.or.r%pressure_pa<60000.or.r%pressure_pa>110000.or.r%air_q<0.or.r%air_q>.05d0)return
  if(r%air_c<0.or.r%air_c>50.or.r%air_density<=0.or.r%sw_down<0.or.r%lw_down<0)return
  if(r%cover<=0.or.r%cover>=1.or.r%lai<=0.or.min(r%ra,r%rb,r%rf)<=0.or.r%stomatal<0)return
  if(r%heat_conductance<0.or.r%hydraulic_capacity_mm<0)return
  if(.not.allocated(r%hydraulic%pressure_head).or..not.allocated(r%hydraulic%water_content))return
  if(any(.not.ieee_is_finite(r%hydraulic%pressure_head)).or.any(.not.ieee_is_finite(r%hydraulic%water_content)))return
  ! Validate the root CDF even if a completely wet canopy has zero dry demand.
  probe=r%root_request;probe%potential_transpiration=1d-6
  call evaluate_macro_feddes_drought_uptake(r%root_parameters,r%hydraulic,probe,probe_flux,probe_diagnostic)
  if(probe_diagnostic%status/=ROOT_UPTAKE_OK)return
  x=[r%air_c,r%air_c,r%heat_intercept_c,r%air_c,r%air_q*1000]
  do it=1,60
   call evaluate(r,x,base)
   if(base%status/=B2_ENERGY_OK)then
    y=base;return
   endif
   norm=maxval(abs(base%residual))
   if(norm<1d-5)then
    if(minval(x(1:4))<0)then
     y%status=B2_ENERGY_DOMAIN;return
    endif
    ! No fog/supersaturated-air reservoir is represented in this closure.
    if(x(5)/1000>qsat(x(4),r%pressure_pa)+1d-8)then
     y%status=B2_ENERGY_DOMAIN;return
    endif
    y=base;y%iterations=it;y%produced=.true.;return
   endif
   do j=1,5
    xp=x;xm=x;xp(j)=xp(j)+1d-4;xm(j)=xm(j)-1d-4
    call evaluate(r,xp,plus);call evaluate(r,xm,minus)
    if(plus%status/=0.or.minus%status/=0)then
     y%status=B2_ENERGY_SOLVE;return
    endif
    a(:,j)=(plus%residual-minus%residual)/2d-4
   enddo
   a(:,6)=-base%residual
   do k=1,5
    m=k-1+maxloc(abs(a(k:5,k)),dim=1);tmp=a(k,:);a(k,:)=a(m,:);a(m,:)=tmp
    pivot=a(k,k)
    if(abs(pivot)<1d-12)then
     y%status=B2_ENERGY_SOLVE;return
    endif
    a(k,k:6)=a(k,k:6)/pivot
    do j=k+1,5
     factor=a(j,k);a(j,k:6)=a(j,k:6)-factor*a(k,k:6)
    enddo
   enddo
   do k=5,1,-1
    delta(k)=a(k,6)-sum(a(k,k+1:5)*delta(k+1:5))
   enddo
   scale=1
   do back=1,20
    xp=x+scale*delta
    if(minval(xp(1:4))>-50.and.maxval(xp(1:4))<65.and.xp(5)>0.and.xp(5)<50)then
     call evaluate(r,xp,candidate)
     if(candidate%status==0)then
      if(maxval(abs(candidate%residual))<norm)exit
     endif
    endif
    scale=scale/2
   enddo
   if(back>20)exit
   x=xp
  enddo
  y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE
 end subroutine
end module
