program mean7_age61_carry_refusal_controls
use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
use mod_solute_compartment_state,only:solute_compartment_state_t
use mod_b111_age_tracer_substep
implicit none
integer,parameter::n=34
type(solute_compartment_state_t)::state,candidate
type(b111_age_tracer_substep_forcing_t)::f
type(b111_age_tracer_substep_receipt_t)::receipt
real(8)::carry(n),after_carry(n)
state%age_amount=spread(.1d0,1,n);state%sorbed_matrix_mass=spread(0d0,1,n)
f%dt_day=1d-6;f%theta=spread(.4d0,1,n);f%theta_previous=f%theta
f%production_theta_mean=f%theta;f%dz_cm=spread(1d0,1,n)
f%q_face_up_cm_day=spread(0d0,1,n+1);f%root_sink_cm_day=spread(0d0,1,n)
allocate(f%qdra_cm_day(1,n));f%qdra_cm_day=0d0
f%face_left_weight=spread(.5d0,1,n-1);f%face_right_weight=f%face_left_weight
f%face_distance_cm=spread(1d0,1,n-1);f%theta_sat_left=spread(.5d0,1,n-1)
f%dispersivity_cm=spread(0d0,1,n-1)
f%accepted_surface_age_available=.true.;f%evaporative_top_retains_age=.true.
carry=0d0
call advance_b111_age_tracer_substep(state,f,candidate,receipt,carry(:n-1),after_carry)
if(receipt%status/=B111_AGE_SUBSTEP_INVALID.or.any(candidate%age_amount/=state%age_amount)) &
 error stop 'Invalid carry shape changed state'
write(*,'(a)')'REAL_CARRY_SHAPE_REFUSAL_PASS'
carry(1)=ieee_value(0d0,ieee_quiet_nan)
call advance_b111_age_tracer_substep(state,f,candidate,receipt,carry,after_carry)
if(receipt%status/=B111_AGE_SUBSTEP_INVALID.or.any(candidate%age_amount/=state%age_amount)) &
 error stop 'Nonfinite carry changed state'
write(*,'(a)')'REAL_NONFINITE_CARRY_REFUSAL_PASS'
! Stay inside the actual provider's |qdra|<=1e6 input domain.
carry=1d-30;f%qdra_cm_day(1,1)=1d6
call advance_b111_age_tracer_substep(state,f,candidate,receipt,carry,after_carry)
if(receipt%status/=B111_AGE_SUBSTEP_NEGATIVE.or.any(candidate%age_amount/=state%age_amount).or. &
 any(after_carry/=carry))error stop 'Rejected candidate changed state or carry'
write(*,'(a)')'REAL_NEGATIVE_TRIAL_STATE_AND_CARRY_UNCHANGED_PASS'
f%qdra_cm_day=0d0
call advance_b111_age_tracer_substep(state,f,candidate,receipt,carry,after_carry)
if(receipt%status/=B111_AGE_SUBSTEP_OK.or.any(candidate%age_amount<=state%age_amount)) &
 error stop 'Genuine compensated AGE trial refused'
if(any(state%age_amount/=.1d0).or.any(carry/=1d-30))error stop 'Genuine trial changed committed input'
write(*,'(a)')'REAL_GENUINE_CARRY_CONTROL_PASS_NO_DYNAMIC_MODEL_PERIOD'
end program
