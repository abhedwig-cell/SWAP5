program forcing_step_driver
 use iso_fortran_env,only:real64
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_b2_forcing_step_controller
 implicit none
 type(b2_forcing_step_controller_t)::c
 real(real64)::dt,nan
 integer::s
 nan=ieee_value(0d0,ieee_quiet_nan)
 call propose_b2_forcing_step(c,3600d0,dt,s)
 if(s==0.or.dt/=0)error stop 'uninitialized controller admitted'
 call begin_b2_forcing_hour(c,0d0,3600d0,3600d0,s)
 if(s/=0)error stop 'original hour rejected'
 call proposal(3600d0,3600d0)
 ! No recording call occurs for a rejected trial, hence no hidden decrease.
 call proposal(3150d0,3150d0)
 call record_b2_accepted_forcing_step(c,450d0,.true.,s)
 if(s/=0)error stop 'accepted reduced duration rejected'
 call proposal(3150d0,450d0)
 call record_b2_accepted_forcing_step(c,225d0,.false.,s)
 if(s/=0)error stop 'unreduced final remainder rejected'
 call proposal(3000d0,450d0)
 call record_b2_accepted_forcing_step(c,112.5d0,.true.,s)
 if(s/=0)error stop 'further actual reduction rejected'
 call proposal(3000d0,112.5d0)
 call proposal(1.25d0,1.25d0)
 call record_b2_accepted_forcing_step(c,1.25d0,.false.,s)
 if(s/=0)error stop 'short clipped final remainder rejected'
 call proposal(3000d0,112.5d0)
 call record_b2_accepted_forcing_step(c,113d0,.true.,s)
 if(s==0)error stop 'growth admitted'
 call record_b2_accepted_forcing_step(c,4d0,.true.,s)
 if(s==0)error stop 'subminimum reduced retry admitted'
 call record_b2_accepted_forcing_step(c,nan,.true.,s)
 if(s==0)error stop 'nonfinite accepted duration admitted'
 call proposal(3000d0,112.5d0)
 call begin_b2_forcing_hour(c,3600d0,3600d0,900d0,s)
 if(s/=0)error stop 'new source hour rejected'
 call proposal(3600d0,900d0)
 call begin_b2_forcing_hour(c,450d0,3600d0,3600d0,s)
 if(s==0)error stop 'mid-hour source admitted'
 call begin_b2_forcing_hour(c,3600d0,1800d0,3600d0,s)
 if(s==0)error stop 'non-hour duration admitted'
 call begin_b2_forcing_hour(c,3600d0,3600d0,4d0,s)
 if(s==0)error stop 'subminimum maxstep admitted'
 call begin_b2_forcing_hour(c,3600d0,3600d0,nan,s)
 if(s==0)error stop 'nonfinite maxstep admitted'
 call proposal(3600d0,900d0)
 call propose_b2_forcing_step(c,0d0,dt,s)
 if(s==0)error stop 'empty remaining hour admitted'
 call propose_b2_forcing_step(c,3601d0,dt,s)
 if(s==0)error stop 'excess remaining hour admitted'
 call propose_b2_forcing_step(c,nan,dt,s)
 if(s==0)error stop 'nonfinite remaining hour admitted'
 if(.not.b2_whole_forcing_hour(0d0).or..not.b2_whole_forcing_hour(3600d0))error stop 'whole-hour cold clock refused'
 if(.not.b2_whole_forcing_hour(86400d0).or..not.b2_whole_forcing_hour(89424000d0))error stop 'daily/full clock refused'
 if(b2_whole_forcing_hour(450d0).or.b2_whole_forcing_hour(nan).or.b2_whole_forcing_hour(-1d0))error stop 'invalid cold/control clock admitted'
 if(.not.b2_whole_forcing_hour(3600d0+5d-8).or.b2_whole_forcing_hour(3600d0+2d-7))error stop 'declared alignment bound changed'
 print '(a)','FORCING_STEP_CONTROLLER_BOUNDS_AND_NO_HIDDEN_STATE_PASS'
contains
 subroutine proposal(remaining,expected)
  real(real64),intent(in)::remaining,expected
  call propose_b2_forcing_step(c,remaining,dt,s)
  if(s/=0.or.dt/=expected)error stop 'controller proposal differs'
 end subroutine
end program
