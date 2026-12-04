program mean7_age61_accumulation_observer
use iso_fortran_env,only:real64,real128
use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
use mod_solute_compartment_state,only:solute_compartment_state_t
use mod_b111_age_tracer_substep
implicit none
integer,parameter::n=34,steps=1000000
type(solute_compartment_state_t)::state,candidate
type(b111_age_tracer_substep_forcing_t)::f
type(b111_age_tracer_substep_receipt_t)::receipt
real(real64)::density(n),prod64,total,limit,carry(n),after_carry(n),prod_carry,y,t
real(real128)::prod128,independent128
integer::mode,i,k
f%dt_day=1d-6
f%theta=[(.4d0+.001d0*dble(i),i=1,n)]
f%theta_previous=f%theta;f%production_theta_mean=f%theta
f%dz_cm=[(1d0+.1d0*dble(mod(i,7)),i=1,n)]
f%q_face_up_cm_day=spread(0d0,1,n+1)
f%root_sink_cm_day=spread(0d0,1,n)
allocate(f%qdra_cm_day(1,n));f%qdra_cm_day=0d0
f%face_left_weight=spread(.5d0,1,n-1);f%face_right_weight=f%face_left_weight
f%face_distance_cm=spread(1d0,1,n-1)
f%theta_sat_left=spread(.5d0,1,n-1);f%dispersivity_cm=spread(0d0,1,n-1)
f%accepted_surface_age_available=.true.;f%evaporative_top_retains_age=.true.
write(*,'(a)')'LABELLED_NUMERIC_ACCUMULATION_FIXTURE_NOT_HISTORICAL_FIELD_OR_FULL_MODEL'
do mode=1,3
 state=solute_compartment_state_t();state%age_amount=spread(0d0,1,n)
 state%sorbed_matrix_mass=spread(0d0,1,n);density=0d0
 prod64=0d0;prod128=0.0_real128;independent128=0.0_real128;carry=0d0;prod_carry=0d0
 do k=1,steps
  if(mode/=2)state%age_amount=density*f%dz_cm
  if(mode==3)then
   call advance_b111_age_tracer_substep(state,f,candidate,receipt,carry,after_carry)
  else
   call advance_b111_age_tracer_substep(state,f,candidate,receipt)
  end if
  if(receipt%status/=B111_AGE_SUBSTEP_OK)error stop 'Real AGE provider refused observation'
  density=candidate%age_amount/f%dz_cm
  if(mode==3)carry=after_carry+(density*f%dz_cm-candidate%age_amount)
  state=candidate
  if(mode==3)then
   y=receipt%production_amount_cm_day-prod_carry;t=prod64+y
   prod_carry=(t-prod64)-y;prod64=t
  else
   prod64=prod64+receipt%production_amount_cm_day
  end if
  prod128=prod128+real(receipt%production_amount_cm_day,real128)
  independent128=independent128+sum(real(f%theta,real128)*real(f%dz_cm,real128))*real(f%dt_day,real128)
  if(k==16384.or.k==65536.or.k==262144.or.k==steps)then
   total=sum(state%age_amount)
   if(mode/=2)total=sum(density*f%dz_cm)
   limit=8192d0*epsilon(1d0)*max(1d0,abs(total),abs(prod64))
   write(*,'(a,2(1x,i0),6(1x,es28.19e3))')'ACTUAL_REAL_AGE_ACCUMULATION',mode,k,total,prod64, &
    total-prod64,limit,real(real(total,real128)-prod128,real64),real(prod128-independent128,real64)
  end if
 end do
end do
carry=0d0
call advance_b111_age_tracer_substep(state,f,candidate,receipt,carry(:n-1),after_carry)
if(receipt%status/=B111_AGE_SUBSTEP_INVALID.or.any(candidate%age_amount/=state%age_amount)) &
 error stop 'Invalid optional carry shape changed accepted AGE state'
carry(1)=ieee_value(0d0,ieee_quiet_nan)
call advance_b111_age_tracer_substep(state,f,candidate,receipt,carry,after_carry)
if(receipt%status/=B111_AGE_SUBSTEP_INVALID.or.any(candidate%age_amount/=state%age_amount)) &
 error stop 'Nonfinite optional carry changed accepted AGE state'
carry=1d-30;f%qdra_cm_day(1,1)=1d12
call advance_b111_age_tracer_substep(state,f,candidate,receipt,carry,after_carry)
if(receipt%status/=B111_AGE_SUBSTEP_NEGATIVE.or.any(candidate%age_amount/=state%age_amount).or. &
 any(after_carry/=carry))error stop 'Refused AGE trial changed state or optional carry'
write(*,'(a)')'THREE_REAL_OPTIONAL_CARRY_REFUSALS_WITHOUT_ACCEPTED_STATE_ADVANCE_PASS'
write(*,'(a)')'REAL_AGE_ACCUMULATION_OBSERVER_COMPLETED_NO_DYNAMIC_SWAP_MODEL_PERIOD'
end program
