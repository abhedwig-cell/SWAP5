! Read-only caloric trajectory evaluator. This is not a phase equilibrium or
! temperature solver. All amounts are step-integrated SI quantities per m2.
module mod_phase_energy13
  use, intrinsic :: iso_fortran_env, only: real64, real128
  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
  implicit none
  private
  integer, parameter, public :: PE_OK=0, PE_INPUT=1, PE_ROLE=2, PE_NUMERIC=3, PE_MASS=4, PE_ENERGY=5
  integer, parameter, public :: PE_LIQUID=1, PE_VAPOR=2, PE_ICE=3, PE_DRY_GAS=4
  integer, parameter, public :: PE_PURE_CONDUCTION=1, PE_LEGACY_APPARENT=2, PE_SENSIBLE_SOLID=1
  real(real64), parameter, public :: PE_MASS_LIMIT=1.e-12_real64, PE_ENERGY_LIMIT=1.e-5_real64
  type, public :: phase_energy13_request_t
    integer, allocatable :: phase(:)
    real(real64), allocatable :: cp(:), href(:)
    real(real64) :: tref=0, tmin=0, tmax=0
    logical :: properties_available=.false.
    integer :: conduction_role=0, solid_role=0
    character(len=128) :: phase_owner='', conduction_owner=''
    real(real64), allocatable :: t0(:), t1(:), solid(:), m0(:,:), m1(:,:)
    real(real64), allocatable :: face(:,:), source_in(:,:), source_out(:,:)
    real(real64), allocatable :: source_t(:,:), boundary_t(:,:), transfer(:,:,:)
    real(real64), allocatable :: conduction(:), heat(:)
    logical, allocatable :: inventory_known(:,:), source_t_known(:,:), boundary_t_known(:,:)
    logical, allocatable :: solid_known(:), conduction_known(:), heat_known(:), transfer_known(:)
  end type
  type, public :: phase_energy13_result_t
    integer :: status=PE_INPUT
    logical :: evaluated=.false., admissible=.false.
    logical :: phase_equilibrium_qualified=.false., whole_swap_energy_qualified=.false.
    real(real64), allocatable :: mass_residual(:,:), phase_column(:), energy_residual(:)
    real(real64), allocatable :: u0(:), u1(:), phase_energy_face(:,:), net_energy(:)
    real(real64) :: water_column=0, dry_gas_column=0, energy_column=0
  end type
  public :: evaluate_phase_energy13
  public :: observe_exterior_phase_energy13
  public :: observe_specific_enthalpy_phase_energy13, observe_outer_advective_phase_energy13
