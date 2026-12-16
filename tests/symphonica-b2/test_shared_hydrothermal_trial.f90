! Actual native HeadCalc with the upstream F-SI04 context harness, explicit providers.
program test_shared_hydrothermal_trial
 use iso_fortran_env,only:real64,int64
 use MOD_grid,only:numnod,z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_b110_root_sink_provider
 use mod_b110_dynamic_top_boundary_solver_adapter
 use mod_b2_darcian_surface_capacity_provider
 use mod_reference_richards_state_binding,only:FSI_TOP_MODE_DYNAMIC_PROVIDER
 use mod_reference_richards_legacy_binding
 use mod_fmr_b2_shared_surface_trial
 use mod_fmr_b2_water_trial_binding
 use mod_fmr_b2_coupled_water_trial
 use mod_rutter_interception_process
 use mod_rutter_source_window_processor
 use mod_interception_source_window_runtime
 use mod_restricted_surface_evaporation
 use mod_root_water_uptake_process
 use mod_fmr_b2_hydrothermal_trial
 use mod_process_hydraulic_view
 use mod_restricted_soil_temperature
 implicit none
 type(soil_water_parameter_set_t),target::geom
 type(b110_default_mvg_parameters_t),target::mvg
 type(b110_default_mvg_provider_t),target::constitutive
 type(b110_source_sink_provider_t),target::source
 type(b110_root_sink_provider_t),target::roots
 type(b110_dynamic_top_boundary_solver_provider_t),target::top
 type(b2_darcian_surface_capacity_provider_t)::capacity
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::workspace
 type(soil_water_solve_request_t)::request
 type(soil_water_solve_result_t)::water
 type(soil_water_physical_state_t)::guess
 type(soil_water_top_boundary_result_t)::top_result
 type(b2_surface_forcing_t)::f
 type(b2_surface_result_t),target::surface
 type(b2_surface_result_t)::check
 type(b2_coupled_water_result_t)::coupled
 type(rutter_interval_input_t)::ct
 type(rutter_source_state_t)::canopy
 type(interception_source_window_t)::window
 type(boesten_evaporation_parameters_t)::bp
 type(boesten_evaporation_state_t)::bs
 type(root_water_uptake_parameters_t)::rp
 type(root_water_uptake_request_t)::rq
 real(real64),target::drain(1,numnod),irrigation(numnod),none(numnod)
 real(real64)::coeff(24,numnod),kk(numnod),cc(numnod),dd(numnod),dt,n,head0(numnod),ledger,canopy_ledger,flux_error
 integer::i,j,status,case
 logical::ok
 type(soil_temperature_parameters_t)::hp
 type(soil_temperature_numerical_config_t)::hn
 type(soil_temperature_forcing_t)::hf
 type(soil_temperature_state_t)::hs
 type(soil_temperature_workspace_t)::hw
 type(b2_hydrothermal_candidate_t)::candidate
 type(b2_hydrothermal_diagnostics_t)::diag
 type(soil_temperature_state_t)::legacy_heat,advective_heat
 type(soil_temperature_result_t)::legacy_result
 type(soil_temperature_diagnostics_t)::legacy_diag
 type(b2_advective_heat_result_t)::advective_result
 type(process_hydraulic_view_t)::view
 real(real64),allocatable::tlegacy(:)
 integer(int64)::revision
 real(real64)::sat(numnod),fq(numnod),fc(numnod),fo(numnod),theta0(numnod),temp0(numnod),cs0(numnod),cs1(numnod),stock
 real(real64),allocatable::t1(:)
 real(real64)::canopy_heat,old_canopy_heat,initial_storage,rain,endpoint,wet_albedo_control,reflected_control,total_water,energy_check
 real(real64)::cpnet,soil_heat_old,soil_heat_new
 type(b2_surface_forcing_t)::day_forcing
 dt=1d0/96
 f%t=16.145919651090473d0;f%q=.008404659783497474d0;f%p=100.12246214576d0
 f%ps=100.711390625d0;f%wind=8.039837525369451d0;f%z=50;f%h=10;f%d=20d0/3
 f%z0m=1.23d0;f%z0h=.123d0;f%blh=1677.90283203125d0
 f%sw=545.4949305555556d0;f%lw=341.89736111111114d0;f%soil_t=16.246728515625023d0
 f%fs=1-exp(-.4875d0*4);f%fl=1-exp(-.5d0*4);f%rb=25d0/.53256735d0;f%rf=150
 f%rstom=150d0/(4d0/(.3d0*4+1.2d0));f%soil_conductance=.75d0/.105d0
 ct%wetness_law=RUTTER_WETNESS_LINEAR_STORAGE;ct%vegetation_cover_fraction=.53256735d0
 ct%canopy_storage_capacity_cm=.06d0
 bp%cofred=.54d0
 n=1.413961042854d0
 coeff=0;coeff(1,:)=.09170329203244d0;coeff(2,:)=.5318748975754d0
 coeff(3,:)=179.9205670205d0;coeff(4,:)=.01245727956259d0
 coeff(5,:)=.5d0;coeff(6,:)=n;coeff(7,:)=1-1/n
 call initialize_b110_default_mvg_parameters(mvg,coeff)
 geom%parameter_set_id=91002_int64;geom%active_nodes=numnod;geom%z=z;geom%dz=dz;geom%node_distance=disnod(1:numnod)
 call bind_b2_darcian_surface_capacity_provider(capacity,geom,mvg,-275000d0,.false.,.false.,ok)
 call require(ok,'Darcian binding')
 call bind_b110_default_mvg_provider(constitutive,mvg,dt)
 drain=0;irrigation=0;none=0
 call bind_b110_source_sink_provider(source,drain,irrigation,none)
 rp%active_nodes=numnod;rp%hlim3l=-800;rp%hlim3h=-200;rp%hlim4=-8000;rp%adcrl=.1d0;rp%adcrh=.5d0
 rq%rooted_nodes=numnod
 allocate(rq%cumulative_root_fraction(numnod+1))
 do i=0,numnod
   rq%cumulative_root_fraction(i+1)=real(i,real64)/numnod
 end do
 request%parameters=>geom;request%base_state%active_nodes=numnod
 allocate(request%base_state%pressure_head(numnod),request%base_state%water_content(numnod))
 request%base_state%ponding_depth=0;request%base_state%groundwater_level=-2
 request%step_duration=dt
 request%boundary%top_mode=FSI_TOP_MODE_DYNAMIC_PROVIDER;request%boundary%bottom_mode=2
 request%boundary%bottom_flux=0
 request%numerical%max_iterations=30;request%numerical%max_backtracking=16
 request%numerical%consistent_provider_conductivity=.true.;request%numerical%conductivity_implicit_mode=0;request%numerical%conductivity_mean_method=1
 request%numerical%min_step_duration=1d-9
 request%numerical%compartment_balance_tolerance=1d-9;request%numerical%total_balance_tolerance=1d-9
 request%numerical%head_abs_tolerance=1d-6;request%numerical%head_rel_tolerance=1d-8;request%numerical%ponding_tolerance=1d-10
 request%evaluation%constitutive=>constitutive;request%evaluation%source_sink=>source
 request%evaluation%root_sink=>roots;request%evaluation%dynamic_top_boundary=>top
 sat=coeff(2,:);fq=.75d0*(1-sat);fc=.2d0*(1-sat);fo=.05d0*(1-sat)
 call initialize_soil_temperature_parameters(geom%dz,geom%node_distance,sat,fq,fc,fo,hp,status)
 call require(status==SOIL_TEMP_OK,'heat parameters')
 hf%bottom_boundary_mode=SOIL_TEMP_BOTTOM_PRESCRIBED_TEMPERATURE
 hf%prescribed_bottom_temperature_c=14.5d0
 temp0=[16d0,15.5d0,15d0,14.5d0]
 do case=1,2
   head0=-50d0
   if(case==2)head0=-3500d0
   request%base_state%pressure_head=head0
   call constitutive%evaluate(head0,request%base_state%water_content,kk,cc,dd)
   call initialize_interception_window(int(case,int64),0d0,dt,0d0,window,status)
   call initialize_rutter_source_state(window,0d0,canopy,status)
   bs=boesten_evaporation_state_t()
   if(case==2)then
     bs%spev=5d0;bs%saev=.54d0*sqrt(5d0)
   end if
   call initialize_soil_temperature_state(temp0,hs,status)
   call require(status==SOIL_TEMP_OK,'initial heat')
   theta0=request%base_state%water_content
   call build_process_hydraulic_view(request%base_state,view,ok)
   call require(ok,'hydraulic view')
   hf%prescribed_surface_temperature_c=19d0
   call trial_restricted_soil_temperature(hp,hn,hf,view,view,hs,0d0,dt,hw,legacy_heat,legacy_result,legacy_diag)
   call trial_b2_advective_soil_temperature(hp,hn,hf,view,view,hs,0d0,dt,[(0d0,i=1,numnod+1)], &
      [(0d0,i=1,numnod)],0d0,0d0,1d-7,hw,advective_heat,advective_result)
   call require(legacy_result%status==SOIL_TEMP_OK.and.advective_result%status==SOIL_TEMP_OK,'conduction control')
   call copy_soil_temperature_profile(legacy_heat,tlegacy,status)
   call copy_soil_temperature_profile(advective_heat,t1,status)
   call require(maxval(abs(tlegacy-t1))<1d-12,'legacy conduction equivalence without water transport')
   print '(a,es12.4)','conduction equivalence C: ',maxval(abs(tlegacy-t1))
   revision=0
   call initialize_rutter_source_state(window,.02d0,canopy,status)
   call run_trial(30)
   call require(diag%status==B2_HYDROTHERMAL_UNSUPPORTED,'wet canopy rejected in dry heat gate')
   call initialize_rutter_source_state(window,0d0,canopy,status)
   call run_trial(1)
   call require(diag%status==B2_HYDROTHERMAL_RETRY,'limited outer solve requests retry')
   call commit_b2_hydrothermal_trial(candidate,1_int64,revision,request%base_state,hs,canopy,bs,ok)
   call require(.not.ok.and.revision==0,'failed trial cannot commit')
   call run_trial(30)
   if(diag%status/=B2_HYDROTHERMAL_OK) print *, 'status',diag%status,diag%water_status,diag%heat_status, &
      diag%outer_iterations,diag%heat_flux_mismatch_w_m2,diag%profile_mismatch_c,diag%combined_sensible_residual_j_cm2
   call require(diag%status==B2_HYDROTHERMAL_OK,'coupled heat converges')
   call copy_soil_temperature_profile(hs,t1,status)
   call require(all(t1==temp0).and.all(request%base_state%pressure_head==head0).and.canopy%accepted_until()==0d0,'prepare immutable')
   call commit_b2_hydrothermal_trial(candidate,2_int64,revision,request%base_state,hs,canopy,bs,ok)
   call require(.not.ok.and.revision==0,'wrong column')
   call commit_b2_hydrothermal_trial(candidate,1_int64,revision,request%base_state,hs,canopy,bs,ok)
   call require(ok.and.revision==1.and.canopy%accepted_until()==dt,'joint accept')
   call commit_b2_hydrothermal_trial(candidate,1_int64,revision,request%base_state,hs,canopy,bs,ok)
   call require(.not.ok.and.revision==1,'replay rejected')
   call copy_soil_temperature_profile(hs,t1,status)
   cs0=2.128d0*fq+2.385d0*fc+2.496d0*fo+4.18d0*theta0+.001212d0*(sat-theta0)
   cs1=2.128d0*fq+2.385d0*fc+2.496d0*fo+4.18d0*request%base_state%water_content+.001212d0*(sat-request%base_state%water_content)
   stock=sum(geom%dz*(cs1*t1-cs0*temp0))
   call require(abs(stock-diag%heat%storage_change)<1d-9,'independent sensible stock')
   call require(abs(diag%combined_sensible_residual_j_cm2)<1d-5,'joint energy ledger')
   call require(abs(diag%soil_water_ledger_cm)<1d-7.and.abs(diag%canopy_water_ledger_cm)<1d-10,'water ledgers')
   surface=diag%water%surface
   print '(a,i0,a,i0,a,i0)','case ',case,' heat iterations ',diag%outer_iterations,' total water iterations ',diag%total_water_iterations
   print '(a,4es16.8)','water ledger, heat ledger, combined ledger, storage: ',diag%soil_water_ledger_cm,diag%heat%energy_residual,diag%combined_sensible_residual_j_cm2,stock
   print '(a,5f14.6)','Rn/H/LE/G/skin: ',surface%rn,surface%h_up,surface%le_up,surface%ground_heat,surface%soil_t
   print '(a,4f14.6)','soil profile C: ',t1
   print '(a,2f14.6)','E/T cm/day: ',surface%soil_actual,surface%transpiration_actual

 end do
 day_forcing=f
 cpnet=4.178788d0
 do case=3,7
   f=day_forcing
   rain=.03d0;initial_storage=.02d0
   if(case==4)then
     rain=.08d0;initial_storage=.06d0
   end if
   if(case==5)rain=0
   if(case==6)then
     f%ac=.25d0;f%asoil=.30d0
   end if
   if(case==7)then
     rain=0
     f%t=12.616871630923958d0;f%q=.007470545333362738d0;f%p=100.21084894984648d0
     f%ps=100.8086328125d0;f%wind=5.125671711176524d0;f%blh=507.07080078125d0
     f%sw=1.9622916666666668d0;f%lw=343.4998611111111d0
   end if
   f%rain_temperature_available=.true.;f%rain_temperature_c=11d0
   head0=-50d0;request%base_state%pressure_head=head0
   call constitutive%evaluate(head0,request%base_state%water_content,kk,cc,dd)
   call initialize_soil_temperature_state(temp0,hs,status)
   theta0=request%base_state%water_content
   call initialize_interception_window(int(case,int64),0d0,dt,rain,window,status)
   call initialize_rutter_source_state(window,initial_storage,canopy,status)
   canopy_heat=4.18d0*initial_storage*14d0
   old_canopy_heat=canopy_heat
   bs=boesten_evaporation_state_t();revision=0;endpoint=dt
   if(case==3)then
     f%rain_temperature_available=.false.
     call wet_trial(30)
     call require(diag%status==B2_HYDROTHERMAL_UNSUPPORTED,'missing rain temperature rejected')
     f%rain_temperature_available=.true.
     call wet_trial(1)
     call require(diag%status==B2_HYDROTHERMAL_RETRY,'wet incomplete trial retries')
     call commit_b2_hydrothermal_trial(candidate,1_int64,revision,request%base_state,hs,canopy,bs,ok,canopy_heat)
     call require(.not.ok.and.canopy_heat==old_canopy_heat.and.revision==0,'wet rejected trial immutable')
   end if
   call wet_trial(30)
   if(diag%status/=B2_HYDROTHERMAL_OK) print *, 'wet case status',case,diag%status,diag%water_status,diag%heat_status, &
      diag%outer_iterations,diag%heat_flux_mismatch_w_m2,diag%profile_mismatch_c,diag%combined_sensible_residual_j_cm2
   call require(diag%status==B2_HYDROTHERMAL_OK,'wet coupled convergence')
   call require(canopy_heat==old_canopy_heat.and.canopy%canopy_storage()==initial_storage,'wet prepare immutable')
   call commit_b2_hydrothermal_trial(candidate,1_int64,revision,request%base_state,hs,canopy,bs,ok)
   call require(.not.ok.and.revision==0,'cannot omit canopy heat owner')
   canopy_heat=old_canopy_heat+.01d0
   call commit_b2_hydrothermal_trial(candidate,1_int64,revision,request%base_state,hs,canopy,bs,ok,canopy_heat)
   call require(.not.ok.and.revision==0,'changed canopy heat owner rejected')
   canopy_heat=old_canopy_heat
   call commit_b2_hydrothermal_trial(candidate,1_int64,revision,request%base_state,hs,canopy,bs,ok,canopy_heat)
   call require(ok.and.revision==1,'wet atomic accept')
   surface=diag%water%surface
   call copy_soil_temperature_profile(hs,t1,status)
   cs0=2.128d0*fq+2.385d0*fc+2.496d0*fo+4.18d0*theta0+.001212d0*(sat-theta0)
   cs1=2.128d0*fq+2.385d0*fc+2.496d0*fo+4.18d0*request%base_state%water_content+.001212d0*(sat-request%base_state%water_content)
   soil_heat_old=sum(geom%dz*cs0*temp0);soil_heat_new=sum(geom%dz*cs1*t1)
   total_water=sum(geom%dz*(request%base_state%water_content-theta0))+canopy%canopy_storage()-initial_storage-rain+ &
      dt*(surface%soil_actual+surface%transpiration_actual+surface%interception_actual)
   energy_check=soil_heat_new-soil_heat_old+canopy_heat-old_canopy_heat-dt*(8.64d0*(surface%rn-surface%h_up-surface%le_up) &
      +diag%heat%bottom_conductive_into+4.18d0*rain/dt*f%rain_temperature_c-4.18d0*surface%interception_actual*surface%wet_t &
      -cpnet*(surface%soil_actual*surface%soil_t+surface%transpiration_actual*surface%dry_t) &
      -(4.18d0-cpnet)*surface%canopy%net_rain_cm_per_day*surface%net_rain_temperature_c)
   call require(abs(total_water)<1d-7.and.abs(energy_check)<1d-5,'independent whole-column water and energy ledgers')
   call require(abs(canopy_heat-4.18d0*canopy%canopy_storage()*surface%wet_t)<1d-12,'independent canopy sensible stock')
   call require(abs(diag%heat%top_advective_into-cpnet*(surface%canopy%net_rain_cm_per_day*surface%net_rain_temperature_c- &
      surface%soil_actual*t1(1)))<1d-10,'gross soil advective receipt')
   if(case==4)call require(surface%overflow_cm_day>0,'overflow control')
   if(case==7)call require(surface%le_up>surface%rn.and.surface%h_up<0.and.surface%ground_heat<0,'downward heat supports low-light evaporation')
   call require(abs(surface%reflected_shortwave_w_m2-f%sw*(f%fs*f%ac+(1-f%fs)**2*f%asoil/ &
      (1-f%fs*f%ac*f%asoil)))<1d-9,'independent reflection check')
   if(case==5.or.case==7)call require(canopy%canopy_storage()<initial_storage,'canopy drying')
   if(case==3)then
     wet_albedo_control=surface%effective_shortwave_albedo
     reflected_control=surface%reflected_shortwave_w_m2
   end if
   if(case==6)call require(surface%effective_shortwave_albedo>wet_albedo_control.and. &
      surface%reflected_shortwave_w_m2>reflected_control,'higher albedo reflects more shortwave')
   print '(a,i0,a,i0,a,i0)','wet case ',case,' heat iterations ',diag%outer_iterations,' total water iterations ',diag%total_water_iterations
   print '(a,4es16.8)','water ledger, energy ledger, canopy stock change, soil stock change: ',total_water,energy_check, &
      canopy_heat-old_canopy_heat,soil_heat_new-soil_heat_old
   print '(a,5f14.6)','Rn/H/LE/G/wet T: ',surface%rn,surface%h_up,surface%le_up,surface%ground_heat,surface%wet_t
   print '(a,5f14.6)','air/node/skin C, aerodynamic resistance s/m, LE interception W/m2: ', &
      f%t,surface%node_t,surface%soil_t,surface%ra,surface%le_wet
   print '(a,6f14.6)','gross/direct/overflow/net/Ei/Es cm/day: ',surface%gross_rain_cm_day,surface%direct_rain_cm_day, &
      surface%overflow_cm_day,surface%canopy%net_rain_cm_per_day,surface%interception_actual,surface%soil_actual
   print '(a,4f14.6)','net rain T / canopy stock cm / albedo / reflected SW: ',surface%net_rain_temperature_c, &
      canopy%canopy_storage(),surface%effective_shortwave_albedo,surface%reflected_shortwave_w_m2
   if(case==3)then
     ! New forcing event, same committed water, canopy and thermal state.
     call initialize_interception_window(100_int64,dt,2*dt,0d0,window,status)
     endpoint=2*dt;old_canopy_heat=canopy_heat;initial_storage=canopy%canopy_storage()
     call wet_trial(30)
     call require(diag%status==B2_HYDROTHERMAL_OK,'wet to dry source transition')
     call commit_b2_hydrothermal_trial(candidate,1_int64,revision,request%base_state,hs,canopy,bs,ok,canopy_heat)
     call require(ok.and.revision==2.and.canopy%canopy_storage()<initial_storage,'successive owner continuity')
     print '(a,3es16.8)','successive drying: storage cm, canopy heat J/cm2, energy ledger: ', &
       canopy%canopy_storage(),canopy_heat,diag%combined_sensible_residual_j_cm2
   end if
 end do
 print '(a)','PASS B2 simultaneous native water/heat/surface trial and joint commit'
contains
 subroutine wet_trial(maxit)
 integer,intent(in)::maxit
 call prepare_b2_hydrothermal_trial(f,window,canopy,endpoint,ct,bp,bs,capacity,rp,rq,geom,mvg,request,solver,workspace, &
   1d0,1d0,1d0,1d-7,1d-7,30,hp,hn,hf,hs,hw,1d-4,1d-5,maxit,1_int64,revision,candidate,diag,canopy_heat)
 end subroutine
 subroutine run_trial(maxit)
 integer,intent(in)::maxit
 call prepare_b2_hydrothermal_trial(f,window,canopy,dt,ct,bp,bs,capacity,rp,rq,geom,mvg,request,solver,workspace, &
   1d0,1d0,1d0,1d-7,1d-7,30,hp,hn,hf,hs,hw,1d-4,1d-5,maxit,1_int64,revision,candidate,diag)
 end subroutine
 subroutine require(okay,msg)
 logical,intent(in)::okay
 character(*),intent(in)::msg
 if(.not.okay)then
   print *,msg
   error stop 1
 end if
 end subroutine
end program
