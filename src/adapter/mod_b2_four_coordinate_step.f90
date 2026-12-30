! Stateless numerical proposal; signed coordinates, no inventory or admission.
module mod_b2_four_coordinate_step
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 implicit none
 private
 type,public::b2_four_coordinate_step_t
  logical::available=.false.
  integer::status=1
  real(real64)::candidate(4)=0,delta(4)=0,predicted_residual(4)=0
  real(real64)::step_fraction=0,reciprocal_condition=0
 end type
 public::trial_b2_four_coordinate_step
contains
 pure subroutine trial_b2_four_coordinate_step(x,residual,jacobian,coordinate_scale,residual_scale, &
  lower,upper,trust_radius,out)
  real(real64),intent(in)::x(:),residual(:),jacobian(:,:),coordinate_scale(:),residual_scale(:),lower(:),upper(:),trust_radius
  type(b2_four_coordinate_step_t),intent(out)::out
  type(b2_four_coordinate_step_t)::trial
  real(real128)::a(4,4),work(4,9),row(9),direction(4),fraction(4),bound(4),point(4),actual_delta(4),predicted(4)
  real(real128)::matrix_scale,pivot,factor,norm_a,norm_inverse,alpha,step_norm
  logical::bound_active(4)
  integer::i,j,k,p
  out=b2_four_coordinate_step_t()
  if(size(x)/=4.or.size(residual)/=4.or.size(coordinate_scale)/=4.or.size(residual_scale)/=4)return
  if(size(lower)/=4.or.size(upper)/=4.or.size(jacobian,1)/=4.or.size(jacobian,2)/=4)return
  if(.not.all(ieee_is_finite(x)).or..not.all(ieee_is_finite(residual)).or. &
   .not.all(ieee_is_finite(jacobian)).or..not.all(ieee_is_finite(coordinate_scale)).or. &
   .not.all(ieee_is_finite(residual_scale)).or..not.all(ieee_is_finite(lower)).or. &
   .not.all(ieee_is_finite(upper)).or..not.ieee_is_finite(trust_radius))return
  if(minval(coordinate_scale)<=0.or.minval(residual_scale)<=0.or.trust_radius<=0)return
  if(any(lower>upper).or.any(x<lower).or.any(x>upper))return
  ! Unit-aware Newton system in wide scratch. Pivoting allows nonsymmetric,
  ! indefinite matrices. The epsilon test refuses numerical rank loss only;
  ! every proposed point must still pass the caller's true native residual.
  do i=1,4
   do j=1,4
    a(i,j)=real(jacobian(i,j),real128)*real(coordinate_scale(j),real128)/real(residual_scale(i),real128)
   enddo
  enddo
  matrix_scale=maxval(abs(a));out%status=2
  if(matrix_scale==0)return
  a=a/matrix_scale;norm_a=maxval(sum(abs(a),dim=2))
  work=0;work(:,1:4)=a
  do i=1,4
   work(i,4+i)=1
   work(i,9)=-real(residual(i),real128)/real(residual_scale(i),real128)/matrix_scale
  enddo
  do k=1,4
   p=k-1+maxloc(abs(work(k:4,k)),dim=1)
   pivot=work(p,k)
   if(abs(pivot)<=64*epsilon(1.0_real128)*norm_a)return
   if(p/=k)then
    row=work(k,:);work(k,:)=work(p,:);work(p,:)=row
   endif
   work(k,:)=work(k,:)/pivot
   do i=1,4
    if(i==k)cycle
    factor=work(i,k);work(i,:)=work(i,:)-factor*work(k,:)
   enddo
  enddo
  out%status=4
  if(.not.all(ieee_is_finite(work)))return
  direction=work(:,9);norm_inverse=maxval(sum(abs(work(:,5:8)),dim=2))
  if(norm_inverse<=0)return
  step_norm=maxval(abs(direction));out%status=3
  if(step_norm==0)return
  alpha=1
  if(step_norm>real(trust_radius,real128))alpha=real(trust_radius,real128)/step_norm
  fraction=1;bound=0;bound_active=.false.
  do i=1,4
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
  out%status=4
  if(alpha<real(nearest(0d0,1d0),real128))return
  point=real(x,real128)+(alpha*direction)*real(coordinate_scale,real128)
  do i=1,4
   if(bound_active(i).and.alpha==fraction(i))point(i)=bound(i)
  enddo
  if(.not.all(ieee_is_finite(point)))return
  if(any(point<real(lower,real128)).or.any(point>real(upper,real128)))return
  if(any(abs(point)>real(huge(1d0),real128)))return
  trial%candidate=real(point,real64)
  actual_delta=real(trial%candidate,real128)-real(x,real128)
  if(any(abs(actual_delta)>real(huge(1d0),real128)))return
  trial%delta=real(actual_delta,real64);out%status=3
  if(all(trial%candidate==x))return
  predicted=real(residual,real128)+matmul(real(jacobian,real128),actual_delta)
  out%status=4
  if(.not.all(ieee_is_finite(predicted)).or.any(abs(predicted)>real(huge(1d0),real128)))return
  trial%predicted_residual=real(predicted,real64)
  trial%reciprocal_condition=real(1/(norm_a*norm_inverse),real64)
  trial%step_fraction=real(alpha,real64);trial%status=0;trial%available=.true.;out=trial
 end subroutine
end module
