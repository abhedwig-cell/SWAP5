program test_shared_surface_trial
 use iso_fortran_env, only: real64,int64
 use mod_fmr_b2_shared_surface_trial
 use mod_fmr_b2_water_trial_binding
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_b110_root_sink_provider
 use mod_rutter_interception_process
 use mod_rutter_source_window_processor
 use mod_interception_source_window_runtime
 use mod_restricted_surface_evaporation
 use mod_root_water_uptake_process
 use mod_soil_water_solver_contract, only: soil_water_physical_state_t,soil_water_parameter_set_t, &
   soil_water_boundary_conditions_t,soil_water_top_boundary_result_t
 use mod_b110_default_mvg_provider
 use mod_b110_surface_evaporation_capacity_provider
 use mod_b2_darcian_surface_capacity_provider
 use mod_surface_evaporation_capacity_contract
 implicit none
 type(b2_surface_forcing_t)::f
 type(b2_surface_result_t),target::wet,dry,night,half,second,retry,soilwet,soildry,htop
 type(b110_dynamic_top_boundary_solver_provider_t)::top
 type(b110_root_sink_provider_t)::roots
 type(soil_water_boundary_conditions_t)::bc
 type(soil_water_top_boundary_result_t)::top_result
 type(rutter_interval_input_t)::ct
 type(rutter_source_state_t)::storage,committed
 type(interception_source_window_t)::window
 type(boesten_evaporation_parameters_t)::bp
 type(boesten_evaporation_state_t)::bs
 type(root_water_uptake_parameters_t)::rp
 type(root_water_uptake_request_t)::rq
 type(soil_water_physical_state_t)::hyd
 type(soil_water_parameter_set_t),target::geom
 type(b110_default_mvg_parameters_t),target::mvg
 type(b110_surface_evaporation_capacity_provider_t)::capacity
 type(b2_darcian_surface_capacity_provider_t)::darcian
 type(surface_evaporation_capacity_result_t)::cap_result
 type(b2_surface_result_t)::darcian_result
 real(real64),parameter::oracle(3)=[1151.6481877874755d0,.5586023056665324d0,.000533307187422504d0]
 real(real64),parameter::test_heads(3)=[-50d0,-3500d0,-100000d0]
 integer::i
 real(real64)::coeff(24,2),dt,heads(2),n,maxenergy=0d0,maxvapour=0d0,maxeq=0d0
 integer::status
 real(real64)::fm,fh,fm0,fh0,he,xc,ze,exact,ueff,wstar,ra_test
 type(b2_surface_forcing_t)::tf
 logical::ok
 dt=1d0/24
 ! Archived Kalmthout forcing, 50m reference, record 15 (common_exchange_inputs.json).
 f%t=16.145919651090473d0;f%q=.008404659783497474d0;f%p=100.12246214576d0
 f%ps=100.711390625d0;f%wind=8.039837525369451d0;f%z=50;f%h=10;f%d=20d0/3
 f%z0m=1.23d0;f%z0h=.123d0;f%blh=1677.90283203125d0
 ! Strict and opt-in modes exactly coincide inside the old domain.
 tf=f
 call b2_transfer_integrals(tf,-.4d0,fm0,fh0,ok)
 call require(ok,'strict transfer')
 tf%finite_depth_exchange=.true.
 call b2_transfer_integrals(tf,-.4d0,fm,fh,ok)
 call require(ok.and.fm==fm0.and.fh==fh0,'opt in preserves strict domain')
 tf%blh=100
 call b2_transfer_integrals(tf,0d0,fm,fh,ok)
 he=tf%blh-tf%d;ze=tf%z-tf%d;xc=.1d0*tf%blh-tf%d
 exact=(he-xc)**2*(log((ze/(he-ze))/(xc/(he-xc)))/he**2+ &
       (1/(he-ze)-1/(he-xc))/he)-log(ze/xc)
 call require(ok.and.abs(fm-log(ze/tf%z0m)-exact)<2d-6.and. &
     abs(fh-log(ze/tf%z0h)-exact)<2d-6,'finite depth neutral integral versus analytic')
 tf%finite_depth_exchange=.false.
 call require(.not.b2_reference_admitted(tf),'default rejects shallow domain')
 tf%finite_depth_exchange=.true.;tf%blh=50
 call require(.not.b2_reference_admitted(tf),'reject reference at inversion')
 tf%blh=500
 call b2_transfer_integrals(tf,.4d0,fm0,fh0,ok)
 call require(ok,'exact matching height')
 tf%blh=499.999d0
 call b2_transfer_integrals(tf,.4d0,fm,fh,ok)
 call require(ok.and.abs(fm-fm0)<1d-9.and.abs(fh-fh0)<1d-9,'continuous matching')
 call b2_effective_wind(1.5d0,400d0,290d0,289d0,3d0,5d0,ueff,wstar)
 call require(ueff==1.5d0.and.wstar==0,'no gustiness for nonpositive buoyancy')
 call b2_effective_wind(1.5d0,400d0,290d0,293d0,3d0,5d0,ueff,wstar)
 ra_test=3d0*5d0/(.4d0**2*ueff)
 call require(ueff>1.5d0.and.abs(ueff**2-1.5d0**2-wstar**2)<1d-11,'effective wind closure')
 call require(abs(wstar**3-400d0*9.81d0*3d0/(290d0*ra_test))<1d-11,'virtual buoyancy closure')
 print *, 'PASS free convection positive solution and stable zero increment'
 print *, 'PASS finite-depth transfer analytic neutral, boundary continuity, strict gate and inversion rejection'
 f%sw=545.4949305555556d0;f%lw=341.89736111111114d0;f%soil_t=16.246728515625023d0
 f%fs=1-exp(-.4875d0*4);f%fl=1-exp(-.5d0*4)
 f%rb=25d0/.53256735d0;f%rf=150;f%rstom=150d0/(4d0/(.3d0*4+1.2d0));f%soil_conductance=.75d0/.105d0
 ct%wetness_law=RUTTER_WETNESS_LINEAR_STORAGE;ct%vegetation_cover_fraction=.53256735d0
 ct%canopy_storage_capacity_cm=.06d0
 bp%cofred=.54d0
 ! Lemvig archived first soil layer MvG, synthetic two-node trial profile.
 ! Reuse existing native constitutive and surface capacity providers.
 n=1.413961042854d0
 coeff=0;coeff(1,:)=.09170329203244d0;coeff(2,:)=.5318748975754d0
 coeff(3,:)=179.9205670205d0;coeff(4,:)=.01245727956259d0
 coeff(5,:)=.5d0;coeff(6,:)=n;coeff(7,:)=1-1/n
 call initialize_b110_default_mvg_parameters(mvg,coeff)
 geom%active_nodes=2;geom%dz=[1d0,99d0];geom%node_distance=[.5d0,50d0]
 call bind_b110_surface_evaporation_capacity_provider(capacity,geom,mvg,1,.false.,.false.,ok)
 call require(ok,'capacity provider binding')
 hyd%active_nodes=2;hyd%pressure_head=[-50d0,-50d0];hyd%water_content=[.4d0,.4d0]
 rp%active_nodes=2;rp%hlim3l=-800;rp%hlim3h=-200;rp%hlim4=-8000;rp%adcrl=.1d0;rp%adcrh=.5d0
 rq%rooted_nodes=2;rq%cumulative_root_fraction=[0d0,.0199d0,1d0]
 call initialize_interception_window(1_int64,0d0,dt,.29d0,window,status)
 call require(status==0,'source window')
 call initialize_rutter_source_state(window,0d0,storage,status)
 call require(status==0,'source state')
 call solve_b2_surface_trial(f,window,storage,dt,ct,bp,bs,hyd,capacity,rp,rq,wet)
 call inspect(wet,'wet')
 hyd%pressure_head=[-3500d0,-3500d0]
 call solve_b2_surface_trial(f,window,storage,dt,ct,bp,bs,hyd,capacity,rp,rq,dry)
 call inspect(dry,'dry')
 call require(dry%transpiration_actual<wet%transpiration_actual,'stress uptake reduction')
 call require(dry%dry_t>wet%dry_t,'dry canopy warms with stress')
 call require(dry%h_up>wet%h_up,'sensible heat rises')
 call require(abs(storage%canopy_storage())<1d-12.and.abs(storage%accepted_until())<1d-12,'no commit in trial')
 call require(abs(bs%spev)<1d-12,'immutable Boesten memory')
 bs%spev=5d0;bs%saev=.54d0*sqrt(5d0)
 call solve_b2_surface_trial(f,window,storage,dt/2,ct,bp,bs,hyd,capacity,rp,rq,half)
 call inspect(half,'half')
 call accept_rutter_source_trial(window,storage,half%canopy_trial,committed,status)
 call require(status==0,'commit half canopy')
 ! Independent changing atmospheric demand within same immutable rain source.
 f%sw=f%sw*.75d0
 call solve_b2_surface_trial(f,window,committed,dt,ct,bp,half%boesten%candidate_state,hyd,capacity,rp,rq,second)
 call inspect(second,'second')
 call solve_b2_surface_trial(f,window,committed,dt,ct,bp,half%boesten%candidate_state,hyd,capacity,rp,rq,retry)
 call inspect(retry,'retry')
 call require(abs(retry%soil_actual-second%soil_actual)<1d-12,'deterministic retry')
 call require(abs(committed%accepted_until()-dt/2)<1d-12,'candidate not published')
 ! Isolate empirical soil memory at identical no-rain, unstressed hydraulic state.
 f%sw=545.4949305555556d0
 call initialize_interception_window(3_int64,0d0,dt,0d0,window,status)
 call initialize_rutter_source_state(window,0d0,storage,status)
 hyd%pressure_head=[-50d0,-50d0]
 bs=boesten_evaporation_state_t()
 call solve_b2_surface_trial(f,window,storage,dt,ct,bp,bs,hyd,capacity,rp,rq,soilwet)
 call inspect(soilwet,'soilwet')
 bs%spev=5d0;bs%saev=.54d0*sqrt(5d0)
 call solve_b2_surface_trial(f,window,storage,dt,ct,bp,bs,hyd,capacity,rp,rq,soildry)
 call inspect(soildry,'soildry')
 call require(soildry%soil_actual<soilwet%soil_actual,'Boesten reduction')
 call require(soildry%soil_t>soilwet%soil_t,'soil warming')
 call bind_b2_water_trial(soildry,geom,mvg,1,hyd,dt,1d0,0d0,1d0,top,roots,ok)
 call require(ok,'bind energy candidate to native top and root providers')
 call check_b2_water_trial(soildry,top,roots,hyd,bc,1d-10,ok,top_result)
 call require(ok,'native water interface reconciliation')
 print '(a,es15.7)','native dynamic-top actual evaporation=',top_result%bare_soil_evaporation
 hyd%pressure_head=[-100000d0,-50d0]
 call check_b2_water_trial(soildry,top,roots,hyd,bc,1d-10,ok,top_result)
 call require(.not.ok,'reject changed hydraulic capacity before publication')
 hyd%pressure_head=[-100000d0,-50d0]
 call solve_b2_surface_trial(f,window,storage,dt,ct,bp,bs,hyd,capacity,rp,rq,htop)
 call inspect(htop,'hydraulic dry top')
 call require(htop%soil_actual<=htop%soil_hydraulic+1d-12,'dry top hydraulic capacity')
 call bind_b2_darcian_surface_capacity_provider(darcian,geom,mvg,-275000d0,.true.,.false.,ok)
 call require(.not.ok,'reject frost Darcian')
 call bind_b2_darcian_surface_capacity_provider(darcian,geom,mvg,-275000d0,.false.,.false.,ok)
 call require(ok,'bind opt-in Darcian')
 do i=1,3
   hyd%pressure_head(1)=test_heads(i)
   call darcian%evaluate(hyd,cap_result)
   call require(cap_result%status==SURFACE_EVAP_CAPACITY_AVAILABLE,'Darcian capacity')
   print '(a,f12.1,2(1x,es15.7))','Darcian h=',test_heads(i),cap_result%evaporation_capacity,oracle(i)
   call require(abs(cap_result%evaporation_capacity/oracle(i)-1d0)<1d-8,'Darcian independent oracle')
 end do
 call solve_b2_surface_trial(f,window,storage,dt,ct,bp,bs,hyd,darcian,rp,rq,darcian_result)
 call inspect(darcian_result,'Darcian dry top')
 call require(darcian_result%soil_actual<htop%soil_actual,'Darcian binding dry top')
 call require(abs(darcian_result%soil_actual-oracle(3))<1d-10,'actual E matches native Darcian capacity')
 hyd%pressure_head(1)=-275000d0+.5d0
 call darcian%evaluate(hyd,cap_result)
 call require(cap_result%status==SURFACE_EVAP_CAPACITY_AVAILABLE.and.cap_result%evaporation_capacity==0d0,'hydrostatic')

 ! Archived low-radiation case, Kalmthout record 4; same synthetic soil setup.
 f%t=12.616871630923958d0;f%q=.007470545333362738d0;f%p=100.21084894984648d0
 f%ps=100.8086328125d0;f%wind=5.125671711176524d0;f%blh=507.07080078125d0
 f%sw=1.9622916666666668d0;f%lw=343.4998611111111d0;f%soil_t=14.48462829589846d0
 hyd%pressure_head=[-50d0,-50d0]
 bs=boesten_evaporation_state_t()
 call initialize_interception_window(2_int64,0d0,dt,.09d0,window,status)
 call initialize_rutter_source_state(window,.010842003285534368d0,storage,status)
 call solve_b2_surface_trial(f,window,storage,dt,ct,bp,bs,hyd,capacity,rp,rq,night)
 print '(a,i0)','Low-radiation status=',night%status
 call inspect(night,'night')
 call require(night%le_up>night%rn.and.night%h_up<0.and.night%ground_heat<0,'downward heat supports evaporation')
 ! Unsupported forcing is never silently accepted.
 f%soil_t=-1
 call solve_b2_surface_trial(f,window,storage,dt,ct,bp,bs,hyd,capacity,rp,rq,night)
 call require(night%status==B2_SHARED_UNSUPPORTED,'frost fail closed')
 print '(a,3(1x,es15.7))','max energy W/m2; vapour kg/m2/s; scaled equation residual:',maxenergy,maxvapour,maxeq
 print '(a)','PASS B2 shared trial with native process providers'
