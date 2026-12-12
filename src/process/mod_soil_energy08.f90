! Complete energy of the explicitly declared E08 liquid/gas soil control volume.
! Original B0/B1 conduction physics and all incumbent callers remain unchanged.
module mod_soil_energy08
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_linear_mixture_sensible_storage,only:linear_mixture_sensible_storage_parameters_t, &
  evaluate_mixture_heat_capacity,LMSS_OK
 use mod_reference_linear_solver,only:reference_tridag
 implicit none
 private
 integer,parameter,public::E08_OK=0,E08_INVALID=1,E08_WATER=2,E08_GAS=3,E08_DONOR=4, &
  E08_HEAT=5,E08_DOMAIN=6,E08_NUMERIC=7
 real(real64),parameter,public::E08_ENERGY_LIMIT=1d-9
 character(*),parameter,public::E08_CONTRACT='soil-liquid-gas-energy08-v1'
 type,public::soil_energy08_request_t
  type(linear_mixture_sensible_storage_parameters_t),allocatable::material(:)
  real(real64),allocatable::dz(:),water0(:),water1(:),temperature0(:),conductance(:)
  real(real64),allocatable::water_face(:),gas_face(:),water_in(:),water_out(:),gas_in(:),gas_out(:)
  real(real64),allocatable::water_source_t(:),gas_source_t(:)
  logical,allocatable::water_source_available(:),gas_source_available(:)
  real(real64)::water_boundary_t(2)=0d0,gas_boundary_t(2)=0d0
  logical::water_boundary_available(2)=.false.,gas_boundary_available(2)=.false.
  real(real64)::heat_into(2)=0d0,contact(2)=0d0,contact_t(2)=0d0
  logical::heat_available(2)=.false.,contact_available(2)=.false.
  logical::phase_change_active=.false.,vapor_active=.false.,snow_active=.false., &
   macro_active=.false.,mechanical_active=.false.
 end type
 type,public::soil_energy08_result_t
  integer::status=E08_INVALID
  logical::produced=.false.,complete_for_soil_contract=.false.,full_swap_energy_complete=.false.
  logical::top_temperature_constrained=.false.
  real(real64)::top_reaction_energy=0d0
  real(real64),allocatable::temperature(:),conductive_energy(:),water_energy(:),gas_energy(:)
  real(real64),allocatable::cell_storage_change(:),cell_external_energy(:),cell_residual(:)
  real(real64)::storage_change=0d0,external_energy=0d0,residual=0d0
 end type
 public::trial_soil_energy08
