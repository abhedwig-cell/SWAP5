program pg62_prepared_driver
 use iso_fortran_env,only:real64,real128
 use mod_profile_gas_soil_energy62
 use mod_phase_energy13
 use mod_soil_phase_inventory_binding56
 implicit none
 type(profile_gas62_parameters_t)::p
 type(profile_gas62_initial_t)::initial
 type(profile_gas62_context_t)::c,changed
 type(profile_gas62_state_t)::s,changed_s
 type(profile_gas62_forcing_t)::f,g
 type(profile_gas62_prepared_t)::prepared,empty
 type(profile_gas62_prepared_prior_t)::prior,absent_prior
 type(phase_energy13_request_t)::q,qp,qcell,qpcell
 type(phase_energy13_result_t)::l,lp,lc,lpc
 type(soil_phase_binding56_result_t)::b,bp
 real(real128),allocatable::r(:),rp(:)
 real(real128)::rc,rpc
 real(real64)::t(2),previous(2),start,elapsed(2)
 integer::k,kp,i,j,mode,rep
 character(64),parameter::identity=repeat('a',64)
 p%known=.true.;p%owner='PREPARED_CONTRACT';allocate(p%material(2))
 do i=1,2
  associate(m=>p%material(i),soil=>p%material(i)%soil)
   soil%known=.true.;soil%owner='NATIVE_SF57';soil%theta_r=.05d0;soil%theta_s=.45d0
   soil%alpha=2;soil%n=1.6d0;soil%m=1-1/soil%n;soil%rho=1000;soil%dz=.1d0
   soil%tm=273.15d0;soil%g=9.81d0;soil%latent=333580;soil%water_cp=4180;soil%ice_cp=2100
   soil%background_capacity=150000;soil%tmin=-20;soil%tmax=20
   m%gas_density=1.2d0;m%gas_cp=1005;m%saturated_reference_known=.true.
  end associate
 enddo
 initial%known=.true.;initial%owner='ACTUAL_INITIAL';initial%temperature=[2d0,-1d0]
 initial%theta=[.3d0,.32d0];initial%water=100*initial%theta
 call create_profile_gas62(p,initial,identity,c,k);call good(k)
 call seed_profile_gas62(c,s,k);call good(k)
 call prepare_profile_gas62_prior(c,s,prior,k);call good(k)
 f%known=.true.;f%conductance_known=.true.;f%owner='ACTUAL_FORCING';f%context=identity;f%generation=1
 f%t1=60;f%water0=initial%water;f%water1=f%water0;f%theta0=initial%theta;f%theta1=f%theta0
 allocate(f%face(2,3),f%source_in(2,2),f%source_out(2,2),f%source_t(2,2),f%source_known(2,2))
 f%face=0;f%source_in=0;f%source_out=0;f%source_t=0;f%source_known=.true.
 f%conductance=[0d0];f%heat=[0d0,0d0];f%heat_known=[.true.,.true.];f%boundary_heat_known=.true.
 do mode=1,3
  select case(mode)
  case(1);t=[5d0,3d0]
  case(2);t=[-2d0,-3d0]
  case(3);t=[-.01d0,.01d0]
  end select
  ! Native E13 supplies the exact heat needed for this explicit candidate;
  ! no freezing/caloric equation is duplicated by the test.
  f%heat=0
  call evaluate_profile_gas62_temperature_trial(c,s,f,t,q,l,b,r,k);call good(k)
  f%heat=l%u1-l%u0
  call prepare_profile_gas62_temperature_trial(c,s,f,prepared,k);call good(k)
  call parity()
  ! Reuse only the immutable native SF0/m0; all changed forcing and SF1 remain
  ! freshly evaluated. Exact native caloric, binding and residual parity.
  call prepare_profile_gas62_temperature_trial(c,s,f,prepared,k,prior=prior);call good(k)
  call parity()
  g=f
  f%theta1(1)=f%theta1(1)+1d-7;f%water1(1)=100*f%theta1(1)
  f%source_in(1,1)=f%water1(1)-f%water0(1)
  call prepare_profile_gas62_temperature_trial(c,s,f,prepared,k,prior=prior);call good(k)
  call evaluate_profile_gas62_temperature_trial(c,s,f,t,q,l,b,r,k)
  call evaluate_prepared_profile_gas62_temperature_trial(prepared,t,qp,lp,bp,rp,kp)
  ! Native PG62's closed pore-gas fixture cannot admit changed gas inventory.
  ! Rebuilding SF1 must preserve that native caloric refusal, not reuse SF0.
  if(k/=PG62_CALORIC.or.kp/=k.or.any(q%m1/=qp%m1).or.any(q%m0/=qp%m0)) &
   error stop 'changed theta1 native refusal parity'
  f=g
  call prepare_profile_gas62_temperature_trial(c,s,f,prepared,k,prior=prior);call good(k)
  call parity()
  if(.not.l%admissible.or..not.b%admissible)error stop 'native balanced candidate missing binding'
  do j=1,2
   call evaluate_profile_gas62_cell_trial(c,s,f,j,t,qcell,lc,rc,k);call good(k)
   call evaluate_profile_gas62_cell_trial(c,s,f,j,t,qpcell,lpc,rpc,k,prepared=prepared);call good(k)
   if(rc/=rpc.or.any(qcell%m1/=qpcell%m1).or.any(lc%u1/=lpc%u1))error stop 'cell mismatch'
   call evaluate_prepared_profile_gas62_cell_trial(prepared,j,t,qpcell,lpc,rpc,k);call good(k)
   if(rc/=rpc.or.any(qcell%m1/=qpcell%m1).or.any(lc%u1/=lpc%u1))error stop 'owned cell mismatch'
  enddo
  call evaluate_profile_gas62_temperature_trial(c,s,f,t,qp,lp,bp,rp,k,prepared=empty)
  call refused(k)
  call evaluate_prepared_profile_gas62_temperature_trial(empty,t,qp,lp,bp,rp,k)
  call refused(k)
  g=f;g%known=.false.
  call prepare_profile_gas62_temperature_trial(c,s,g,empty,k)
  if(k==PG62_OK)error stop 'invalid request prepared'
  call evaluate_profile_gas62_temperature_trial(c,s,f,t,qp,lp,bp,rp,k,prepared=empty)
  call refused(k)
  call prepare_profile_gas62_temperature_trial(c,s,f,empty,k,prior=absent_prior)
  if(k==PG62_OK)error stop 'unprepared prior accepted'
  call evaluate_prepared_profile_gas62_temperature_trial(empty,t,qp,lp,bp,rp,k)
  call refused(k)
  ! A prior cache does not make forcing theta0/water0 mutable.
  g=f;g%theta0(1)=g%theta0(1)+1d-7
  call prior_rejected(c,s,g,prior)
  g=f;g%water0(1)=g%water0(1)+1d-5
  call prior_rejected(c,s,g,prior)
  g=f;g%theta1(1)=g%theta1(1)+1d-7;call stale_force()
  g=f;g%theta1(1)=g%theta1(1)+1d-7;g%water1(1)=g%water1(1)+1d-5
  g%source_in(1,1)=1d-5;call stale_force()
  g=f;g%theta0(1)=g%theta0(1)+1d-7;call stale_force()
  g=f;g%boundary_contact_t(1)=1;call stale_force()
  g=f;g%heat(1)=g%heat(1)+1;call stale_force()
  g=f;g%source_t(1,1)=1;call stale_force()
  g=f;g%owner='OTHER_OWNER';call stale_force()
  p%material(1)%soil%alpha=2.1d0
  call create_profile_gas62(p,initial,identity,changed,k);call good(k)
  call seed_profile_gas62(changed,changed_s,k);call good(k)
  call prior_rejected(changed,changed_s,f,prior)
  call evaluate_profile_gas62_temperature_trial(changed,changed_s,f,t,qp,lp,bp,rp,k,prepared=prepared)
  call refused(k);p%material(1)%soil%alpha=2
  previous=initial%temperature;initial%temperature(1)=initial%temperature(1)+.1d0
  call create_profile_gas62(p,initial,identity,changed,k);call good(k)
  call seed_profile_gas62(changed,changed_s,k);call good(k)
  call prior_rejected(changed,changed_s,f,prior)
  call evaluate_profile_gas62_temperature_trial(changed,changed_s,f,t,qp,lp,bp,rp,k,prepared=prepared)
  call refused(k);initial%temperature=previous
  initial%theta(1)=initial%theta(1)+1d-7;initial%water=100*initial%theta
  call create_profile_gas62(p,initial,identity,changed,k);call good(k)
  call seed_profile_gas62(changed,changed_s,k);call good(k)
  g=f;g%theta0=initial%theta;g%theta1=initial%theta;g%water0=initial%water;g%water1=initial%water
  call prior_rejected(changed,changed_s,g,prior)
  call evaluate_profile_gas62_temperature_trial(changed,changed_s,g,t,qp,lp,bp,rp,k,prepared=prepared)
  call refused(k)
  call evaluate_prepared_profile_gas62_temperature_trial(prepared,t,qp,lp,bp,rp,k);call good(k)
  if(any(rp/=r).or.any(qp%m0/=q%m0))error stop 'owned request aliased external mutation'
  initial%theta(1)=.3d0;initial%water=100*initial%theta
  call create_profile_gas62(p,initial,repeat('b',64),changed,k);call good(k)
  call seed_profile_gas62(changed,changed_s,k);call good(k)
  g=f;g%context=repeat('b',64)
  call prior_rejected(changed,changed_s,g,prior)
  call evaluate_profile_gas62_temperature_trial(changed,changed_s,g,t,qp,lp,bp,rp,k,prepared=prepared)
  call refused(k)
  p%extended_phase_domain=.true.
  call create_profile_gas62(p,initial,identity,changed,k);call good(k)
  call seed_profile_gas62(changed,changed_s,k);call good(k)
  call prior_rejected(changed,changed_s,f,prior)
  p%extended_phase_domain=.false.
  call parity() ! Rejected trials cannot mutate a valid preparation.
 enddo
 do mode=1,2
  call cpu_time(start)
  do rep=1,100
   if(mode==1)then
    call evaluate_profile_gas62_temperature_trial(c,s,f,t,q,l,b,r,k)
   else
    call evaluate_prepared_profile_gas62_temperature_trial(prepared,t,q,l,b,r,k)
   endif
   call good(k)
  enddo
  call cpu_time(elapsed(mode));elapsed(mode)=elapsed(mode)-start
 enddo
 print '(a)','B2_NATIVE_PREPARED_PG62_PARITY_STALE=PASS'
 print '(a,2es24.15)','CPU_REFERENCE_PREPARED ',elapsed