contains
 subroutine require(okay,msg)
 logical,intent(in)::okay
 character(*),intent(in)::msg
 if(.not.okay)then
  print *,msg
  error stop 1
 end if
 end subroutine
 subroutine inspect(r,name)
 type(b2_surface_result_t),intent(in)::r
 character(*),intent(in)::name
 print '(a,1x,i0,12(1x,es15.7))',name,r%status,r%rn,r%le_up,r%h_up,r%ground_heat,r%wet_t,r%dry_t,r%soil_t,r%node_t, &
     r%interception_actual,r%soil_actual,r%transpiration_actual,r%soil_hydraulic
 call require(r%status==B2_SHARED_OK,'shared trial '//name)
 maxenergy=max(maxenergy,abs(r%energy_residual));maxvapour=max(maxvapour,abs(r%vapour_residual))
 maxeq=max(maxeq,r%max_equation_residual)
 call require(abs(r%energy_residual)<5d-5,'energy closure')
 call require(abs(r%vapour_residual)<1d-10,'vapour closure')
 call require(abs(sum(r%root%root_extraction_sink)-r%transpiration_actual)<1d-12,'root ledger')
 call require(r%soil_actual<=min(r%soil_hydraulic,r%soil_empirical)+1d-12,'soil limits')
 end subroutine
end program
