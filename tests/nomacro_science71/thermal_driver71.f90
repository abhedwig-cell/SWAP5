program thermal_driver71
 use iso_fortran_env,only:real64,real128,int64
 use mod_phase_energy13
 use mod_surface_gas_energy63
 use mod_surface_water_observation71
 use mod_open_water_phase33,only:open_water33_state_t
 implicit none
 integer::n,case,ios,positives=0,late=0,cold=0,stale=0
 write(*,'(a)')'SCIENCE71_ACTUAL_WATER_FULL_THERMAL_SURFACE_V1'
 do
  read(*,*,iostat=ios)n,case
  if(ios<0)exit
  if(ios/=0.or..not.any(n==[2,4]))error stop 'input header'
  block
   type(surface_gas63_parameters_t)::p
   type(surface_gas63_initial_t)::initial
   type(surface_gas63_context_t)::c,cc
   type(surface_gas63_state_t)::s,ss,candidate,cold_candidate
   type(surface_gas63_forcing_t)::f
   type(surface_gas63_interval_t)::interval
   type(surface_gas63_water_t)::water
   type(surface_water71_t)::ps
   type(surface_gas63_numerics_t)::policy,badpolicy
   type(surface_gas63_trial_t)::trial,badtrial,retry
   type(surface_gas63_observation_t)::obs,badobs,readback
   type(open_water33_state_t)::surface
   real(real64)::dt,scaled(7),raw(8),depth(n),theta0(n),theta_native(n),face(n+1),src(n),sink(n),coeff(7),clock
   real(real128)::pool_residual,origins(3),exterior(3)
   real(real64),allocatable::t(:),mass(:),theta(:)
   integer(int64),allocatable::before(:),after(:),accepted(:),cold_words(:),retry_words(:)
   integer(int64)::gen
   integer::j,k,status,u
   logical::ready
   character(64)::identity,soil_id
   read(*,*)dt,scaled,raw
   read(*,*)pool_residual
   read(*,*)depth,theta0,theta_native,face,src,sink,coeff
   identity=repeat('a',64);soil_id=repeat('b',64)
   p%known=.true.;p%owner='EXPLICIT_SYNTHETIC_66_70_THERMAL_MATERIAL'
   p%soil%known=.true.;p%soil%owner=p%owner
   p%surface_conductance=2;p%retention=0;p%seconds_per_time_unit=86400
   p%albedo=.2d0;p%emissivity=.95d0;p%sigma=5.670374419d-8;p%air_contact_W_m2_K=2
   allocate(p%interior_conductance(n-1));p%interior_conductance=1
   allocate(p%soil%material(n))
   do j=1,n
    associate(m=>p%soil%material(j))
     m%soil%known=.true.;m%soil%owner=p%owner
     m%soil%theta_r=coeff(1);m%soil%theta_s=coeff(2);m%soil%alpha=coeff(4)
     m%soil%n=coeff(6);m%soil%m=coeff(7);m%soil%psi0=0
     m%soil%rho=1000;m%soil%dz=depth(j)/100;m%soil%tm=273.15d0;m%soil%g=9.81d0
     m%soil%latent=333580;m%soil%water_cp=4180;m%soil%ice_cp=2100
     m%soil%background_capacity=2e6_real64*depth(j)/100;m%soil%tmin=-20;m%soil%tmax=20
     m%gas_density=1.2d0;m%gas_cp=1005;m%saturated_reference_known=.true.;m%saturated_reference=0
    end associate
   enddo
   p%surface%available=.true.;p%surface%owner=p%owner;p%surface%ice_cp=2100;p%surface%tmin=-20;p%surface%tmax=20
   initial%known=.true.;initial%owner=p%owner;initial%soil%known=.true.;initial%soil%owner=p%owner
   initial%soil%time=0;initial%soil%temperature=[(5d0,j=1,n)]
   initial%soil%theta=theta0;initial%soil%water=10*depth*theta0
   initial%surface%water%liquid=scaled(1)
   if(scaled(1)>0)then
    initial%surface%water%temperature=10;initial%surface%temperature_available=.true.
   endif
   call create_surface_gas63(p,initial,identity,soil_id,c,status)
   if(status/=SG63_OK)error stop 'create'
   call seed_surface_gas63(c,s,status);if(status/=SG63_OK)error stop 'seed'
   call export_surface_gas63(c,s,before,status);if(status/=SG63_OK)error stop 'before'
   ps%ready=.true.;ps%nodes=n;ps%dt_day=dt;ps%regime=1
   ps%pond0_cm=raw(1);ps%pond1_cm=raw(2);ps%qtop_cm_day=raw(3);ps%rain_cm_day=raw(5)
   ps%bare_evaporation_cm_day=raw(6);ps%pond_evaporation_cm_day=raw(7);ps%runoff_cm=raw(8)
   ps%pond0_kg_m2=scaled(1);ps%pond1_kg_m2=scaled(2);ps%rain_kg_m2=scaled(3);ps%infiltration_kg_m2=scaled(4)
   ps%bare_evaporation_kg_m2=scaled(5);ps%pond_evaporation_kg_m2=scaled(6);ps%runoff_kg_m2=scaled(7)
   ps%surface_mass_residual_kg_m2=pool_residual
   interval%ready=.true.;interval%context=identity;interval%generation=1;interval%t0=0;interval%t1=dt
   water%known=.true.;water%liquid_only_known=.true.;water%owner=p%owner
   water%interior_face=face(2:n);water%bottom_face=face(n+1);water%source_in=src;water%source_out=sink
   policy%max_iterations=64;policy%relaxation=.5d0;policy%soil%max_iterations=64
   f%known=.true.;f%owner=p%owner;f%atmosphere_known=.true.;f%rain=scaled(3)
   f%air_temperature=10;f%longwave_down=p%sigma*(10d0+273.15d0)**4*(dt*86400d0)
   f%rain_temperature=10;f%rain_temperature_known=.true.;f%bottom_temperature=5;f%bottom_temperature_known=.true.
   f%bottom_conduction_known=.true.;f%soil_heat=[(0d0,j=1,n)];f%soil_heat_known=[(.true.,j=1,n)]
   f%soil_source_temperature=[(5d0,j=1,n)];f%soil_source_known=[(.true.,j=1,n)]
   f%gas_source_temperature=[(5d0,j=1,n)];f%gas_source_known=[(.true.,j=1,n)]
   badpolicy=policy;badpolicy%max_iterations=1
   call trial_surface_gas71(c,s,interval,water,ps,f,badpolicy,badtrial)
   call inspect_trial_surface_gas63(badtrial,badobs,candidate)
   if(badobs%available.or.badobs%soil_calls<1)then
    write(*,*)'LATE_DIAGNOSTIC',n,case,badobs%status,badobs%soil_calls,badobs%interface_error
    error stop 'late heat refusal absent'
   endif
   call commit_surface_gas63(c,s,badtrial,status);if(status==SG63_OK)error stop 'bad commit'
   call export_surface_gas63(c,s,after,status);if(status/=SG63_OK.or.any(before/=after))error stop 'late mutation'
   call trial_surface_gas71(c,s,interval,water,ps,f,policy,trial)
   call inspect_trial_surface_gas63(trial,obs,candidate)
   if(obs%status/=SG63_OK.or..not.obs%available)then
    write(*,*)'THERMAL_REFUSAL',n,case,obs%status,obs%iterations,obs%soil_calls,obs%interface_error,obs%energy_residual
    write(*,*)'PORT_REFUSAL',obs%surface_port%status,obs%surface_port%energy_residual
    error stop 'thermal positive'
   endif
   call export_surface_gas63(c,s,after,status);if(status/=SG63_OK.or.any(before/=after))error stop 'trial mutation'
   call commit_surface_gas63(c,s,trial,status);if(status/=SG63_OK)error stop 'commit'
   call export_surface_gas63(c,s,accepted,status);if(status/=SG63_OK)error stop 'accepted export'
   call commit_surface_gas63(c,s,trial,status);if(status==SG63_OK)error stop 'stale commit'
   call export_surface_gas63(c,s,after,status);if(status/=SG63_OK.or.any(accepted/=after))error stop 'stale mutation'
   call create_surface_gas63(p,initial,identity,soil_id,cc,status);if(status/=SG63_OK)error stop 'cold context'
   call import_surface_gas63(cc,before,ss,status);if(status/=SG63_OK)error stop 'cold import'
   call trial_surface_gas71(cc,ss,interval,water,ps,f,policy,retry)
   call inspect_trial_surface_gas63(retry,readback,cold_candidate)
   if(.not.readback%available.or.readback%status/=SG63_OK)error stop 'cold trial'
   call commit_surface_gas63(cc,ss,retry,status);if(status/=SG63_OK)error stop 'cold commit'
   call export_surface_gas63(cc,ss,cold_words,status)
   if(status/=SG63_OK.or.any(accepted/=cold_words))error stop 'cold mismatch'
   call import_surface_gas63(c,before,s,status);if(status/=SG63_OK)error stop 'retry import'
   call trial_surface_gas71(c,s,interval,water,ps,f,policy,retry)
   call commit_surface_gas63(c,s,retry,status);if(status/=SG63_OK)error stop 'direct retry commit'
   call export_surface_gas63(c,s,retry_words,status)
   if(status/=SG63_OK.or.any(accepted/=retry_words))error stop 'retry mismatch'
   call inspect_surface_gas63(c,s,ready,gen,clock,surface,t,mass,theta,origins,exterior)
   if(.not.ready.or.gen/=1.or.clock/=dt)error stop 'accepted inspect'
   if(any(abs(real(10*depth,real128)*real(theta_native,real128)-real(mass,real128))>real(PE_MASS_LIMIT,real128)))error stop 'native endpoint'
   write(*,'(a,2(1x,i0))')'CASE',n,case
   call bits('DT',[dt]);call bits('MATERIAL',[coeff(2),1.2d0,1005d0,4180d0])
   call bits('DZ',depth);call bits('THETA0',theta0);call bits('THETA_NATIVE',theta_native)
   call bits('WATER',scaled);call bits('NATIVE_FACE',face)
   call bits('TEMPERATURE',t);call bits('MASS',mass);call bits('THETA',theta)
   call bits('SURFACE',[surface%water%liquid,surface%water%ice,surface%water%temperature,obs%surface_temperature_used])
   call bits('CONTACT',[real(obs%contact,real64)])
   call bits('ATMOSPHERE',[f%shortwave,f%longwave_down,dt*86400d0,p%albedo,p%emissivity,p%sigma, &
    p%air_contact_W_m2_K*dt*86400d0,f%air_temperature])
   call bits('SOIL_CONDUCTION',obs%soil_request%conduction)
   call bits('SOIL_M0',reshape(obs%soil_request%m0,[3*n]));call bits('SOIL_M1',reshape(obs%soil_request%m1,[3*n]))
   call bits('GAS_SOURCE',obs%active_soil%source_in(2,:));call bits('GAS_SINK',obs%active_soil%source_out(2,:))
   write(*,'(a,7(1x,es46.35e4))')'LEDGER',exterior,obs%energy_residual,obs%mass_residual,obs%gas_residual,obs%interface_error
   write(*,'(a,6(1x,i0))')'COST',obs%iterations,obs%soil_calls,obs%phase_calls,obs%surface_scalar_evaluations, &
    badobs%soil_calls,badobs%status
   write(*,'(a,1x,i0)')'NATIVE_WORDS',size(accepted)
   write(*,'(a)',advance='no')'BEFORE'
   do j=1,size(before)
    write(*,'(1x,z16.16)',advance='no')before(j)
   enddo
   write(*,*)
   write(*,'(a)',advance='no')'ACCEPTED'
   do j=1,size(accepted)
    write(*,'(1x,z16.16)',advance='no')accepted(j)
   enddo
   write(*,*)
   positives=positives+1;late=late+1;cold=cold+1;stale=stale+1
  end block
 enddo
 if(positives/=12.or.late/=12.or.cold/=12.or.stale/=12)error stop 'coverage'
 write(*,'(a,4(1x,i0))')'COMPLETE',positives,late,cold,stale
contains
 subroutine bits(label,v)
  character(*),intent(in)::label
  real(real64),intent(in)::v(:)
  integer::j
  write(*,'(a)',advance='no')trim(label)
  do j=1,size(v)
   write(*,'(1x,z16.16)',advance='no')transfer(v(j),0_int64)
  enddo
  write(*,*)
 end subroutine
end program
