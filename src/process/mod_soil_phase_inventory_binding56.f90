! Read-only coupling contract; existing E13 owns all caloric arithmetic.
module mod_soil_phase_inventory_binding56
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_phase_energy13
 implicit none
 private
 integer,parameter,public::SP56_OK=0,SP56_INPUT=5601,SP56_CONTEXT=5602
 integer,parameter,public::SP56_CONVENTION=5603,SP56_CALORIC=5604,SP56_INVENTORY=5605
 integer,parameter,public::SP56_PORT=5606,SP56_WATER_BALANCE=5607
 integer,parameter,public::SP56_ALL_WATER_PHASES=1
 type,public::hydraulic_inventory56_t
  logical::ready=.false.,ports_known=.false.
  character(64)::context=''
  character(128)::owner=''
  integer::generation=-1,water_convention=0
  real(real64)::t0=0,t1=0
  real(real64),allocatable::water0(:),water1(:),face(:),source_in(:),source_out(:)
 end type
 type,public::soil_phase_observation56_t
  logical::ready=.false.,partition_known=.false.
  character(64)::context=''
  character(128)::owner=''
  integer::generation=-1
  real(real64)::t0=0,t1=0
  type(phase_energy13_request_t)::caloric
 end type
 type,public::soil_phase_binding56_result_t
  integer::status=SP56_INPUT,parent_status=PE_INPUT
  logical::admissible=.false.
  logical::soil_freezing_curve_qualified=.false.,whole_swap_energy_qualified=.false.
  real(real128),allocatable::binding0(:),binding1(:)
  real(real128),allocatable::binding_face(:),binding_source_in(:),binding_source_out(:),hydraulic_balance(:)
  real(real128)::maximum_binding_residual=0,maximum_port_residual=0,maximum_hydraulic_residual=0
  type(phase_energy13_result_t)::ledger
 end type
 public::evaluate_soil_phase_binding56
 contains
 subroutine evaluate_soil_phase_binding56(h,p,out)
  type(hydraulic_inventory56_t),intent(in)::h
  type(soil_phase_observation56_t),intent(in)::p
  type(soil_phase_binding56_result_t),intent(out)::out
  type(phase_energy13_result_t)::caloric
  integer::n,i,j
  real(real128)::mass0,mass1,source_in,source_out,face
  out=soil_phase_binding56_result_t()
  if(.not.h%ready.or..not.h%ports_known.or..not.p%ready.or..not.p%partition_known)return
  if(len_trim(h%context)/=64.or.len_trim(p%context)/=64)return
  if(len_trim(h%owner)==0.or.len_trim(p%owner)==0)return
  if(h%generation<0.or.p%generation<0)return
  if(any(.not.ieee_is_finite([h%t0,h%t1,p%t0,p%t1])))return
  if(h%t1<=h%t0.or.p%t1<=p%t0)return
  out%status=SP56_CONTEXT
  if(h%context/=p%context.or.h%generation/=p%generation)return
  if(h%t0/=p%t0.or.h%t1/=p%t1)return
  out%status=SP56_CONVENTION
  if(h%water_convention/=SP56_ALL_WATER_PHASES)return
  out%status=SP56_INPUT
  ! Sequential allocation/shape validation: no short-circuit assumption.
  if(.not.allocated(h%water0))return
  if(.not.allocated(h%water1))return
  n=size(h%water0)
  if(n<1.or.size(h%water1)/=n)return
  if(any(.not.ieee_is_finite(h%water0)).or.any(.not.ieee_is_finite(h%water1)))return
  if(any(h%water0<0).or.any(h%water1<0))return
  if(.not.allocated(h%face))return
  if(size(h%face)/=n+1)return
  if(.not.allocated(h%source_in))return
  if(.not.allocated(h%source_out))return
  if(size(h%source_in)/=n.or.size(h%source_out)/=n)return
  if(any(.not.ieee_is_finite(h%face)))return
  if(any(.not.ieee_is_finite(h%source_in)).or.any(.not.ieee_is_finite(h%source_out)))return
  if(any(h%source_in<0).or.any(h%source_out<0))return
  if(.not.allocated(p%caloric%t0))return
  if(size(p%caloric%t0)/=n)return
  ! The unchanged parent validates all caloric shapes, known active donors,
  ! phase roles, local mass and local energy before any ledger is published.
  call evaluate_phase_energy13(p%caloric,caloric)
  out%parent_status=caloric%status
  out%status=SP56_CALORIC
  if(.not.caloric%admissible)return
  allocate(out%binding0(n),out%binding1(n),out%binding_face(n+1), &
   out%binding_source_in(n),out%binding_source_out(n),out%hydraulic_balance(n))
  do j=1,n
   mass0=0;mass1=0;source_in=0;source_out=0
   do i=1,size(p%caloric%phase)
    if(p%caloric%phase(i)==PE_DRY_GAS)cycle
    mass0=mass0+real(p%caloric%m0(i,j),real128)
    mass1=mass1+real(p%caloric%m1(i,j),real128)
    source_in=source_in+real(p%caloric%source_in(i,j),real128)
    source_out=source_out+real(p%caloric%source_out(i,j),real128)
   end do
   out%binding0(j)=mass0-real(h%water0(j),real128)
   out%binding1(j)=mass1-real(h%water1(j),real128)
   out%binding_source_in(j)=source_in-real(h%source_in(j),real128)
   out%binding_source_out(j)=source_out-real(h%source_out(j),real128)
   out%hydraulic_balance(j)=real(h%water1(j),real128)-real(h%water0(j),real128) &
    -real(h%face(j),real128)+real(h%face(j+1),real128) &
    -real(h%source_in(j),real128)+real(h%source_out(j),real128)
  end do
  do j=1,n+1
   face=0
   do i=1,size(p%caloric%phase)
    if(p%caloric%phase(i)==PE_DRY_GAS)cycle
    face=face+real(p%caloric%face(i,j),real128)
   enddo
   out%binding_face(j)=face-real(h%face(j),real128)
  enddo
  out%maximum_port_residual=max(maxval(abs(out%binding_face)), &
   maxval(abs(out%binding_source_in)),maxval(abs(out%binding_source_out)))
  out%maximum_hydraulic_residual=maxval(abs(out%hydraulic_balance))
  out%maximum_binding_residual=max(maxval(abs(out%binding0)),maxval(abs(out%binding1)))
  out%status=SP56_INVENTORY
  if(out%maximum_binding_residual>real(PE_MASS_LIMIT,real128))return
  out%status=SP56_PORT
  if(out%maximum_port_residual>real(PE_MASS_LIMIT,real128))return
  out%status=SP56_WATER_BALANCE
  if(out%maximum_hydraulic_residual>real(PE_MASS_LIMIT,real128))return
  ! No rejected observation can expose a prior admissible caloric result.
  out%ledger=caloric;out%admissible=.true.;out%status=SP56_OK
 end subroutine
end module