contains
 subroutine trial_soil_energy08(r,result,top_node_temperature_c,top_surface_feedback)
  type(soil_energy08_request_t),intent(in)::r
  type(soil_energy08_result_t),intent(out)::result
  real(real64),intent(in),optional::top_node_temperature_c
  ! Opt-in affine thermal donor/contact: Ts=contact_t(1)+feedback*T(1).
  ! A fixed prescribed node and this eliminated surface are mutually exclusive.
  real(real64),intent(in),optional::top_surface_feedback
  real(real64),allocatable::lower(:),diag(:),upper(:),rhs(:),x(:),gamma(:),capacity0(:),capacity1(:)
  real(real64),allocatable::qc(:),qw(:),qg(:),du(:),external(:),residual(:)
  real(real64)::ref,cw,cg,volume,change,scale,eps
  real(real64)::surface_t,water_boundary_t(2)
  real(real128)::stock0,stock1,energy_in,total_stock,total_external,node_residual
  real(real128)::reaction
  real(real128),allocatable::cw_face(:),cg_face(:),cc_face(:)
  integer::n,i,status
  logical::valid
  result=soil_energy08_result_t();eps=epsilon(1d0)
  if(r%phase_change_active.or.r%vapor_active.or.r%snow_active.or.r%macro_active.or.r%mechanical_active)then
   result%status=E08_DOMAIN;return
  end if
  if(.not.allocated(r%material).or..not.allocated(r%dz).or..not.allocated(r%water0).or. &
   .not.allocated(r%water1).or..not.allocated(r%temperature0).or..not.allocated(r%conductance).or. &
   .not.allocated(r%water_face).or..not.allocated(r%gas_face).or..not.allocated(r%water_in).or. &
   .not.allocated(r%water_out).or..not.allocated(r%gas_in).or..not.allocated(r%gas_out).or. &
   .not.allocated(r%water_source_t).or..not.allocated(r%gas_source_t).or. &
   .not.allocated(r%water_source_available).or..not.allocated(r%gas_source_available))return
  n=size(r%material);if(n<1)return
  if(present(top_surface_feedback).and.present(top_node_temperature_c))then
   result%status=E08_HEAT;return
  end if
  if(present(top_node_temperature_c))then
   result%status=E08_DOMAIN
   if(n<2.or..not.ieee_is_finite(top_node_temperature_c))return
   if(top_node_temperature_c<0d0)return
   if(r%heat_into(1)/=0d0.or.r%contact(1)/=0d0)then
    result%status=E08_HEAT;return
   end if
   result%status=E08_INVALID
  end if
  if(any([size(r%dz),size(r%water0),size(r%water1),size(r%temperature0),size(r%water_in), &
   size(r%water_out),size(r%gas_in),size(r%gas_out),size(r%water_source_t),size(r%gas_source_t), &
   size(r%water_source_available),size(r%gas_source_available)]/=n))return
  if(size(r%water_face)/=n+1.or.size(r%gas_face)/=n+1.or.size(r%conductance)/=n-1)return
  if(any(.not.ieee_is_finite(r%dz)).or.any(r%dz<=0d0).or. &
   any(.not.ieee_is_finite(r%water_face)).or.any(.not.ieee_is_finite(r%gas_face)).or. &
   any(.not.ieee_is_finite(r%water_in)).or.any(r%water_in<0d0).or. &
   any(.not.ieee_is_finite(r%water_out)).or.any(r%water_out<0d0).or. &
   any(.not.ieee_is_finite(r%gas_in)).or.any(r%gas_in<0d0).or. &
   any(.not.ieee_is_finite(r%gas_out)).or.any(r%gas_out<0d0).or. &
   any(.not.ieee_is_finite(r%conductance)).or.any(r%conductance<0d0).or. &
   any(.not.ieee_is_finite(r%contact)).or.any(r%contact<0d0))return
  if(any(.not.ieee_is_finite(r%temperature0)))return
  if(any(r%temperature0<0d0))then
   result%status=E08_DOMAIN;return
  end if
  if(.not.all(r%heat_available))then
   result%status=E08_HEAT;return
  end if
  if(any(.not.ieee_is_finite(r%heat_into)))return
  do i=1,2
   if(r%contact(i)>0d0)then
    if(.not.r%contact_available(i).or..not.ieee_is_finite(r%contact_t(i)))then
     result%status=E08_HEAT;return
    end if
   end if
  end do
  allocate(capacity0(n),capacity1(n),lower(n),diag(n),upper(n),rhs(n),x(n),gamma(n))
  ref=r%material(1)%reference_temperature_c;cw=r%material(1)%liquid_heat_capacity_j_cm3_k
  cg=r%material(1)%gas_heat_capacity_j_cm3_k
  do i=1,n
   if(.not.r%material(i)%ready())return
   if(r%material(i)%reference_temperature_c/=ref.or.r%material(i)%liquid_heat_capacity_j_cm3_k/=cw.or. &
    r%material(i)%gas_heat_capacity_j_cm3_k/=cg)return
   call evaluate_mixture_heat_capacity(r%water0(i),r%material(i),capacity0(i),status)
   if(status/=LMSS_OK)return
   call evaluate_mixture_heat_capacity(r%water1(i),r%material(i),capacity1(i),status)
   if(status/=LMSS_OK)return
   change=r%dz(i)*(r%water1(i)-r%water0(i))
   volume=r%water_face(i)-r%water_face(i+1)+r%water_in(i)-r%water_out(i)
   scale=max(tiny(1d0),r%dz(i)*(r%water0(i)+r%water1(i)), &
    abs(r%water_face(i))+abs(r%water_face(i+1))+r%water_in(i)+r%water_out(i))
   if(abs(change-volume)>min(1d-10,128d0*eps*scale))then
    result%status=E08_WATER;return
   end if
   volume=r%gas_face(i)-r%gas_face(i+1)+r%gas_in(i)-r%gas_out(i)
   scale=max(scale,abs(r%gas_face(i))+abs(r%gas_face(i+1))+r%gas_in(i)+r%gas_out(i))
   if(abs(-change-volume)>min(1d-10,128d0*eps*scale))then
    result%status=E08_GAS;return
   end if
  end do
  if(present(top_surface_feedback))then
   result%status=E08_HEAT
   if(.not.ieee_is_finite(top_surface_feedback))return
   if(top_surface_feedback<0d0.or.r%gas_face(1)/=0d0.or.r%heat_into(1)/=0d0)return
   if(.not.r%contact_available(1).or..not.ieee_is_finite(r%contact_t(1)))return
   if(r%water_face(1)>0d0)then
    if(.not.r%water_boundary_available(1).or.r%water_boundary_t(1)/=r%contact_t(1))return
   end if
   ! Require a passive effective top row, including outgoing liquid enthalpy.
   if(real(r%contact(1),real128)+real(cw,real128)*max(-real(r%water_face(1),real128),0.0_real128) < &
    (real(r%contact(1),real128)+real(cw,real128)*max(real(r%water_face(1),real128),0.0_real128))* &
    real(top_surface_feedback,real128))return
   result%status=E08_INVALID
  end if
  lower=0d0;upper=0d0;diag=r%dz*capacity1;rhs=r%dz*capacity0*(r%temperature0-ref)
  rhs(1)=rhs(1)+r%heat_into(1);rhs(n)=rhs(n)+r%heat_into(2)
  do i=1,2
   if(r%contact(i)==0d0)cycle
   block
    integer::node
    node=1;if(i==2)node=n
    diag(node)=diag(node)+r%contact(i);rhs(node)=rhs(node)+r%contact(i)*(r%contact_t(i)-ref)
   end block
  end do
  do i=1,n-1
   diag(i)=diag(i)+r%conductance(i);diag(i+1)=diag(i+1)+r%conductance(i)
   upper(i)=upper(i)-r%conductance(i);lower(i+1)=lower(i+1)-r%conductance(i)
  end do
  call assemble(r%water_face,cw,r%water_boundary_t,r%water_boundary_available, &
   r%water_in,r%water_out,r%water_source_t,r%water_source_available,valid)
  if(.not.valid)then
   result%status=E08_DONOR;return
  end if
  if(present(top_surface_feedback))then
   volume=(r%contact(1)+cw*max(r%water_face(1),0d0))*top_surface_feedback
   diag(1)=diag(1)-volume;rhs(1)=rhs(1)+volume*ref
  end if
  call assemble(r%gas_face,cg,r%gas_boundary_t,r%gas_boundary_available, &
   r%gas_in,r%gas_out,r%gas_source_t,r%gas_source_available,valid)
  if(.not.valid)then
   result%status=E08_DONOR;return
  end if
  if(present(top_node_temperature_c))then
   ! A prescribed node replaces its balance row; its thermostat reaction is
   ! subsequently determined by the complete original inventory/flux owner.
   lower(1)=0d0;diag(1)=1d0;upper(1)=0d0;rhs(1)=top_node_temperature_c-ref
  end if
  call reference_tridag(n,lower,diag,upper,rhs,x,gamma,status)
  if(status/=0.or.any(.not.ieee_is_finite(x)))then
   result%status=E08_NUMERIC;return
  end if
  x=x+ref
  if(present(top_node_temperature_c))then
   if(abs(x(1)-top_node_temperature_c)>1d-10)then
    result%status=E08_NUMERIC;return
   end if
  end if
  if(any(x<0d0))then
   result%status=E08_DOMAIN;return
  end if
  water_boundary_t=r%water_boundary_t
  surface_t=r%contact_t(1)
  if(present(top_surface_feedback))then
   surface_t=surface_t+top_surface_feedback*x(1)
   if(.not.ieee_is_finite(surface_t))then
    result%status=E08_NUMERIC;return
   end if
   if(surface_t<0d0)then
    result%status=E08_DOMAIN;return
   end if
   water_boundary_t(1)=surface_t
  end if
  allocate(cc_face(n+1),cw_face(n+1),cg_face(n+1),qc(n+1),qw(n+1),qg(n+1),du(n),external(n),residual(n))
  cc_face(1)=real(r%heat_into(1),real128)
  cc_face(n+1)=-real(r%heat_into(2),real128)
  if(r%contact(1)>0d0)cc_face(1)=cc_face(1)+real(r%contact(1),real128)*(real(surface_t,real128)-real(x(1),real128))
  if(r%contact(2)>0d0)cc_face(n+1)=cc_face(n+1)+real(r%contact(2),real128)*(real(x(n),real128)-real(r%contact_t(2),real128))
  do i=1,n-1
   cc_face(i+1)=real(r%conductance(i),real128)*(real(x(i),real128)-real(x(i+1),real128))
  end do
  call faces(r%water_face,cw,water_boundary_t,cw_face)
  call faces(r%gas_face,cg,r%gas_boundary_t,cg_face)
  total_stock=0;total_external=0;reaction=0
  do i=1,n
   stock0=stock(i,r%water0(i),r%temperature0(i));stock1=stock(i,r%water1(i),x(i))
   energy_in=cc_face(i)-cc_face(i+1)+cw_face(i)-cw_face(i+1)+cg_face(i)-cg_face(i+1)
   if(r%water_in(i)>0d0)energy_in=energy_in+real(cw,real128)*real(r%water_in(i),real128)*(real(r%water_source_t(i),real128)-real(ref,real128))
   if(r%gas_in(i)>0d0)energy_in=energy_in+real(cg,real128)*real(r%gas_in(i),real128)*(real(r%gas_source_t(i),real128)-real(ref,real128))
   energy_in=energy_in-(real(cw,real128)*real(r%water_out(i),real128)+real(cg,real128)*real(r%gas_out(i),real128))*(real(x(i),real128)-real(ref,real128))
   node_residual=stock1-stock0-energy_in
   if(present(top_node_temperature_c).and.i==1)then
    reaction=node_residual
    if(.not.ieee_is_finite(reaction).or.abs(reaction)>real(huge(1d0),real128))then
     result%status=E08_NUMERIC;return
    end if
    ! The transmitted boundary amount is binary64. Its actual rounded value,
    ! not an unavailable higher-precision amount, must pass the same budget.
    reaction=real(real(reaction,real64),real128)
    cc_face(1)=cc_face(1)+reaction;energy_in=energy_in+reaction
    node_residual=stock1-stock0-energy_in
   end if
   if(abs(node_residual)>real(E08_ENERGY_LIMIT,real128))then
    result%status=E08_NUMERIC;return
   end if
   du(i)=real(stock1-stock0,real64);external(i)=real(energy_in,real64);residual(i)=real(node_residual,real64)
   total_stock=total_stock+stock1-stock0;total_external=total_external+energy_in
  end do
  if(abs(total_stock-total_external)>real(E08_ENERGY_LIMIT,real128))then
   result%status=E08_NUMERIC;return
  end if
  qc=real(cc_face,real64);qw=real(cw_face,real64);qg=real(cg_face,real64)
  result%temperature=x;result%conductive_energy=qc;result%water_energy=qw;result%gas_energy=qg
  result%cell_storage_change=du;result%cell_external_energy=external;result%cell_residual=residual
  result%storage_change=real(total_stock,real64);result%external_energy=real(total_external,real64)
  result%residual=real(total_stock-total_external,real64)
  result%status=E08_OK;result%produced=.true.;result%complete_for_soil_contract=.true.
  result%top_temperature_constrained=present(top_node_temperature_c)
  if(present(top_node_temperature_c))result%top_reaction_energy=real(reaction,real64)
 contains
  subroutine assemble(face,cp,bt,available,incoming,outgoing,source_t,source_available,ok)
   real(real64),intent(in)::face(:),cp,bt(2),incoming(:),outgoing(:),source_t(:)
   logical,intent(in)::available(2),source_available(:)
   logical,intent(out)::ok
   real(real64)::v
   integer::j
   ok=.false.
   do j=1,n-1
    v=cp*face(j+1)
    if(v>=0d0)then
     diag(j)=diag(j)+v;lower(j+1)=lower(j+1)-v
    else
     diag(j+1)=diag(j+1)-v;upper(j)=upper(j)+v
    end if
   end do
   if(face(1)>0d0)then
    if(.not.available(1).or..not.ieee_is_finite(bt(1)))return
    rhs(1)=rhs(1)+cp*face(1)*(bt(1)-ref)
   else
    diag(1)=diag(1)-cp*face(1)
   end if
   if(face(n+1)<0d0)then
    if(.not.available(2).or..not.ieee_is_finite(bt(2)))return
    rhs(n)=rhs(n)-cp*face(n+1)*(bt(2)-ref)
   else
    diag(n)=diag(n)+cp*face(n+1)
   end if
   do j=1,n
    if(incoming(j)>0d0)then
     if(.not.source_available(j).or..not.ieee_is_finite(source_t(j)))return
     rhs(j)=rhs(j)+cp*incoming(j)*(source_t(j)-ref)
    end if
    diag(j)=diag(j)+cp*outgoing(j)
   end do
   ok=.true.
  end subroutine
  subroutine faces(volume,cp,boundary_t,energy)
   real(real64),intent(in)::volume(:),cp,boundary_t(2)
   real(real128),intent(out)::energy(:)
   integer::j,donor
   energy=0
   if(volume(1)>0d0)energy(1)=real(cp,real128)*real(volume(1),real128)*(real(boundary_t(1),real128)-real(ref,real128))
   if(volume(1)<0d0)energy(1)=real(cp,real128)*real(volume(1),real128)*(real(x(1),real128)-real(ref,real128))
   if(volume(n+1)<0d0)energy(n+1)=real(cp,real128)*real(volume(n+1),real128)*(real(boundary_t(2),real128)-real(ref,real128))
   if(volume(n+1)>0d0)energy(n+1)=real(cp,real128)*real(volume(n+1),real128)*(real(x(n),real128)-real(ref,real128))
   do j=2,n
    donor=j;if(volume(j)>=0d0)donor=j-1
    energy(j)=real(cp,real128)*real(volume(j),real128)*(real(x(donor),real128)-real(ref,real128))
   end do
  end subroutine
  function stock(j,water,temperature)result(value)
   integer,intent(in)::j
   real(real64),intent(in)::water,temperature
   real(real128)::value,capacity
   capacity=real(r%material(j)%solid_heat_capacity_j_cm3_k,real128)+real(cw,real128)*real(water,real128)+ &
    real(cg,real128)*(real(r%material(j)%theta_sat,real128)-real(water,real128))
   value=real(r%dz(j),real128)*capacity*(real(temperature,real128)-real(ref,real128))
  end function
 end subroutine
end module
