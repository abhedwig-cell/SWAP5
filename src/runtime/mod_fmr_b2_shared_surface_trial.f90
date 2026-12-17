! Experimental B2 shared air/surface trial. No state publication or solver ownership.
! Native units: water cm/day, time day; energy W/m2, temperature C, pressure kPa.
module mod_fmr_b2_shared_surface_trial
 use iso_fortran_env, only: real64
 use ieee_arithmetic, only: ieee_is_finite
 use mod_rutter_interception_process
 use mod_rutter_source_window_processor
 use mod_interception_source_window_runtime
 use mod_restricted_surface_evaporation
 use mod_root_water_uptake_process
 use mod_process_hydraulic_view
 use mod_soil_water_solver_contract, only: soil_water_physical_state_t
 use mod_surface_evaporation_capacity_contract
 implicit none
 private
 real(real64),parameter :: cp=1004.67d0,rd=287.05d0,g=9.81d0,kappa=.4d0,sigma=5.670374419d-8, &
   conv=8640d0,lvref=2.45d6,virt=.609133d0
 real(real64),parameter,public :: B2_CANOPY_WATER_HEAT_CAPACITY=4.18d0
 integer,parameter,public :: B2_SHARED_OK=0,B2_SHARED_INVALID=1,B2_SHARED_NO_ROOT=2,B2_SHARED_UNSUPPORTED=3
 type,public :: b2_surface_forcing_t
   real(real64) :: t=0,q=0,p=0,ps=0,wind=0,z=0,h=0,d=0,z0m=0,z0h=0,blh=0
   ! Opt-in local finite-depth K-profile diagnostic; strict MOST remains default.
   logical :: finite_depth_exchange=.false.
   logical :: convective_gustiness=.false.
   ! Beljaars-Holtslag stable functions, literature domain 0 <= zeta < 10.
   logical :: extended_stable_bh=.false.
   real(real64) :: sw=0,lw=0,fs=0,fl=0,ac=.15d0,asoil=.15d0,ec=.98d0,es=.98d0
   real(real64) :: rb=0,rf=0,rstom=0,soil_t=0,soil_conductance=0
   ! Explicit mean heat flux into other vegetation storage from a coupled trial.
   real(real64) :: vegetation_storage_flux=0
   ! Optional sensible warming of liquid delivered from soil to evaporating
   ! surfaces. Capacity J/cm3/K; supply temperature one value per root node.
   real(real64) :: water_heat_capacity_j_cm3_k=0,soil_water_temperature_c=0
   real(real64),allocatable :: root_water_temperature_c(:)
   logical :: canopy_heat_active=.false.,rain_temperature_available=.false.
   real(real64) :: canopy_sensible_start_j_cm2=0,rain_temperature_c=0
 end type
 type,public :: b2_surface_result_t
   integer :: status=B2_SHARED_INVALID,iterations=0,unsupported_mask=0
   real(real64) :: wet_t=0,dry_t=0,soil_t=0,node_t=0,node_q=0,zeta=0,ra=0
   real(real64) :: effective_wind=0,convective_speed=0
   real(real64) :: reflected_shortwave_w_m2=0,effective_shortwave_albedo=0
   real(real64) :: rn=0,h_up=0,le_up=0,ground_heat=0,vegetation_storage_flux=0
   real(real64) :: le_wet=0,le_dry=0,le_soil=0,energy_residual=0,vapour_residual=0
   real(real64) :: root_water_sensible_heating=0,soil_water_sensible_heating=0
   real(real64) :: canopy_sensible_heating=0,canopy_sensible_end_j_cm2=0
   real(real64) :: gross_rain_cm_day=0,direct_rain_cm_day=0,overflow_cm_day=0,net_rain_temperature_c=0
   real(real64) :: soil_potential=0,soil_empirical=0,soil_hydraulic=0,soil_actual=0
   real(real64) :: transpiration_potential=0,transpiration_actual=0,interception_actual=0
   real(real64) :: wet_reference_dry_t=0,wet_reference_soil_t=0,soil_reference_residual=0,dry_reference_residual=0
   real(real64) :: max_equation_residual=0
   type(rutter_interval_result_t) :: canopy
   type(rutter_source_trial_t) :: canopy_trial
   type(boesten_evaporation_result_t) :: boesten
   type(root_water_uptake_flux_result_t) :: root
 end type
 public :: solve_b2_surface_trial, b2_reference_admitted, b2_transfer_integrals, b2_effective_wind
