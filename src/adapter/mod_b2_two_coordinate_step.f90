! Stateless numerical proposal only. No physical law, inventory or admission.
module mod_b2_two_coordinate_step
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 integer,parameter,public::B2_TWO_STEP_OK=0,B2_TWO_STEP_INPUT=1,B2_TWO_STEP_SINGULAR=2, &
  B2_TWO_STEP_NO_MOVE=3,B2_TWO_STEP_NUMERIC=4
 type,public::b2_two_coordinate_step_t
  logical::available=.false.
  integer::status=B2_TWO_STEP_INPUT
  real(real64)::candidate(2)=0,delta(2)=0,predicted_residual(2)=0
  real(real64)::step_fraction=0,reciprocal_condition=0
 end type
 public::trial_b2_two_coordinate_step
contains
 pure subroutine trial_b2_two_coordinate_step(x,residual,jacobian,coordinate_scale,residual_scale, &
  lower,upper,trust_radius,out)
  real(real64),intent(in)::x(:),residual(:),jacobian(:,:),coordinate_scale(:),residual_scale(:),lower(:),upper(:),trust_radius
  type(b2_two_coordinate_step_t),intent(out)::out
  type(b2_two_coordinate_step_t)::trial
  real(real128)::a(2,2),raw(2,2),r(2),numerator(2),direction(2),fraction(2),bound(2),point(2),actual_delta(2),predicted(2)
  real(real128)::matrix_scale,det,scaled_det,norm_a,norm_adjugate,condition,alpha,step_norm
  logical::bound_active(2)
  integer::i,j
  out=b2_two_coordinate_step_t()
  if(size(x)/=2.or.size(residual)/=2.or.size(coordinate_scale)/=2.or.size(residual_scale)/=2)return
  if(size(lower)/=2.or.size(upper)/=2.or.size(jacobian,1)/=2.or.size(jacobian,2)/=2)return
  if(.not.all(ieee_is_finite(x)).or..not.all(ieee_is_finite(residual)).or. &
   .not.all(ieee_is_finite(jacobian)).or..not.all(ieee_is_finite(coordinate_scale)).or. &
   .not.all(ieee_is_finite(residual_scale)).or..not.all(ieee_is_finite(lower)).or. &
   .not.all(ieee_is_finite(upper)).or..not.ieee_is_finite(trust_radius))return
  if(minval(coordinate_scale)<=0.or.minval(residual_scale)<=0.or.trust_radius<=0)return
  if(any(lower>upper).or.any(x<lower).or.any(x>upper))return
  ! Solve the ORIGINAL 2x2 system in wide scratch. Products of binary64
  ! coefficients fit here; exact rank is checked before row divisions could
  ! turn a singular matrix into a rounded, apparently invertible one.
  raw=real(jacobian,real128);r=real(residual,real128)
  det=raw(1,1)*raw(2,2)-raw(1,2)*raw(2,1)
  out%status=B2_TWO_STEP_SINGULAR
  if(det==0)return
  numerator=[-r(1)*raw(2,2)+raw(1,2)*r(2),-raw(1,1)*r(2)+r(1)*raw(2,1)]
  direction=(numerator/det)/real(coordinate_scale,real128)
  out%status=B2_TWO_STEP_NUMERIC
  if(.not.all(ieee_is_finite(direction)))return
  ! Scaled matrix supplies a unit-aware condition diagnostic. Row scaling
  ! does not change the mathematical Newton step or any physical residual.
  do i=1,2
   do j=1,2
    a(i,j)=real(jacobian(i,j),real128)*real(coordinate_scale(j),real128)/real(residual_scale(i),real128)
   enddo
  enddo
  matrix_scale=maxval(abs(a));a=a/matrix_scale
  scaled_det=a(1,1)*a(2,2)-a(1,2)*a(2,1)
  step_norm=maxval(abs(direction));out%status=B2_TWO_STEP_NO_MOVE
  if(step_norm==0)return
  alpha=1
  if(step_norm>real(trust_radius,real128))alpha=real(trust_radius,real128)/step_norm
  fraction=1;bound=0;bound_active=.false.
  do i=1,2
   if(direction(i)>0)then
    bound(i)=real(upper(i),real128)
    step_norm=(bound(i)-real(x(i),real128))/real(coordinate_scale(i),real128)
   elseif(direction(i)<0)then
    bound(i)=real(lower(i),real128)
    step_norm=(real(x(i),real128)-bound(i))/real(coordinate_scale(i),real128)
   else
    cycle
   endif
   if(step_norm<=abs(direction(i)))then
    fraction(i)=step_norm/abs(direction(i));bound_active(i)=.true.
    alpha=min(alpha,fraction(i))
   endif
  enddo
  if(alpha<=0)return
  out%status=B2_TWO_STEP_NUMERIC
  ! The reported common factor must itself be representable, not silently0.
  if(alpha<real(nearest(0d0,1d0),real128))return
  point=real(x,real128)+(alpha*direction)*real(coordinate_scale,real128)
  do i=1,2
   ! An exact limiting ray endpoint is represented by its declared bound;
   ! this is not independent clipping of the two proposal components.
   if(bound_active(i).and.alpha==fraction(i))point(i)=bound(i)
  enddo
  if(.not.all(ieee_is_finite(point)))return
  if(any(point<real(lower,real128)).or.any(point>real(upper,real128)))return
  if(any(abs(point)>real(huge(1d0),real128)))return
  trial%candidate=real(point,real64)
  actual_delta=real(trial%candidate,real128)-real(x,real128)
  if(any(abs(actual_delta)>real(huge(1d0),real128)))return
  trial%delta=real(actual_delta,real64)
  out%status=B2_TWO_STEP_NO_MOVE
  if(all(trial%candidate==x))return
  predicted=real(residual,real128)+matmul(real(jacobian,real128),actual_delta)
  out%status=B2_TWO_STEP_NUMERIC
  if(.not.all(ieee_is_finite(predicted)).or.any(abs(predicted)>real(huge(1d0),real128)))return
  norm_a=maxval(sum(abs(a),dim=2))
  norm_adjugate=max(abs(a(2,2))+abs(a(1,2)),abs(a(2,1))+abs(a(1,1)))
  condition=abs(scaled_det)/(norm_a*norm_adjugate)
  trial%predicted_residual=real(predicted,real64)
  trial%reciprocal_condition=real(condition,real64);trial%step_fraction=real(alpha,real64)
  trial%status=B2_TWO_STEP_OK;trial%available=.true.;out=trial
 end subroutine
end module