contains
  ! Shape validation is deliberately sequential: Fortran does not guarantee
  ! short-circuit evaluation of logical operands on absent allocatables.
  logical function valid(r) result(ok)
    type(phase_energy13_request_t), intent(in) :: r
    integer :: p,n,i,j,k
    real(real128) :: hleft,hright
    ok=.false.
    if (.not.r%properties_available) return
    if (.not.allocated(r%phase)) return
    p=size(r%phase)
    if (p<1.or.p>4) return
    if (any(r%phase<1).or.any(r%phase>4)) return
    do i=2,p
      if (r%phase(i)<=r%phase(i-1)) return
    end do
    if (.not.allocated(r%cp).or..not.allocated(r%href)) return
    if (size(r%cp)/=p.or.size(r%href)/=p) return
    if (any(.not.ieee_is_finite(r%cp)).or.any(.not.ieee_is_finite(r%href))) return
    if (any(r%cp<=0)) return
    if (.not.ieee_is_finite(r%tref).or..not.ieee_is_finite(r%tmin).or..not.ieee_is_finite(r%tmax)) return
    if (r%tmin>=r%tmax) return
    ! Positive latent contrasts over the full declared temperature interval.
    do i=1,p
      do j=1,p
        if (.not.((r%phase(i)==2.and.r%phase(j)==1).or. &
                  (r%phase(i)==1.and.r%phase(j)==3).or. &
                  (r%phase(i)==2.and.r%phase(j)==3))) cycle
        do k=1,2
          hleft=real(r%href(i),real128)+real(r%cp(i),real128)* &
            (real(merge(r%tmin,r%tmax,k==1),real128)-real(r%tref,real128))
          hright=real(r%href(j),real128)+real(r%cp(j),real128)* &
            (real(merge(r%tmin,r%tmax,k==1),real128)-real(r%tref,real128))
          if (hleft<=hright) return
        end do
      end do
    end do
    if (.not.allocated(r%t0).or..not.allocated(r%t1).or..not.allocated(r%solid)) return
    n=size(r%t0)
    if (n<1.or.size(r%t1)/=n.or.size(r%solid)/=n) return
    if (.not.allocated(r%m0).or..not.allocated(r%m1).or..not.allocated(r%face)) return
    if (any(shape(r%m0)/=[p,n]).or.any(shape(r%m1)/=[p,n]).or.any(shape(r%face)/=[p,n+1])) return
    if (.not.allocated(r%source_in).or..not.allocated(r%source_out).or..not.allocated(r%source_t)) return
    if (any(shape(r%source_in)/=[p,n]).or.any(shape(r%source_out)/=[p,n])) return
    if (any(shape(r%source_t)/=[p,n])) return
    if (.not.allocated(r%boundary_t).or..not.allocated(r%transfer)) return
    if (any(shape(r%boundary_t)/=[p,2]).or.any(shape(r%transfer)/=[p,p,n])) return
    if (.not.allocated(r%conduction).or..not.allocated(r%heat)) return
    if (size(r%conduction)/=n+1.or.size(r%heat)/=n) return
    if (.not.allocated(r%inventory_known).or..not.allocated(r%source_t_known)) return
    if (.not.allocated(r%boundary_t_known).or..not.allocated(r%transfer_known)) return
    if (any(shape(r%inventory_known)/=[p,2]).or.any(shape(r%source_t_known)/=[p,n])) return
    if (any(shape(r%boundary_t_known)/=[p,2]).or.size(r%transfer_known)/=n) return
    if (.not.allocated(r%solid_known).or..not.allocated(r%conduction_known).or..not.allocated(r%heat_known)) return
    if (size(r%solid_known)/=n.or.size(r%conduction_known)/=n+1.or.size(r%heat_known)/=n) return
    if (.not.all(r%inventory_known).or..not.all(r%transfer_known).or..not.all(r%solid_known)) return
    if (.not.all(r%conduction_known).or..not.all(r%heat_known)) return
    if (any(.not.ieee_is_finite(r%t0)).or.any(.not.ieee_is_finite(r%t1))) return
    if (any(r%t0<r%tmin).or.any(r%t0>r%tmax).or.any(r%t1<r%tmin).or.any(r%t1>r%tmax)) return
    if (any(.not.ieee_is_finite(r%solid)).or.any(r%solid<0)) return
    if (any(.not.ieee_is_finite(r%m0)).or.any(.not.ieee_is_finite(r%m1))) return
    if (any(r%m0<0).or.any(r%m1<0)) return
    if (any(.not.ieee_is_finite(r%face))) return
    if (any(.not.ieee_is_finite(r%source_in)).or.any(.not.ieee_is_finite(r%source_out))) return
    if (any(r%source_in<0).or.any(r%source_out<0)) return
    if (any(.not.ieee_is_finite(r%source_t)).or.any(.not.ieee_is_finite(r%boundary_t))) return
    if (any(r%source_t<r%tmin).or.any(r%source_t>r%tmax)) return
    if (any(r%boundary_t<r%tmin).or.any(r%boundary_t>r%tmax)) return
    if (any(.not.ieee_is_finite(r%transfer)).or.any(r%transfer<0)) return
    if (any(.not.ieee_is_finite(r%conduction)).or.any(.not.ieee_is_finite(r%heat))) return
    do i=1,p
      if (any(r%transfer(i,i,:)/=0)) return
      do j=1,p
        if ((r%phase(i)==4).neqv.(r%phase(j)==4)) then
          if (any(r%transfer(i,j,:)/=0)) return
        end if
      end do
      if (any(r%source_in(i,:)>0.and..not.r%source_t_known(i,:))) return
      if (r%face(i,1)>0.and..not.r%boundary_t_known(i,1)) return
      if (r%face(i,n+1)<0.and..not.r%boundary_t_known(i,2)) return
    end do
    ok=.true.
  end function

  subroutine evaluate_phase_energy13(r,out)
    type(phase_energy13_request_t), intent(in) :: r
    type(phase_energy13_result_t), intent(out) :: out
    type(phase_energy13_result_t) :: v
    integer :: p,n,i,j,k,donor
    real(real128), allocatable :: dm(:,:), ef(:,:), u0(:),u1(:),net(:),er(:),pc(:)
    real(real128) :: h,t,mass_limit,energy_limit,w,g,col
    out=phase_energy13_result_t()
    if (.not.valid(r)) return
    out%status=PE_ROLE
    if (len_trim(r%phase_owner)==0.or.len_trim(r%conduction_owner)==0) return
    if (r%solid_role/=PE_SENSIBLE_SOLID) return
    if (r%conduction_role/=PE_PURE_CONDUCTION.and.r%conduction_role/=PE_LEGACY_APPARENT) return
    if (r%conduction_role==PE_LEGACY_APPARENT) then
      if (any(r%phase==PE_VAPOR).or.any(r%phase==PE_ICE)) return
    end if
    out%status=PE_NUMERIC
    p=size(r%phase); n=size(r%t0)
    allocate(dm(p,n),ef(p,n+1),u0(n),u1(n),net(n),er(n),pc(p))
    dm=0;ef=0;u0=0;u1=0;net=0
    do j=1,n
      u0(j)=real(r%solid(j),real128)*(real(r%t0(j),real128)-real(r%tref,real128))
      u1(j)=real(r%solid(j),real128)*(real(r%t1(j),real128)-real(r%tref,real128))
      do i=1,p
        u0(j)=u0(j)+real(r%m0(i,j),real128)*enthalpy(i,r%t0(j))
        u1(j)=u1(j)+real(r%m1(i,j),real128)*enthalpy(i,r%t1(j))
        dm(i,j)=real(r%m1(i,j),real128)-real(r%m0(i,j),real128) &
          -real(r%face(i,j),real128)+real(r%face(i,j+1),real128) &
          -real(r%source_in(i,j),real128)+real(r%source_out(i,j),real128)
        do k=1,p
          dm(i,j)=dm(i,j)-real(r%transfer(k,i,j),real128)+real(r%transfer(i,k,j),real128)
        end do
      end do
    end do
    do j=1,n+1
      do i=1,p
        if (r%face(i,j)==0) cycle
        donor=merge(j-1,j,r%face(i,j)>0)
        if (donor==0) then
          t=real(r%boundary_t(i,1),real128)
        else if (donor==n+1) then
          t=real(r%boundary_t(i,2),real128)
        else
          t=real(r%t1(donor),real128)
        end if
        h=real(r%href(i),real128)+real(r%cp(i),real128)*(t-real(r%tref,real128))
        ef(i,j)=real(r%face(i,j),real128)*h
      end do
    end do
    do j=1,n
      net(j)=real(r%conduction(j),real128)-real(r%conduction(j+1),real128)+real(r%heat(j),real128)
      do i=1,p
        net(j)=net(j)+ef(i,j)-ef(i,j+1) &
          +real(r%source_in(i,j),real128)*enthalpy(i,r%source_t(i,j)) &
          -real(r%source_out(i,j),real128)*enthalpy(i,r%t1(j))
      end do
    end do
    er=u1-u0-net; pc=sum(dm,dim=2); w=0;g=0
    do i=1,p
      if (r%phase(i)==PE_DRY_GAS) then
        g=g+pc(i)
      else
        w=w+pc(i)
      end if
    end do
    col=sum(er)
    ! Publish no ledger if binary64 cannot represent a diagnostic to a fixed
    ! sub-budget. This never repairs residuals or increases physical tolerances.
    if (.not.representable(reshape(dm,[p*n]),PE_MASS_LIMIT/16)) return
    if (.not.representable(pc,PE_MASS_LIMIT/16)) return
    if (.not.representable([w,g],PE_MASS_LIMIT/16)) return
    if (.not.representable(reshape(ef,[p*(n+1)]),PE_ENERGY_LIMIT/16)) return
    if (.not.representable(u0,PE_ENERGY_LIMIT/16).or..not.representable(u1,PE_ENERGY_LIMIT/16)) return
    if (.not.representable(net,PE_ENERGY_LIMIT/16).or..not.representable(er,PE_ENERGY_LIMIT/16)) return
    if (.not.representable([col],PE_ENERGY_LIMIT/16)) return
    v%mass_residual=real(dm,real64);v%phase_column=real(pc,real64)
    v%water_column=real(w,real64);v%dry_gas_column=real(g,real64)
    v%u0=real(u0,real64);v%u1=real(u1,real64);v%net_energy=real(net,real64)
    v%phase_energy_face=real(ef,real64);v%energy_residual=real(er,real64);v%energy_column=real(col,real64)
    v%evaluated=.true.;v%status=PE_MASS
    mass_limit=real(PE_MASS_LIMIT,real128);energy_limit=real(PE_ENERGY_LIMIT,real128)
    if (maxval(abs(dm))<=mass_limit.and.maxval(abs(pc))<=mass_limit.and. &
        abs(w)<=mass_limit.and.abs(g)<=mass_limit) then
      v%status=PE_ENERGY
      if (maxval(abs(er))<=energy_limit.and.abs(col)<=energy_limit) then
        v%status=PE_OK;v%admissible=.true.
      end if
    end if
    out=v
  contains
    real(real128) function enthalpy(phase,temp) result(value)
      integer, intent(in) :: phase
      real(real64), intent(in) :: temp
      value=real(r%href(phase),real128)+real(r%cp(phase),real128)* &
        (real(temp,real128)-real(r%tref,real128))
    end function
  end subroutine

  logical function representable(x,limit) result(ok)
    real(real128), intent(in) :: x(:)
    real(real64), intent(in) :: limit
    real(real64), allocatable :: rounded(:)
    ok=.false.
    if (any(.not.ieee_is_finite(x))) return
    if (any(abs(x)>real(huge(0._real64),real128))) return
    rounded=real(x,real64)
    if (any(abs(x-real(rounded,real128))>real(limit,real128))) return
    ok=.true.
  end function
  subroutine observe_exterior_phase_energy13(r,exterior,status)
    type(phase_energy13_request_t),intent(in)::r
    real(real128),intent(out)::exterior
    integer,intent(out)::status
    type(phase_energy13_result_t)::v
    real(real128)::value,t
    integer::i,j,n
    ! True exterior assembly, never a stock difference or a closing residual.
    ! The original evaluator owns readiness, all roles and fixed local budgets.
    exterior=0
    call evaluate_phase_energy13(r,v);status=v%status
    if(.not.v%admissible)return
    n=size(r%t0)
    value=real(r%conduction(1),real128)-real(r%conduction(n+1),real128)+sum(real(r%heat,real128))
    do i=1,size(r%phase)
      if(r%face(i,1)/=0)then
        t=real(merge(r%boundary_t(i,1),r%t1(1),r%face(i,1)>0),real128)
        value=value+real(r%face(i,1),real128)*h(i,t)
      endif
      if(r%face(i,n+1)/=0)then
        t=real(merge(r%t1(n),r%boundary_t(i,2),r%face(i,n+1)>0),real128)
        value=value-real(r%face(i,n+1),real128)*h(i,t)
      endif
      do j=1,n
        value=value+real(r%source_in(i,j),real128)*h(i,real(r%source_t(i,j),real128)) &
          -real(r%source_out(i,j),real128)*h(i,real(r%t1(j),real128))
      enddo
    enddo
    status=PE_NUMERIC
    if(.not.ieee_is_finite(value))return
    exterior=value;status=PE_OK
  contains
    real(real128) function h(i,t)result(value)
      integer,intent(in)::i
      real(real128),intent(in)::t
      value=real(r%href(i),real128)+real(r%cp(i),real128)*(t-real(r%tref,real128))
    end function
  end subroutine
  subroutine observe_specific_enthalpy_phase_energy13(r,index,temperature,temperature_known,enthalpy,status)
    type(phase_energy13_request_t),intent(in)::r
    integer,intent(in)::index
    real(real64),intent(in)::temperature
    logical,intent(in)::temperature_known
    real(real128),intent(out)::enthalpy
    integer,intent(out)::status
    type(phase_energy13_result_t)::v
    real(real128)::value
    enthalpy=0
    call evaluate_phase_energy13(r,v);status=v%status
    if(.not.v%admissible)return
    status=PE_INPUT
    if(index<1.or.index>size(r%phase).or..not.temperature_known)return
    if(.not.ieee_is_finite(temperature))return
    if(temperature<r%tmin.or.temperature>r%tmax)return
    value=real(r%href(index),real128)+real(r%cp(index),real128)*(real(temperature,real128)-real(r%tref,real128))
    status=PE_NUMERIC
    if(.not.ieee_is_finite(value))return
    enthalpy=value;status=PE_OK
  end subroutine
  subroutine observe_outer_advective_phase_energy13(r,top,bottom,status)
    type(phase_energy13_request_t),intent(in)::r
    real(real128),intent(out)::top,bottom
    integer,intent(out)::status
    type(phase_energy13_result_t)::v
    real(real128)::a,b,t
    integer::i,n
    top=0;bottom=0
    call evaluate_phase_energy13(r,v);status=v%status
    if(.not.v%admissible)return
    a=0;b=0;n=size(r%t1)
    do i=1,size(r%phase)
      if(r%face(i,1)/=0)then
        t=real(merge(r%boundary_t(i,1),r%t1(1),r%face(i,1)>0),real128)
        a=a+real(r%face(i,1),real128)*(real(r%href(i),real128)+real(r%cp(i),real128)*(t-real(r%tref,real128)))
      endif
      if(r%face(i,n+1)/=0)then
        t=real(merge(r%t1(n),r%boundary_t(i,2),r%face(i,n+1)>0),real128)
        b=b+real(r%face(i,n+1),real128)*(real(r%href(i),real128)+real(r%cp(i),real128)*(t-real(r%tref,real128)))
      endif
    enddo
    status=PE_NUMERIC
    if(any(.not.ieee_is_finite([a,b])))return
    top=a;bottom=b;status=PE_OK
  end subroutine
end module