contains
 pure real(real64) function qsat(t,p)
   real(real64),intent(in)::t,p
   real(real64)::e
   e=.6108d0*exp(17.27d0*t/(t+237.3d0))
   qsat=.622d0*e/(p-.378d0*e)
 end function
 pure real(real64) function latent(t)
   real(real64),intent(in)::t
   latent=2501000d0-2361d0*t
 end function
 pure subroutine psi(z,pm,ph)
   real(real64),intent(in)::z
   real(real64),intent(out)::pm,ph
   real(real64)::x,c
   if(z<0)then
     x=(1-16*z)**.25d0
     pm=2*log((1+x)/2)+log((1+x*x)/2)-2*atan(x)+acos(-1d0)/2
     ph=2*log((1+x*x)/2)
   else
     c=-(2d0/3)*(z-5d0/.35d0)*exp(-.35d0*z)-(2d0/3)*5d0/.35d0
     pm=-z+c
     ph=1-(1+2*z/3)**1.5d0+c
   end if
 end subroutine
 ! Finite-depth continuation: match the existing local MOST diffusivity at
 ! 0.1 BLH, then multiply K by [(BLH-z)/(BLH-z_match)]^2 above it.
 ! This is a local-gradient approximation inspired by boundary-layer K
 ! profiles; it is NOT a nonlocal convective closure or local BLH estimate.
 pure logical function b2_reference_admitted(f) result(ok)
   type(b2_surface_forcing_t),intent(in)::f
   ok=.false.
   if(.not.all(ieee_is_finite([f%h,f%d,f%z,f%z0m,f%z0h,f%blh])))return
   if(f%h<=0.or.f%d<0.or.f%d>=f%h.or.f%z<5*f%h.or.min(f%z0m,f%z0h)<=0.or. &
      f%z-f%d<=max(f%z0m,f%z0h).or.f%blh<=0)return
   if(f%z<=.1d0*f%blh)then
     ok=.true.
   else if(f%finite_depth_exchange)then
     ! Below the inversion; both roughness intercepts must be below match.
     ok=f%z<f%blh.and..1d0*f%blh-f%d>max(f%z0m,f%z0h)
   end if
 end function
 pure subroutine local_phi(z,pm,ph)
   real(real64),intent(in)::z
   real(real64),intent(out)::pm,ph
   real(real64)::c
   if(z<0)then
     pm=(1-16*z)**(-.25d0);ph=(1-16*z)**(-.5d0)
   else
     c=(2d0/3)*(6-.35d0*z)*exp(-.35d0*z)
     pm=1+z*(1+c);ph=1+z*(sqrt(1+2*z/3)+c)
   end if
 end subroutine
 pure subroutine b2_transfer_integrals(f,zeta,fm,fh,ok)
   type(b2_surface_forcing_t),intent(in)::f
   real(real64),intent(in)::zeta
   real(real64),intent(out)::fm,fh
   logical,intent(out)::ok
   real(real64)::ze,pm,ph,pm0,ph0,xc,dx,x,weight,taper,am,ah
   integer::i
   integer,parameter::n=128
   ok=.false.;fm=0;fh=0
   if(.not.b2_reference_admitted(f).or..not.ieee_is_finite(zeta))return
   ze=f%z-f%d
   call psi(zeta,pm,ph);call psi(zeta*f%z0m/ze,pm0,ph0)
   fm=log(ze/f%z0m)-pm+pm0
   call psi(zeta*f%z0h/ze,pm0,ph0)
   fh=log(ze/f%z0h)-ph+ph0
   if(f%z>.1d0*f%blh)then
     xc=.1d0*f%blh-f%d;dx=(ze-xc)/n;am=0;ah=0
     do i=0,n
       x=xc+i*dx
       taper=((f%blh-f%d-xc)/(f%blh-f%d-x))**2-1
       call local_phi(zeta*x/ze,pm,ph)
       weight=2
       if(mod(i,2)==1)weight=4
       if(i==0.or.i==n)weight=1
       am=am+weight*taper*pm/x
       ah=ah+weight*taper*ph/x
     end do
     fm=fm+am*dx/3;fh=fh+ah*dx/3
   end if
   ok=all(ieee_is_finite([fm,fh])).and.min(fm,fh)>0
 end subroutine
 pure subroutine radiation(f,tw,td,ts,wet,rn,rw,rdry,rs,reflected_sw)
   type(b2_surface_forcing_t),intent(in)::f
   real(real64),intent(in)::tw,td,ts,wet
   real(real64),intent(out)::rn,rw,rdry,rs
   real(real64),optional,intent(out)::reflected_sw
   real(real64)::r,t,a,ds,us,sc,ss,su,bw,bd,bs,bc,dl,ul,lu
   r=f%fs*f%ac;t=1-f%fs;a=f%fs*(1-f%ac)
   ds=t*f%sw/(1-r*f%asoil);us=f%asoil*ds
   sc=a*(f%sw+us);ss=(1-f%asoil)*ds;su=r*f%sw+t*us
   if(present(reflected_sw))reflected_sw=su
   bw=sigma*(tw+273.15d0)**4;bd=sigma*(td+273.15d0)**4;bs=sigma*(ts+273.15d0)**4
   bc=wet*bw+(1-wet)*bd
   r=f%fl*(1-f%ec);t=1-f%fl;a=f%fl*f%ec
   dl=(t*f%lw+r*f%es*bs+a*bc)/(1-r*(1-f%es))
   ul=f%es*bs+(1-f%es)*dl
   rw=sc+a*(f%lw+ul-2*bw);rdry=sc+a*(f%lw+ul-2*bd);rs=ss+f%es*(dl-bs)
   lu=r*f%lw+t*ul+a*bc
   rn=f%sw-su+f%lw-lu
 end subroutine
 ! Beljaars-type gustiness (ECMWF land formulation, beta=1).
 ! Given fixed trial temperatures/humidity and transfer integrals, solve
 ! Ueff^2=U^2+wstar^2, wstar^3=BLH*g*(Tvn-Tv)/(Tv*ra),
 ! ra=fm*fh/(kappa^2*Ueff). The positive solution is unique for U>0.
 ! No empirical wind floor or flux clipping; nonpositive buoyancy has wstar=0.
 pure subroutine b2_effective_wind(wind,blh,tv,tvn,fm,fh,ueff,wstar)
   real(real64),intent(in)::wind,blh,tv,tvn,fm,fh
   real(real64),intent(out)::ueff,wstar
   real(real64)::a,b,lo,hi,y
   integer::i
   ueff=wind;wstar=0
   if(tvn<=tv)return
   a=blh*g*(tvn-tv)*kappa*kappa/(tv*fm*fh)
   b=a**(2d0/3d0)
   lo=wind**(2d0/3d0)
   hi=max((2*wind*wind)**(1d0/3d0),sqrt(2*b))
   do i=1,48
     y=(lo+hi)/2
     if(y**3-b*y-wind*wind>0)then
       hi=y
     else
       lo=y
     end if
   end do
   ueff=((lo+hi)/2)**1.5d0
   wstar=(a*ueff)**(1d0/3d0)
 end subroutine
 ! -100 is an explicit numerical continuation envelope, not a physical
 ! qualification range. Stable bounds are unchanged.
 pure logical function stability_allowed(zeta,gustiness,extended_stable,margin)
   real(real64),intent(in)::zeta,margin
   logical,intent(in)::gustiness,extended_stable
   real(real64)::lower,upper
   lower=-1;upper=1
   if(gustiness)lower=-100
   if(extended_stable)upper=10
   stability_allowed=zeta<upper-margin.and.zeta>lower+margin
 end function
 pure logical function valid_x(x,gustiness,extended_stable)
   real(real64),intent(in)::x(6)
   logical,intent(in)::gustiness,extended_stable
   valid_x=all(ieee_is_finite(x)).and.all(x(1:4)>-35d0).and.all(x(1:4)<65d0).and. &
       x(5)>0d0.and.x(5)<60d0.and.stability_allowed(x(6),gustiness,extended_stable,0d0)
 end function
 subroutine solve_b2_surface_trial(f,window,accepted_canopy,endpoint,canopy_template,boesten_params,accepted_boesten, &
      hydraulic,capacity_provider,root_params,root_template,result)
   type(b2_surface_forcing_t),intent(in)::f
   type(interception_source_window_t),intent(in)::window
   type(rutter_source_state_t),intent(in)::accepted_canopy
   real(real64),intent(in)::endpoint
   type(rutter_interval_input_t),intent(in)::canopy_template
   type(boesten_evaporation_parameters_t),intent(in)::boesten_params
   type(boesten_evaporation_state_t),intent(in)::accepted_boesten
   type(soil_water_physical_state_t),intent(in)::hydraulic
   class(surface_evaporation_capacity_provider_t),intent(in)::capacity_provider
   type(root_water_uptake_parameters_t),intent(in)::root_params
   type(root_water_uptake_request_t),intent(in)::root_template
   type(b2_surface_result_t),intent(out)::result
   type(process_hydraulic_view_t)::view
   type(surface_evaporation_capacity_result_t)::capacity
   type(b2_surface_result_t)::r,rt
   real(real64)::x(6),y(6),res(6),res2(6),jac(6,6),delta(6),eps,fac,err,ta,rho,dt,root_reference_t
   integer::i,j,n,b,nstart
   logical::ok,good,solved
   result=b2_surface_result_t()
   if(.not.all(ieee_is_finite([f%t,f%q,f%p,f%ps,f%wind,f%z,f%h,f%d,f%z0m,f%z0h,f%blh, &
     f%sw,f%lw,f%fs,f%fl,f%ac,f%asoil,f%ec,f%es,f%rb,f%rf,f%rstom,f%soil_t,f%soil_conductance,f%vegetation_storage_flux])))return
   if(f%t<=-35.or.f%t>=50.or.f%q<=0.or.f%q>=.06.or.f%p<=40.or.f%ps<f%p.or.f%ps>120.or.f%wind<=0)return
   if(.not.b2_reference_admitted(f))return
   if(min(f%rb,f%rf)<=0.or.f%rstom<0.or.f%soil_conductance<=0.or.f%sw<0.or.f%lw<0.or. &
      min(f%fs,f%fl,f%ac,f%asoil,f%ec,f%es)<0.or.max(f%fs,f%fl,f%ac,f%asoil,f%ec,f%es)>=1)return
   if(.not.ieee_is_finite(f%water_heat_capacity_j_cm3_k).or.f%water_heat_capacity_j_cm3_k<0)return
   root_reference_t=f%soil_t
   if(f%water_heat_capacity_j_cm3_k>0)then
     if(.not.ieee_is_finite(f%soil_water_temperature_c).or.f%soil_water_temperature_c<=0)return
     if(.not.allocated(f%root_water_temperature_c))return
     if(size(f%root_water_temperature_c)/=hydraulic%active_nodes)return
     if(.not.all(ieee_is_finite(f%root_water_temperature_c)).or.any(f%root_water_temperature_c<=0))return
     if(root_template%rooted_nodes>hydraulic%active_nodes.or.root_template%rooted_nodes<0)return
     if(root_template%rooted_nodes>0)then
       n=root_template%rooted_nodes
       if(.not.allocated(root_template%cumulative_root_fraction))return
       if(size(root_template%cumulative_root_fraction)/=n+1)return
       root_reference_t=sum(f%root_water_temperature_c(1:n)* &
          (root_template%cumulative_root_fraction(2:n+1)-root_template%cumulative_root_fraction(1:n)))
     end if
   end if
   if(f%canopy_heat_active)then
     if(.not.all(ieee_is_finite([f%canopy_sensible_start_j_cm2,f%rain_temperature_c])))return
     if(accepted_canopy%canopy_storage()>canopy_template%canopy_storage_capacity_cm)return
     if(accepted_canopy%canopy_storage()>0)then
       if(f%canopy_sensible_start_j_cm2<=0.or.f%canopy_sensible_start_j_cm2> &
         B2_CANOPY_WATER_HEAT_CAPACITY*accepted_canopy%canopy_storage()*65d0)return
     else
       if(f%canopy_sensible_start_j_cm2/=0)return
     end if
     if(.not.window%valid())return
     if(window%aggregate_value()>0)then
       if(.not.f%rain_temperature_available.or.f%rain_temperature_c<=0.or.f%rain_temperature_c>65)return
     end if
   end if
   if(canopy_template%wetness_law/=RUTTER_WETNESS_LINEAR_STORAGE)return
   if(canopy_template%surface_irrigation_cm_per_day/=0.or.hydraulic%ponding_depth>1d-10.or.f%soil_t<=0)then
      result%status=B2_SHARED_UNSUPPORTED;return
   end if
   dt=endpoint-accepted_canopy%accepted_until()
   if(.not.ieee_is_finite(dt).or.dt<=0)return
   call build_process_hydraulic_view(hydraulic,view,ok)
   if(.not.ok)return
   call capacity_provider%evaluate(hydraulic,capacity)
   if(capacity%status/=SURFACE_EVAP_CAPACITY_AVAILABLE.or..not.ieee_is_finite(capacity%evaporation_capacity))return
   if(capacity%evaporation_capacity<0)return
   ta=(f%t+273.15d0)*(f%ps/f%p)**(rd/cp)-273.15d0
   rho=f%p*1000/(rd*(f%t+273.15d0)*(1+virt*f%q))
   solved=.false.
   ! Multiple initial guesses as a recovery policy, not proof of root uniqueness.
   do nstart=1,3
     x=[ta+4d0*(nstart-2),ta+4d0*(nstart-2),f%soil_t,ta,1000*f%q,0d0]
     do i=1,60
       call evaluate(x,res,r,ok)
       if(.not.ok)exit
       err=maxval(abs(res))
       if(err<1d-5)then
         solved=.true.;exit
       end if
       good=.true.
       do j=1,6
         y=x;eps=1d-5*max(1d0,abs(x(j)));y(j)=x(j)+eps
         call evaluate(y,res2,rt,ok)
         if(.not.ok)then
           y(j)=x(j)-eps;eps=-eps
           call evaluate(y,res2,rt,ok)
         end if
         if(.not.ok)then
           good=.false.;exit
         end if
         jac(:,j)=(res2-res)/eps
       end do
       if(.not.good)exit
       call linear_solve(jac,-res,delta,ok)
       if(.not.ok)exit
       fac=1
       good=.false.
       do b=1,24
         y=x+fac*delta
         call evaluate(y,res2,rt,ok)
         if(ok)then
           if(maxval(abs(res2))<err)then
             good=.true.;exit
           end if
         end if
         fac=fac/2
       end do
       if(.not.good)exit
       x=y
     end do
     if(solved)exit
   end do
   if(.not.solved)then
     result%status=B2_SHARED_NO_ROOT;return
   end if
   ! Explicit diagnostic bits: 1 freezing, 2 node supersaturation,
   ! 4 stability range, 8 wet dew, 16 dry dew, 32 soil dew.
   ! No unsupported candidate is accepted or used as a water source.
   if(minval(x(1:4))<=0)result%unsupported_mask=ior(result%unsupported_mask,1)
   if(x(5)/1000>qsat(x(4),f%ps)+1d-9)result%unsupported_mask=ior(result%unsupported_mask,2)
   if(.not.stability_allowed(x(6),f%convective_gustiness,f%extended_stable_bh,.0001d0)) &
       result%unsupported_mask=ior(result%unsupported_mask,4)
   if(qsat(x(1),f%ps)<x(5)/1000-1d-9)result%unsupported_mask=ior(result%unsupported_mask,8)
   if(qsat(x(2),f%ps)<x(5)/1000-1d-9)result%unsupported_mask=ior(result%unsupported_mask,16)
   if(qsat(x(3),f%ps)<x(5)/1000-1d-9)result%unsupported_mask=ior(result%unsupported_mask,32)
   if(result%unsupported_mask/=0)then
     result%status=B2_SHARED_UNSUPPORTED;return
   end if
   r%status=B2_SHARED_OK;r%iterations=i;r%max_equation_residual=maxval(abs(res))
   result=r
 contains
   subroutine evaluate(xx,rr,a,valid)
     real(real64),intent(in)::xx(6)
     real(real64),intent(out)::rr(6)
     type(b2_surface_result_t),intent(out)::a
     logical,intent(out)::valid
     real(real64)::tw,td,ts,tn,qn,zeta,ze,pm,ph,pm0,ph0,fm,fh,ri,ra,ha,ea,tv,tvn,ueff,wstar
     real(real64)::rw,rdry,rs,rn,hw,hd,hs,ew,ed,ee,wet,dry,wd,sd,gheat,tref,eref,lo,hi
     real(real64)::rlo,rhi,rm,ref_rn,ref_w,ref_d,ref_s,dry_sensible,wet_sensible,captured,water_heat_input
     type(rutter_interval_input_t)::ct
     type(rutter_diagnostics_t)::cd
     type(boesten_evaporation_forcing_t)::bf
     type(root_water_uptake_request_t)::rq
     type(root_water_uptake_diagnostics_t)::rootdiag
     integer::status,l,which
     valid=.false.;a=b2_surface_result_t();rr=huge(1d0)
     if(.not.valid_x(xx,f%convective_gustiness,f%extended_stable_bh))return
     tw=xx(1);td=xx(2);ts=xx(3);tn=xx(4);qn=xx(5)/1000;zeta=xx(6)
     ze=f%z-f%d
     call b2_transfer_integrals(f,zeta,fm,fh,valid)
     if(.not.valid)return
     valid=.false.
     tv=(ta+273.15d0)*(1+virt*f%q);tvn=(tn+273.15d0)*(1+virt*qn)
     ueff=f%wind;wstar=0
     if(f%convective_gustiness)call b2_effective_wind(f%wind,f%blh,tv,tvn,fm,fh,ueff,wstar)
     ra=fm*fh/(kappa*kappa*ueff)
     ha=rho*cp*(tn-ta)/ra;ea=rho*(qn-f%q)/ra
     ri=g*ze*(tv-tvn)/(tv*ueff*ueff)
     hw=rho*cp*(tw-tn)/f%rb;hd=rho*cp*(td-tn)/f%rb;hs=rho*cp*(ts-tn)/f%rf
     ew=max(0d0,rho*(qsat(tw,f%ps)-qn)/f%rb)
     ct=canopy_template
     ct%interception_evaporation_capacity_cm_per_day=ew*conv
     ct%potential_transpiration_dry_cm_per_day=0;ct%potential_transpiration_wet_cm_per_day=0
     call prepare_rutter_source_trial(window,accepted_canopy,endpoint,ct,a%canopy,a%canopy_trial,cd,status, &
        dynamic_energy_demand=.true.)
     if(status/=RUTTER_WINDOW_OK)return
     wet=a%canopy%wet_canopy_fraction;dry=1-wet
     ! Conditional unstressed dry canopy and saturated soil references, each
     ! at the common node and current other surface temperatures.
     do which=1,2
       lo=-35d0;hi=65d0
       call reference_residual(lo,tw,td,ts,tn,qn,wet,which,rlo,eref)
       call reference_residual(hi,tw,td,ts,tn,qn,wet,which,rhi,eref)
       if(rlo<0.or.rhi>0)return
       do l=1,45
         tref=(lo+hi)/2
         call reference_residual(tref,tw,td,ts,tn,qn,wet,which,rm,eref)
         if(rm>0)then
           lo=tref
         else
           hi=tref
         end if
       end do
       if(which==1)then
         a%wet_reference_dry_t=tref;a%dry_reference_residual=rm
         wd=max(0d0,eref)*conv
       else
         a%wet_reference_soil_t=tref;a%soil_reference_residual=rm
         sd=max(0d0,eref)*conv
       end if
     end do
     ct%potential_transpiration_dry_cm_per_day=wd
     call prepare_rutter_source_trial(window,accepted_canopy,endpoint,ct,a%canopy,a%canopy_trial,cd,status, &
        dynamic_energy_demand=.true.)
     if(status/=RUTTER_WINDOW_OK)return
     rq=root_template;rq%potential_transpiration=a%canopy%potential_transpiration_cm_per_day
     call evaluate_macro_feddes_drought_uptake(root_params,view,rq,a%root,rootdiag)
     if(rootdiag%status/=ROOT_UPTAKE_OK)return
     a%transpiration_potential=rq%potential_transpiration;a%transpiration_actual=a%root%actual_uptake_total
     bf%potential_bare_soil_evaporation=sd;bf%wetting_rate=a%canopy%net_rain_cm_per_day
     call evaluate_boesten_evaporation_reduction(boesten_params,accepted_boesten,bf,dt,a%boesten)
     if(a%boesten%status/=BOESTEN_EVAP_AVAILABLE)return
     a%soil_potential=sd;a%soil_empirical=a%boesten%empirical_bare_soil_evaporation_demand
     a%soil_hydraulic=capacity%evaporation_capacity
     ee=max(0d0,min(rho*(qsat(ts,f%ps)-qn)/f%rf,a%soil_empirical/conv,a%soil_hydraulic/conv))
     a%soil_actual=ee*conv
     a%interception_actual=a%canopy%reservoir_outflow_cm_per_day
     ed=wd/conv
     if(dry>1d-10)ed=a%transpiration_actual/(dry*conv)
     ! Demand is computed from the conditional unstressed surface; actual
     ! transpiration is the root sink, not a second Penman demand.
     call radiation(f,tw,td,ts,wet,rn,rw,rdry,rs,a%reflected_shortwave_w_m2)
     if(f%sw>0)a%effective_shortwave_albedo=a%reflected_shortwave_w_m2/f%sw
     gheat=f%soil_conductance*(ts-f%soil_t)
     a%le_wet=latent(tw)*a%interception_actual/conv
     a%le_dry=latent(td)*a%transpiration_actual/conv
     a%le_soil=latent(ts)*ee
     a%h_up=ha;a%rn=rn;a%ground_heat=gheat;a%vegetation_storage_flux=f%vegetation_storage_flux
     a%le_up=a%le_wet+a%le_dry+a%le_soil
     dry_sensible=0
     if(f%water_heat_capacity_j_cm3_k>0)then
       a%root_water_sensible_heating=f%water_heat_capacity_j_cm3_k/8.64d0* &
           sum(a%root%root_extraction_sink*(td-f%root_water_temperature_c))
       a%soil_water_sensible_heating=f%water_heat_capacity_j_cm3_k/8.64d0*a%soil_actual*(ts-f%soil_water_temperature_c)
       dry_sensible=f%water_heat_capacity_j_cm3_k*1000*ed*(td-root_reference_t)
       if(dry>1d-10)dry_sensible=a%root_water_sensible_heating/dry
     end if
     wet_sensible=0
     if(f%canopy_heat_active)then
       ! The source interval is a uniform observed/declared rain-rate event,
       ! not an assumed 24 h distribution. Separate direct rain and overflow.
       a%gross_rain_cm_day=a%canopy_trial%gross_rain_amount()/dt
       captured=a%gross_rain_cm_day*ct%vegetation_cover_fraction
       if(ct%canopy_storage_capacity_cm==0)captured=0
       a%direct_rain_cm_day=a%gross_rain_cm_day-captured
       a%overflow_cm_day=a%canopy%net_rain_cm_per_day-a%direct_rain_cm_day
       if(a%overflow_cm_day< -1d-10)return
       a%overflow_cm_day=max(0d0,a%overflow_cm_day)
       a%canopy_sensible_end_j_cm2=B2_CANOPY_WATER_HEAT_CAPACITY*a%canopy%candidate_state%canopy_storage_cm*tw
       water_heat_input=captured*f%rain_temperature_c
       a%canopy_sensible_heating=((a%canopy_sensible_end_j_cm2-f%canopy_sensible_start_j_cm2)/dt+ &
           B2_CANOPY_WATER_HEAT_CAPACITY*((a%overflow_cm_day+a%interception_actual)*tw-water_heat_input))/8.64d0
       if(wet>0)then
         wet_sensible=a%canopy_sensible_heating/wet
       else
         if(abs(a%canopy_sensible_heating)>1d-10)return
       end if
       if(a%canopy%net_rain_cm_per_day>0) a%net_rain_temperature_c= &
          (a%direct_rain_cm_day*f%rain_temperature_c+a%overflow_cm_day*tw)/a%canopy%net_rain_cm_per_day
     end if
     a%energy_residual=rn-ha-a%le_up-gheat-f%vegetation_storage_flux- &
         a%root_water_sensible_heating-a%soil_water_sensible_heating-a%canopy_sensible_heating
     a%vapour_residual=(a%interception_actual+a%transpiration_actual+a%soil_actual)/conv-ea
     rr=[rw-hw-latent(tw)*ew-wet_sensible,rdry-hd-latent(td)*ed-dry_sensible,rs-hs-a%le_soil-gheat-a%soil_water_sensible_heating, &
       wet*hw+dry*hd+hs-f%vegetation_storage_flux-ha,a%vapour_residual*lvref,100*(zeta-ri*fm*fm/fh)]
     a%wet_t=tw;a%dry_t=td;a%soil_t=ts;a%node_t=tn;a%node_q=qn;a%zeta=zeta;a%ra=ra;a%effective_wind=ueff;a%convective_speed=wstar
     valid=all(ieee_is_finite(rr))
   end subroutine
   subroutine reference_residual(t,tw,td,ts,tn,qn,wet,which,resid,e)
     real(real64),intent(in)::t,tw,td,ts,tn,qn,wet
     integer,intent(in)::which
     real(real64),intent(out)::resid,e
     real(real64)::rn,rw,rdry,rs
     if(which==1)then
       call radiation(f,tw,t,ts,wet,rn,rw,rdry,rs)
       e=rho*(qsat(t,f%ps)-qn)/(f%rb+f%rstom)
       resid=rdry-rho*cp*(t-tn)/f%rb-latent(t)*e- &
         f%water_heat_capacity_j_cm3_k*1000*max(0d0,e)*(t-root_reference_t)
     else
       call radiation(f,tw,td,t,wet,rn,rw,rdry,rs)
       e=rho*(qsat(t,f%ps)-qn)/f%rf
       resid=rs-rho*cp*(t-tn)/f%rf-latent(t)*e-f%soil_conductance*(t-f%soil_t)- &
         f%water_heat_capacity_j_cm3_k*1000*max(0d0,e)*(t-f%soil_water_temperature_c)
     end if
   end subroutine
 end subroutine
 subroutine linear_solve(a,b,x,ok)
   real(real64),intent(in)::a(6,6),b(6)
   real(real64),intent(out)::x(6)
   logical,intent(out)::ok
   real(real64)::m(6,7),row(7),fac
   integer::i,j,p
   m(:,1:6)=a;m(:,7)=b;x=0;ok=.false.
   do i=1,6
     p=i-1+maxloc(abs(m(i:6,i)),dim=1)
     if(abs(m(p,i))<1d-12)return
     row=m(i,:);m(i,:)=m(p,:);m(p,:)=row
     do j=i+1,6
       fac=m(j,i)/m(i,i);m(j,i:7)=m(j,i:7)-fac*m(i,i:7)
     end do
   end do
   do i=6,1,-1
     x(i)=(m(i,7)-dot_product(m(i,i+1:6),x(i+1:6)))/m(i,i)
   end do
   ok=all(ieee_is_finite(x))
 end subroutine
end module
