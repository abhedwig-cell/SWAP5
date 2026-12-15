! Caller-owned numerical method for the EXACT PG62 native caloric residual.
! Native SF57/E13/E56 remain physical authorities. No phase formula is copied.
module mod_b2_newton_phase_heat
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_profile_gas_soil_energy62
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 use mod_reference_linear_solver,only:reference_tridag
 implicit none
 private
 integer,parameter,public::B2_NH_OK=0,B2_NH_INPUT=1,B2_NH_NATIVE=2,B2_NH_LINEAR=3,B2_NH_LINE=4,B2_NH_LIMIT=5
 type,public::b2_newton_heat_result_t
  logical::produced=.false.
  integer::status=B2_NH_INPUT,native_status=0,iterations=0,evaluations=0
  type(phase_energy13_request_t)::caloric
  type(phase_energy13_result_t)::ledger
  type(soil_phase_binding56_result_t)::binding
  real(real128),allocatable::residual(:)
  real(real64),allocatable::last_temperature(:),last_step(:)
  real(real64)::residual_history(25)=0
 end type
 public::trial_b2_newton_phase_heat
contains
 subroutine trial_b2_newton_phase_heat(context,prior,forcing,guess0,tmin,tmax,out,prepared_enabled,branch_aware,prepared_prior,adaptive_fd)
  type(profile_gas62_context_t),intent(in)::context
  type(profile_gas62_state_t),intent(in)::prior
  type(profile_gas62_forcing_t),intent(in)::forcing
  real(real64),intent(in)::guess0(:),tmin,tmax
  type(b2_newton_heat_result_t),intent(out)::out
  logical,intent(in),optional::prepared_enabled
  logical,intent(in),optional::branch_aware
  type(profile_gas62_prepared_prior_t),intent(in),optional::prepared_prior
  logical,intent(in),optional::adaptive_fd
  type(phase_energy13_request_t)::q,localq,candidate_q
  type(phase_energy13_result_t)::ledger,localledger,candidate_ledger
  type(soil_phase_binding56_result_t)::binding,candidate_binding
  type(profile_gas62_prepared_t),allocatable::prepared
  logical::use_prepared,use_branch,use_adaptive
  real(real128),allocatable::r(:),candidate_r(:)
  real(real128)::rp,rm,rbase,norm,candidate_norm
  logical::ice_base,ice_plus,ice_minus
  real(real64)::t(size(guess0)),tp(size(guess0)),tm(size(guess0)),candidate(size(guess0)), &
   lower(size(guess0)),diag(size(guess0)),upper(size(guess0)),rhs(size(guess0)),step(size(guess0)),gamma(size(guess0))
  real(real64)::epsilon,alpha,value,accepted_step(size(guess0))
  real(real128)::previous_norm
  integer::n,it,j,col,k,back,linear_status,phase_index
  out=b2_newton_heat_result_t();n=size(guess0)
  if(n<2.or.n>PG62_MAX_CELLS)return
  if(any(.not.ieee_is_finite(guess0)).or..not.all(ieee_is_finite([tmin,tmax])))return
  if(tmin>=tmax.or.any(guess0<tmin).or.any(guess0>tmax))return
  use_prepared=.true.
  use_branch=.true.
  use_adaptive=.true.
  if(present(prepared_enabled))use_prepared=prepared_enabled
  if(present(branch_aware))use_branch=branch_aware
  if(present(adaptive_fd))use_adaptive=adaptive_fd
  if(use_prepared)then
   allocate(prepared)
   if(present(prepared_prior))then
    call prepare_profile_gas62_temperature_trial(context,prior,forcing,prepared,k,prior=prepared_prior)
   else
    call prepare_profile_gas62_temperature_trial(context,prior,forcing,prepared,k)
   endif
   out%native_status=k
   if(k/=PG62_OK)then
    out%status=B2_NH_NATIVE;return
   endif
  endif
  ! Prepared-only calls own immutable context/prior/forcing by construction.
  ! The control path uses identical Newton steps with native uncached PG62.
  t=guess0
  accepted_step=0;previous_norm=huge(previous_norm)
  do it=0,24
   out%iterations=it
   if(use_prepared)then
    call evaluate_prepared_profile_gas62_temperature_trial(prepared,t,q,ledger,binding,r,k)
   else
    call evaluate_profile_gas62_temperature_trial(context,prior,forcing,t,q,ledger,binding,r,k)
   endif
   out%evaluations=out%evaluations+1;out%native_status=k
   out%status=B2_NH_NATIVE;if(k/=PG62_OK)return
   norm=maxval(abs(r))
   out%residual=r;out%last_temperature=t;out%residual_history(it+1)=real(norm,real64)
   ! Same native leaf residual target as PG62 (/1024) and independent E13/E56.
   if(norm<=real(PE_ENERGY_LIMIT,real128)/1024.and.ledger%admissible.and.binding%admissible)then
    out%caloric=q;out%ledger=ledger;out%binding=binding;out%residual=r
    out%status=B2_NH_OK;out%produced=.true.;return
   endif
   if(it==24)exit
   lower=0;diag=0;upper=0
   do j=1,n
    ! Neighbour temperatures enter ONLY the native linear conduction and
    ! incoming E13 advective h=href+cp*T. Differentiate those actual receipts
    ! exactly; only the nonlinear own-cell SF57 storage needs local FD.
    if(j>1)lower(j)=-forcing%conductance(j-1)
    if(j<n)upper(j)=-forcing%conductance(j)
    do phase_index=1,size(q%phase)
     if(j>1)lower(j)=lower(j)-max(q%face(phase_index,j),0d0)*q%cp(phase_index)
     if(j<n)upper(j)=upper(j)+min(q%face(phase_index,j+1),0d0)*q%cp(phase_index)
    enddo
    col=j
     epsilon=1d-4*max(1d0,abs(t(col)))
     ! A large fixed difference can average the steep native SF57 storage
     ! curve even when both samples contain ice. On measured stagnation,
     ! resolve the scale of the previous accepted numerical displacement.
     ! No melting/onset law or temperature is reconstructed here.
     if(use_adaptive.and.it>=2.and.norm>.25_real128*previous_norm.and.abs(accepted_step(col))<epsilon/16)then
      epsilon=min(epsilon,max(1d-12,4*abs(accepted_step(col))))
     endif
     tp=t;tm=t;tp(col)=min(tmax,t(col)+epsilon);tm(col)=max(tmin,t(col)-epsilon)
     if(tp(col)<=tm(col))return
     if(use_prepared)then
      call evaluate_prepared_profile_gas62_cell_trial(prepared,j,tp,localq,localledger,rp,k)
     else
      call evaluate_profile_gas62_cell_trial(context,prior,forcing,j,tp,localq,localledger,rp,k)
     endif
     out%evaluations=out%evaluations+1;out%native_status=k
     if(k/=PG62_OK)return
     ice_base=q%m1(2,j)>0;ice_plus=localq%m1(2,1)>0
     if(use_prepared)then
      call evaluate_prepared_profile_gas62_cell_trial(prepared,j,tm,localq,localledger,rm,k)
     else
      call evaluate_profile_gas62_cell_trial(context,prior,forcing,j,tm,localq,localledger,rm,k)
     endif
     out%evaluations=out%evaluations+1;out%native_status=k
     if(k/=PG62_OK)return
     ice_minus=localq%m1(2,1)>0
     if(.not.use_branch.or.((ice_plus.eqv.ice_base).and.(ice_minus.eqv.ice_base)))then
      value=real((rp-rm)/real(tp(col)-tm(col),real128),real64)
     else
      ! SF57 freezing onset is a native constitutive kink. Sampling across
      ! it averages two different sensible/phase-storage slopes and can stall
      ! an otherwise liquid Newton cell. Use the actual current branch's
      ! one-sided derivative; do not reconstruct an onset temperature/law.
      if(use_prepared)then
       call evaluate_prepared_profile_gas62_cell_trial(prepared,j,t,localq,localledger,rbase,k)
      else
       call evaluate_profile_gas62_cell_trial(context,prior,forcing,j,t,localq,localledger,rbase,k)
      endif
      out%evaluations=out%evaluations+1;out%native_status=k
      if(k/=PG62_OK)return
      if((ice_plus.eqv.ice_base).and.tp(col)>t(col))then
       value=real((rp-rbase)/real(tp(col)-t(col),real128),real64)
      else if((ice_minus.eqv.ice_base).and.tm(col)<t(col))then
       value=real((rbase-rm)/real(t(col)-tm(col),real128),real64)
      else
       value=real((rp-rm)/real(tp(col)-tm(col),real128),real64)
      endif
     endif
     if(.not.ieee_is_finite(value))return
     diag(j)=value
   enddo
   rhs=-real(r,real64)
   call reference_tridag(n,lower,diag,upper,rhs,step,gamma,linear_status)
   out%last_step=step
   out%status=B2_NH_LINEAR
   if(linear_status/=0.or.any(.not.ieee_is_finite(step)))return
   alpha=1
   out%status=B2_NH_LINE
   do back=0,32
    candidate=t+alpha*step
    if(all(candidate>=tmin).and.all(candidate<=tmax))then
     if(use_prepared)then
      call evaluate_prepared_profile_gas62_temperature_trial(prepared,candidate,candidate_q, &
       candidate_ledger,candidate_binding,candidate_r,k)
     else
      call evaluate_profile_gas62_temperature_trial(context,prior,forcing,candidate,candidate_q, &
       candidate_ledger,candidate_binding,candidate_r,k)
     endif
     out%evaluations=out%evaluations+1;out%native_status=k
     if(k==PG62_OK)then
      candidate_norm=maxval(abs(candidate_r))
      if(candidate_norm<norm*(1-1d-4*alpha).or.candidate_norm<=real(PE_ENERGY_LIMIT,real128)/1024)exit
     endif
    endif
    alpha=alpha/2
   enddo
   if(back>32)return
   accepted_step=candidate-t;previous_norm=norm;t=candidate
  enddo
  out%status=B2_NH_LIMIT
 end subroutine
end module
