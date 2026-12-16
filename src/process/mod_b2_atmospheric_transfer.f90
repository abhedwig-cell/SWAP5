! EXPERIMENTAL_NOT_QUALIFIED. Finite-height HF/Bonan roughness-sublayer transfer.
! Bonan et al. (2018), doi:10.5194/gmd-11-1467-2018, Eqs19-26,A14-34.
! Stable MOST gradients use Beljaars & Holtslag (1991), doi:
! 10.1175/1520-0450(1991)030<0327:FPOLSF>2.0.CO;2, not a bulk-Ri cutoff.
! This is an explicit single-source reduction of a multilayer closure. Sparse
! displacement follows A32; the RSL matching coefficients below match the actual
! sparse mixing length continuously at h (rather than assuming h-d=beta**2 Lc).
! Default u3 reference has no beta limiter. The explicit Bonan variant adds
! published beta bounds and the Eq27 ground log layer; no wind/resistance/BLH
! floor, minimum LAI, fitted parameter or reference-height lowering is used.
module mod_b2_atmospheric_transfer
 use iso_fortran_env,only:real64,int64
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 integer,parameter,public::B2_TRANSFER_OK=0,B2_TRANSFER_INPUT=1,B2_TRANSFER_SOLVE=2
 real(real64),parameter::vk=.4d0,gravity=9.80665d0,virtual_coefficient=.609133d0
 type,public::b2_transfer_parameters_t
  logical::canopy_active=.true.
  logical::bonan_ground_and_beta=.false.
  real(real64)::height_m=0,reference_height_m=0,source_height_m=0,wind_m_s=0
  real(real64)::lai=0,stem_area_index=0,leaf_width_m=0,leaf_drag=.25d0,beta_neutral_max=.35d0
  real(real64)::ground_z0m_m=.01d0,ground_z0h_m=.001d0,blh_m=0
  real(real64)::ground_air_layer_reference_m=0,beta_lower=.2d0,beta_upper=.5d0
 end type
 ! Caller-owned numerical preparation only. Every parameter is retained in the
 ! opaque key; thermodynamic donors and the stability solution are never cached.
 type,public::b2_transfer_geometry_t
  private
  logical::ready=.false.
  logical::paired_quadrature=.true.
  type(b2_transfer_parameters_t)::key
  real(real64)::lc=0,bn=0,area_drag=0,z1=0,ground_log_numerator=0
 end type
 type,public::b2_transfer_result_t
  integer::status=B2_TRANSFER_INPUT,iterations=0
  logical::produced=.false.,extended_stable=.false.
  logical::outside_hf_range=.false.,reference_within_blh=.false.
  logical::bonan_ground_layer_active=.false.,beta_was_bounded=.false.,sparse_beta_extension=.false.
  real(real64)::ra=0,rb=0,rf=0,ustar=0,inv_obukhov_m=0,beta=0,displacement_m=0,schmidt=0
  real(real64)::source_height_m=0,reference_height_m=0,stability_residual=0
  real(real64)::above_scalar_resistance=0,inside_scalar_resistance=0,canopy_top_wind_m_s=0
  real(real64)::reference_zeta=0,blh_m=0
  real(real64)::beta_unbounded=0,ground_layer_height_m=0,ground_layer_wind_m_s=0
  real(real64)::ground_log_resistance=0,ground_canopy_resistance=0
 end type
 public::trial_b2_atmospheric_transfer,trial_b2_atmospheric_transfer_reference
 public::prepare_b2_transfer_geometry
