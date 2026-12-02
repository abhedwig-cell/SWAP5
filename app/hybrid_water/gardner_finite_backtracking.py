"""Explicit finite exponential trial and safeguarded Newton merit backtracking.

This owner changes numerical trial selection only. Original constitutive
functions, Jacobian direction, all acceptance criteria and rollback stay literal.
All bracket variables are local to one Newton iteration; no retained state.
"""
from pathlib import Path
import hashlib
POLICY='original-gardner-finite-trial-and-merit-bracket-v1'
MODULE='hybrid_gardner_finite_backtracking'


def source():
    return """module hybrid_gardner_finite_backtracking
  use iso_fortran_env,only:real128
  use ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  public::representable_exponential_trial,finite_newton_trial,merit_bracket_next
contains
  logical function representable_exponential_trial(head,layer,models,cofgen) result(valid)
    real(8),intent(in)::head(:),cofgen(:,:)
    integer,intent(in)::layer(:),models(:)
    integer::i
    real(real128)::alpha,range,ksat,scale,argument,bound
    real(8)::rounded_argument
    valid=.false.
    if(size(head)<1)return
    if(size(layer)/=size(head).or.size(cofgen,2)<size(head).or.size(cofgen,1)<4)return
    if(any(.not.ieee_is_finite(head)))return
    do i=1,size(head)
      if(layer(i)<1.or.layer(i)>size(models))return
      if(models(layer(i))/=2)cycle
      if(any(.not.ieee_is_finite(cofgen(1:4,i))))return
      alpha=real(cofgen(4,i),real128)
      range=real(cofgen(2,i),real128)-real(cofgen(1,i),real128)
      ksat=real(cofgen(3,i),real128)
      if(alpha<=0.or.range<=0.or.ksat<0)return
      ! Exact binary64 operand product fits113-bit real128 before rounding.
      argument=alpha*real(head(i),real128)
      if(abs(argument)>real(huge(1d0),real128))return
      rounded_argument=real(argument,8)
      ! Cover original retention, capacity, conductivity and derivative factors.
      scale=max(1.0_real128,abs(range),abs(alpha*range),abs(ksat),abs(alpha*ksat))
      bound=log(real(huge(1d0),real128)/scale)
      if(real(rounded_argument,real128)>bound)return
    end do
    valid=.true.
  end function

  subroutine finite_newton_trial(previous,direction,layer,models,cofgen,factor,head,upper,valid,halvings)
    real(8),intent(in)::previous(:),direction(:),cofgen(:,:)
    integer,intent(in)::layer(:),models(:)
    real(8),intent(inout)::factor,head(:),upper
    logical,intent(out)::valid
    integer,intent(out)::halvings
    real(8)::next
    valid=.false.;halvings=0
    if(size(head)/=size(previous).or.size(head)/=size(direction))return
    if(any(.not.ieee_is_finite(previous)).or.any(.not.ieee_is_finite(direction)))return
    if(.not.ieee_is_finite(factor).or.factor<=0d0.or.factor>1d0)return
    do
      if(representable_exponential_trial(head,layer,models,cofgen))then
        valid=.true.;return
      endif
      upper=min(upper,factor)
      next=0.5d0*factor
      if(next<=0d0.or.next==factor)then
        head=previous;return
      endif
      factor=next;halvings=halvings+1
      ! Literal original binary64 Newton proposal; no head/stock correction.
      head=previous-factor*direction
    enddo
  end subroutine

  subroutine merit_bracket_next(original_mass,trial_mass,trial_merit,lower,upper,factor)
    real(8),intent(in)::original_mass,trial_mass,trial_merit
    real(8),intent(inout)::lower,upper,factor
    real(8)::next
    if(.not.ieee_is_finite(trial_merit).or..not.ieee_is_finite(trial_mass))then
      upper=min(upper,factor)
    elseif(ieee_is_finite(original_mass).and.original_mass/=0d0.and.trial_mass/=0d0)then
      if(sign(1d0,trial_mass)/=sign(1d0,original_mass))then
        upper=min(upper,factor)
      else
        lower=max(lower,factor)
      endif
    else
      factor=factor/3d0;return
    endif
    next=lower+0.5d0*(upper-lower)
    if(lower>=upper.or.next<=lower.or.next>=upper.or.next==factor)then
      factor=factor/3d0
    else
      factor=next
    endif
  end subroutine
end module
"""


def metadata():
    return dict(policy=POLICY,numerical_owner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),generated_component_sha256=hashlib.sha256(source().encode('cp1252')).hexdigest(),physical_equations_changed=False,original_thresholds_relaxed=False,retained_state=False,whole_host_qualified=False)