contains
 subroutine good(status)
  integer,intent(in)::status
  if(status/=PG62_OK)then
   print *,status;error stop 'native PG62 status'
  endif
 end subroutine
 subroutine prior_rejected(cx,sx,fx,px)
  type(profile_gas62_context_t),intent(in)::cx
  type(profile_gas62_state_t),intent(in)::sx
  type(profile_gas62_forcing_t),intent(in)::fx
  type(profile_gas62_prepared_prior_t),intent(in)::px
  call prepare_profile_gas62_temperature_trial(cx,sx,fx,empty,k,prior=px)
  if(k==PG62_OK)error stop 'stale prior prepared'
  call evaluate_prepared_profile_gas62_temperature_trial(empty,t,qp,lp,bp,rp,k)
  call refused(k)
 end subroutine
 subroutine refused(status)
  integer,intent(in)::status
  if(status==PG62_OK.or.lp%evaluated.or.allocated(rp))error stop 'stale preparation produced ledger'
 end subroutine
 subroutine stale_force()
  call evaluate_profile_gas62_temperature_trial(c,s,g,t,qp,lp,bp,rp,k,prepared=prepared)
  call refused(k)
 end subroutine
 subroutine parity()
  call evaluate_profile_gas62_temperature_trial(c,s,f,t,q,l,b,r,k);call good(k)
  call evaluate_profile_gas62_temperature_trial(c,s,f,t,qp,lp,bp,rp,kp,prepared=prepared);call good(kp)
  if(any(r/=rp).or.any(q%m0/=qp%m0).or.any(q%m1/=qp%m1).or.any(q%transfer/=qp%transfer))error stop 'partition parity'
  if(any(q%face/=qp%face).or.any(q%conduction/=qp%conduction).or.any(q%heat/=qp%heat).or. &
   any(q%cp/=qp%cp).or.any(q%href/=qp%href))error stop 'caloric request parity'
  if(any(l%u0/=lp%u0).or.any(l%u1/=lp%u1).or.any(l%net_energy/=lp%net_energy).or. &
   any(l%energy_residual/=lp%energy_residual).or.any(l%mass_residual/=lp%mass_residual))error stop 'ledger parity'
  if(b%admissible.neqv.bp%admissible)error stop 'binding parity'
  if(l%energy_column/=lp%energy_column.or.l%water_column/=lp%water_column.or. &
   l%dry_gas_column/=lp%dry_gas_column)error stop 'whole ledger parity'
  if(b%admissible)then
   if(any(b%binding0/=bp%binding0).or.any(b%binding1/=bp%binding1).or. &
    any(b%hydraulic_balance/=bp%hydraulic_balance))error stop 'native inventory parity'
  endif
  call evaluate_prepared_profile_gas62_temperature_trial(prepared,t,qp,lp,bp,rp,kp);call good(kp)
  if(any(r/=rp).or.any(q%m0/=qp%m0).or.any(q%m1/=qp%m1).or.any(q%transfer/=qp%transfer)) &
   error stop 'immutable prepared partition parity'
  if(any(l%u1/=lp%u1).or.any(l%net_energy/=lp%net_energy).or. &
   any(l%energy_residual/=lp%energy_residual).or.(b%admissible.neqv.bp%admissible))error stop 'immutable ledger/binding parity'
 end subroutine
end program