contains
 pure subroutine geometry_constants(p,lc,bn,area_drag,z1,ground_log_numerator)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(out)::lc,bn,area_drag,z1,ground_log_numerator
  real(real64)::c_beta
  lc=0;bn=0;area_drag=0;z1=0;ground_log_numerator=0
  if(.not.p%canopy_active)return
  area_drag=p%leaf_drag*(p%lai+p%stem_area_index)
  lc=p%height_m/(p%leaf_drag*(p%lai+p%stem_area_index))
  c_beta=vk**2/log((p%height_m+p%ground_z0m_m)/p%ground_z0m_m)**2
  bn=min(p%beta_neutral_max,sqrt(c_beta+.3d0*(p%lai+p%stem_area_index)))
  if(p%bonan_ground_and_beta)then
   z1=min(p%ground_air_layer_reference_m,p%source_height_m)
   ground_log_numerator=log(z1/p%ground_z0m_m)*log(z1/p%ground_z0h_m)
  endif
 end subroutine
 subroutine prepare_b2_transfer_geometry(p,geometry,status,paired_quadrature)
  type(b2_transfer_parameters_t),intent(in)::p
  type(b2_transfer_geometry_t),intent(out)::geometry
  integer,intent(out)::status
  logical,intent(in),optional::paired_quadrature
  type(b2_transfer_result_t)::probe
  geometry=b2_transfer_geometry_t()
  ! Use the unchanged native neutral trial for all parameter/domain gates.
  call trial_b2_atmospheric_transfer(p,0d0,0d0,0d0,0d0,probe)
  status=probe%status
  if(.not.probe%produced)return
  call geometry_constants(p,geometry%lc,geometry%bn,geometry%area_drag,geometry%z1,geometry%ground_log_numerator)
  geometry%key=p;geometry%ready=.true.
  if(present(paired_quadrature))geometry%paired_quadrature=paired_quadrature
 end subroutine
 pure logical function geometry_matches(p,g)result(ok)
  type(b2_transfer_parameters_t),intent(in)::p
  type(b2_transfer_geometry_t),intent(in)::g
  real(real64)::a(15),b(15)
  ok=.false.
  if(.not.g%ready)return
  if(p%canopy_active.neqv.g%key%canopy_active)return
  if(p%bonan_ground_and_beta.neqv.g%key%bonan_ground_and_beta)return
  a=[p%height_m,p%reference_height_m,p%source_height_m,p%wind_m_s,p%lai,p%stem_area_index, &
   p%leaf_width_m,p%leaf_drag,p%beta_neutral_max,p%ground_z0m_m,p%ground_z0h_m,p%blh_m, &
   p%ground_air_layer_reference_m,p%beta_lower,p%beta_upper]
  b=[g%key%height_m,g%key%reference_height_m,g%key%source_height_m,g%key%wind_m_s,g%key%lai,g%key%stem_area_index, &
   g%key%leaf_width_m,g%key%leaf_drag,g%key%beta_neutral_max,g%key%ground_z0m_m,g%key%ground_z0h_m,g%key%blh_m, &
   g%key%ground_air_layer_reference_m,g%key%beta_lower,g%key%beta_upper]
  if(.not.all(ieee_is_finite(a)))return
  ok=all(transfer(a,[0_int64],15)==transfer(b,[0_int64],15))
 end function
 pure real(real64) function phi(zeta,scalar)result(value)
  real(real64),intent(in)::zeta
  logical,intent(in)::scalar
  real(real64)::term
  if(zeta<0)then
   value=(1-16*zeta)**(-.25d0)
   if(scalar)value=value**2
  else
   term=0
   if(zeta<2000)term=2d0/3*zeta*(6-.35d0*zeta)*exp(-.35d0*zeta)
   value=1+zeta+term
   if(scalar)value=1+zeta*sqrt(1+2d0/3*zeta)+term
  endif
 end function
 ! Gauss16 in logarithmic height: no integration to infinity or lookup table.
 pure real(real64) function integral(lower,upper,inv_l,scalar,length,c1)result(value)
  real(real64),intent(in)::lower,upper,inv_l,length,c1
  logical,intent(in)::scalar
  real(real64)::v(2)
  call log_integrals(lower,upper,inv_l,scalar,length,c1,c1,.false.,v)
  value=v(1)
 end function
 ! One native geometry/accumulation formula for scalar calls and the opt-in
 ! momentum/scalar pair. Pairing shares only z and its exponential RSL decay;
 ! each original Gauss sum retains the same order and arithmetic association.
 pure subroutine log_integrals(lower,upper,inv_l,scalar,length,c1,c2,both,value)
  real(real64),intent(in)::lower,upper,inv_l,length,c1,c2
  logical,intent(in)::scalar,both
  real(real64),intent(out)::value(2)
  real(real64),parameter::x(8)=[.09501250983763744d0,.2816035507792589d0,.4580167776572274d0, &
   .6178762444026437d0,.755404408355003d0,.8656312023878318d0,.9445750230732326d0,.9894009349916499d0]
  real(real64),parameter::w(8)=[.1894506104550685d0,.1826034150449236d0,.1691565193950025d0, &
   .1495959888165767d0,.1246289712555339d0,.09515851168249278d0,.06225352393864789d0,.02715245941175409d0]
  real(real64)::a,b,mid,half,z,correction,decay
  integer::j,k,s,n
  value=0
  if(upper<=lower)return
  n=max(1,ceiling(log(upper/lower)/2))
  do k=1,n
   a=log(lower)+(k-1)*log(upper/lower)/n;b=log(lower)+k*log(upper/lower)/n
   mid=(a+b)/2;half=(b-a)/2
   do j=1,8
    do s=-1,1,2
     z=exp(mid+s*half*x(j));correction=1
     if(length>0)then
      decay=exp(-.5d0*z/length);correction=1-c1*decay
     endif
     value(1)=value(1)+half*w(j)*phi(z*inv_l,scalar)*correction
     if(both)then
      correction=1
      if(length>0)correction=1-c2*decay
      value(2)=value(2)+half*w(j)*phi(z*inv_l,.true.)*correction
     endif
    enddo
   enddo
  enddo
 end subroutine
 subroutine at_stability(p,inv_l,y,ok,reference,geometry)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(in)::inv_l
  type(b2_transfer_result_t),intent(out)::y
  logical,intent(out)::ok
  logical,intent(in)::reference
  type(b2_transfer_geometry_t),optional,intent(in)::geometry
  real(real64)::lc,bn,lo,hi,b,hd,lm,length,sc,c1m,c1c,im,ic,eta,utop,alpha,den,zeta,pm,dp,fb,next_b,aquad,z1,u1
  real(real64)::area_drag,ground_log_numerator,pair(2)
  logical::paired
  integer::j
  y=b2_transfer_result_t();ok=.false.;y%inv_obukhov_m=inv_l
  paired=.false.
  if(present(geometry))paired=geometry%paired_quadrature
  y%reference_height_m=p%reference_height_m
  if(.not.p%canopy_active)then
   if(paired)then
    call log_integrals(p%ground_z0m_m,p%reference_height_m,inv_l,.false.,0d0,0d0,0d0,.true.,pair)
    im=pair(1)
   else
    im=integral(p%ground_z0m_m,p%reference_height_m,inv_l,.false.,0d0,0d0)
   endif
   y%ustar=vk*p%wind_m_s/im
   if(paired)then
    y%ra=pair(2)/(vk*y%ustar)
   else
    y%ra=integral(p%ground_z0m_m,p%reference_height_m,inv_l,.true.,0d0,0d0)/(vk*y%ustar)
   endif
   y%rf=integral(p%ground_z0h_m,p%ground_z0m_m,inv_l,.true.,0d0,0d0)/(vk*y%ustar)
   y%rb=1;y%source_height_m=p%ground_z0m_m;y%above_scalar_resistance=y%ra
   y%schmidt=1
  else
   if(present(geometry))then
    lc=geometry%lc;bn=geometry%bn;area_drag=geometry%area_drag
    z1=geometry%z1;ground_log_numerator=geometry%ground_log_numerator
   else
    call geometry_constants(p,lc,bn,area_drag,z1,ground_log_numerator)
   endif
   lo=0;hi=bn
   if(inv_l<0)then
    do j=1,40
     if(hi*phi(hi**2*lc*inv_l,.false.)>=bn)exit
     hi=2*hi
    enddo
    if(j>40)return
   endif
   if(reference)then
    do j=1,48
     b=(lo+hi)/2
     if(b*phi(b**2*lc*inv_l,.false.)>bn)then
      hi=b
     else
      lo=b
     endif
    enddo
    b=(lo+hi)/2
   elseif(inv_l<=0)then
    ! Exact quadratic in b**2 obtained from the SAME unstable phi_m law.
    aquad=16*bn**4*lc*inv_l
    b=sqrt((sqrt(aquad*aquad+4*bn**4)-aquad)/2)
   else
    ! Safeguarded Newton for b*phi_m(b**2*Lc/L)=bn; unchanged bracket/law.
    b=bn/(1+5*lc*inv_l*bn*bn)**(1d0/3)
    do j=1,48
     zeta=b*b*lc*inv_l;pm=phi(zeta,.false.);fb=b*pm-bn
     if(abs(fb)<2d-15*bn)exit
     if(fb>0)then
      hi=b
     else
      lo=b
     endif
     dp=1
     if(zeta<2000)dp=dp+2d0/3*(6-2.8d0*zeta+.1225d0*zeta*zeta)*exp(-.35d0*zeta)
     next_b=b-fb/(pm+2*zeta*dp)
     if(next_b<=lo.or.next_b>=hi)next_b=(lo+hi)/2
     b=next_b
    enddo
    if(j>48)return
   endif
   y%beta_unbounded=b
   if(p%bonan_ground_and_beta)then
    ! Bonan2018 Sect5/A24 range. min(lower,betaN) preserves the sparse
    ! neutral limit; this lower extension is EXPERIMENTAL, not field-validated.
    b=max(min(p%beta_lower,bn),min(p%beta_upper,b))
    y%beta_was_bounded=b/=y%beta_unbounded
    y%sparse_beta_extension=bn<p%beta_lower
   endif
   lm=2*b**3*lc;length=lm/b
   hd=b**2*lc*(1-exp(-area_drag/b**2))
   sc=(1-bn/p%beta_neutral_max)+bn/p%beta_neutral_max*(.5d0+.3d0*tanh(2*lc*inv_l))
   c1m=(1-vk*hd/(lm*phi(hd*inv_l,.false.)))*exp(.5d0*hd/length)
   c1c=(1-vk*sc*hd/(lm*phi(hd*inv_l,.true.)))*exp(.5d0*hd/length)
   if(paired)then
    call log_integrals(hd,p%reference_height_m-p%height_m+hd,inv_l,.false.,length,c1m,c1c,.true.,pair)
    im=pair(1);ic=pair(2)
   else
    im=integral(hd,p%reference_height_m-p%height_m+hd,inv_l,.false.,length,c1m)
    ic=integral(hd,p%reference_height_m-p%height_m+hd,inv_l,.true.,length,c1c)
   endif
   y%ustar=vk*p%wind_m_s/(im+vk/b);utop=y%ustar/b
   eta=(p%height_m-p%ground_z0h_m)/length
   ! An exponential beyond the machine range is a failed mathematical trial,
   ! not an accepted near-zero exchange flux or a clipped stability state.
   if(eta>600)return
   y%above_scalar_resistance=ic/(vk*y%ustar)
   y%inside_scalar_resistance=sc/(b*y%ustar)*(exp((p%height_m-p%source_height_m)/length)-1)
   y%ra=y%above_scalar_resistance+y%inside_scalar_resistance
   if(p%bonan_ground_and_beta)then
    ! Eq27 neutral ground log layer, followed by Eq26 z1 -> actual source.
    ! z1 is a caller-declared MODEL air-layer height, not invented forcing.
    if(z1<=p%ground_z0m_m)return
    u1=utop*exp((z1-p%height_m)/length)
    if(.not.ieee_is_finite(u1).or.u1<=0)return
    y%ground_log_resistance=ground_log_numerator/(vk**2*u1)
    y%ground_canopy_resistance=sc/(b*y%ustar)*(exp((p%height_m-z1)/length)- &
     exp((p%height_m-p%source_height_m)/length))
    y%rf=y%ground_log_resistance+y%ground_canopy_resistance
    y%bonan_ground_layer_active=.true.;y%ground_layer_height_m=z1;y%ground_layer_wind_m_s=u1
   else
    y%rf=sc/(b*y%ustar)*(exp(eta)-exp((p%height_m-p%source_height_m)/length))
   endif
   alpha=p%height_m/length
   den=1-exp(-alpha/2)
   if(alpha<1d-7)den=alpha/2*(1-alpha/4+alpha**2/24)
   y%rb=alpha*sqrt(p%leaf_width_m/utop)/(4*.005d0*den*p%lai)
   y%beta=b;y%displacement_m=p%height_m-hd;y%schmidt=sc
   y%source_height_m=p%source_height_m;y%canopy_top_wind_m_s=utop
  endif
  if(.not.all(ieee_is_finite([y%ra,y%rb,y%rf,y%ustar])))return
  if(min(y%ra,y%rb,y%rf,y%ustar)<=0)return
  y%reference_zeta=(p%reference_height_m-y%displacement_m)*inv_l
  y%extended_stable=y%reference_zeta>1
  y%outside_hf_range=p%canopy_active.and.(y%reference_zeta>1.or.y%reference_zeta< -2.or.y%beta<.2d0.or.y%beta>.5d0)
  y%blh_m=p%blh_m;y%reference_within_blh=p%reference_height_m<=p%blh_m
  y%status=B2_TRANSFER_OK;y%produced=.true.;ok=.true.
 end subroutine
 subroutine trial_b2_atmospheric_transfer(p,theta_ref_c,qref,theta_node_c,qnode,y,geometry)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(in)::theta_ref_c,qref,theta_node_c,qnode
  type(b2_transfer_result_t),intent(out)::y
  type(b2_transfer_geometry_t),optional,intent(in)::geometry
  call solve_transfer(p,theta_ref_c,qref,theta_node_c,qnode,y,.false.,geometry)
 end subroutine
 subroutine trial_b2_atmospheric_transfer_reference(p,theta_ref_c,qref,theta_node_c,qnode,y,geometry)
  type(b2_transfer_parameters_t),intent(in)::p
  real(real64),intent(in)::theta_ref_c,qref,theta_node_c,qnode
  type(b2_transfer_result_t),intent(out)::y
  type(b2_transfer_geometry_t),optional,intent(in)::geometry
  call solve_transfer(p,theta_ref_c,qref,theta_node_c,qnode,y,.true.,geometry)
 end subroutine
 subroutine solve_transfer(p,theta_ref_c,qref,theta_node_c,qnode,y,reference,geometry)
  type(b2_transfer_parameters_t),intent(in)::p
  ! Both theta temperatures MUST use the same pressure datum. Humidity is kg/kg.
  ! Actual temperatures for material enthalpy remain the caller's separate donors.
  real(real64),intent(in)::theta_ref_c,qref,theta_node_c,qnode
  type(b2_transfer_result_t),intent(out)::y
  logical,intent(in)::reference
  type(b2_transfer_geometry_t),optional,intent(in)::geometry
  type(b2_transfer_result_t)::candidate
  real(real64)::tvref,delta,factor,lo,hi,mid,fmid,fhi,flo,scale,tolerance
  integer::j,side
  logical::ok
  y=b2_transfer_result_t()
  if(present(geometry))then
   if(.not.geometry_matches(p,geometry))return
  endif
  if(.not.all(ieee_is_finite([p%height_m,p%reference_height_m,p%source_height_m,p%wind_m_s,p%lai, &
   p%stem_area_index,p%leaf_width_m,p%leaf_drag,p%beta_neutral_max,p%ground_z0m_m,p%ground_z0h_m, &
   p%blh_m,p%ground_air_layer_reference_m,p%beta_lower,p%beta_upper,theta_ref_c,theta_node_c,qref,qnode])))return
  if(p%wind_m_s<=0.or.p%ground_z0h_m<=0.or.p%ground_z0m_m<=p%ground_z0h_m)return
  if(theta_ref_c<=-273.or.theta_node_c<=-273.or.min(qref,qnode)<0.or.max(qref,qnode)>.1d0)return
  if(p%bonan_ground_and_beta)then
   if(p%beta_lower/=.2d0.or.p%beta_upper/=.5d0)return
  endif
  if(p%canopy_active)then
   if(p%height_m<=p%ground_z0h_m.or.p%reference_height_m<p%height_m)return
   if(p%source_height_m<=p%ground_z0h_m.or.p%source_height_m>=p%height_m)return
   if(p%lai<=0.or.p%stem_area_index<0.or.p%leaf_width_m<=0.or.p%leaf_drag<=0)return
   if(p%beta_neutral_max<=0.or.p%beta_neutral_max>=1)return
   if(p%bonan_ground_and_beta)then
    if(min(p%ground_air_layer_reference_m,p%source_height_m)<=p%ground_z0m_m)return
   endif
  else
   if(p%height_m/=0.or.p%lai/=0.or.p%stem_area_index/=0)return
   if(p%reference_height_m<=p%ground_z0m_m)return
  endif
  tvref=(theta_ref_c+273.15d0)*(1+virtual_coefficient*qref)
  delta=(theta_node_c+273.15d0)*(1+virtual_coefficient*qnode)-tvref
  ! delta/ra is the kinematic virtual-temperature flux (K m/s).
  ! A29 uses theta_v_star = -flux/u_star, hence u_star CUBED here.
  ! u_star**2 would give 1/s rather than the required inverse length 1/m.
  factor=-vk*gravity*delta/tvref
  call at_stability(p,0d0,y,ok,reference,geometry)
  if(.not.ok)then
   y%status=B2_TRANSFER_SOLVE;return
  endif
  if(abs(delta)<1d-12)return
  scale=max(p%reference_height_m,1d0);lo=0;hi=sign(.01d0/scale,factor)
  flo=-factor/(y%ustar**3*y%ra)
  do j=1,64
   call at_stability(p,hi,candidate,ok,reference,geometry)
   if(.not.ok)exit
   fhi=hi-factor/(candidate%ustar**3*candidate%ra)
   if(fhi*hi>=0)exit
   hi=hi*2
  enddo
  if(.not.ok.or.j>64)then
   y=b2_transfer_result_t();y%status=B2_TRANSFER_SOLVE;return
  endif
  side=0
  do j=1,64
   mid=(lo+hi)/2
   if(.not.reference.and.fhi/=flo)then
    ! Illinois bracketed secant retains the original physical root and sign
    ! bracket. Opposite endpoint weighting prevents near-endpoint stagnation.
    mid=(lo*fhi-hi*flo)/(fhi-flo)
    if(mid<=min(lo,hi).or.mid>=max(lo,hi))mid=(lo+hi)/2
   endif
   call at_stability(p,mid,candidate,ok,reference,geometry)
   if(.not.ok)exit
   fmid=mid-factor/(candidate%ustar**3*candidate%ra)
   tolerance=1d-13*max(1d0/scale,abs(mid))
   if(.not.reference.and.abs(fmid)<=tolerance)exit
   if(fmid*hi>0)then
    hi=mid;fhi=fmid
    if(side==1.and..not.reference)flo=flo/2
    side=1
   else
    lo=mid;flo=fmid
    if(side==-1.and..not.reference)fhi=fhi/2
    side=-1
   endif
   if(abs(hi-lo)<1d-13*max(1d0/scale,abs(mid)))exit
  enddo
  ! Bracket exhaustion or floating-point cancellation is not a solved MO
  ! equation. Both numerical routes must meet the SAME existing residual
  ! tolerance, even when the last constitutive resistance evaluation succeeds.
  if(.not.ok.or..not.ieee_is_finite(fmid))then
   y=b2_transfer_result_t();y%status=B2_TRANSFER_SOLVE;return
  endif
  if(abs(fmid)>tolerance)then
   y=b2_transfer_result_t();y%status=B2_TRANSFER_SOLVE;return
  endif
  y=candidate;y%iterations=j;y%stability_residual=fmid
 end subroutine
end module
