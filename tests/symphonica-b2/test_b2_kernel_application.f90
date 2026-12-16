! Actual native HeadCalc with the upstream F-SI04 context harness, explicit providers.
program test_b2_kernel_application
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
 use mod_fmr_b2_kernel_application
 use mod_kernel_transactions
 use mod_canonical_contracts
 use mod_transaction_reference,only:transaction_state_t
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
 type(b2_kernel_parameters_t)::params
 type(b2_kernel_forcing_t)::forcing
 type(b2_kernel_model_t),target::model
 type(kernel_executor_t)::executor
 type(kernel_committed_state_t)::committed
 type(kernel_candidate_state_t)::candidate1,candidate2
 type(kernel_checkpoint_t)::checkpoint
 type(kernel_result_t)::result
 type(kernel_diagnostics_t)::kd
 type(canonical_numerical_config_t)::config
 class(transaction_state_t),allocatable::initial,snapshot
 real(real64)::elapsed,rain_mm,old_rain,old_et,expected_rain,expected_et,bal,initial_water
 integer::commit_status,step,accepted,rejected,unit,nlayers,layer,ncells,ix,jj,envstatus
 logical::available,real_profile
 real(real64)::thickness,hyd(9),texture(4),sand(numnod),silt(numnod),clay(numnod),organic(numnod)
 character(len=4096)::profile_file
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
 call get_environment_variable('B2_PROFILE_FILE',profile_file,status=envstatus)
 real_profile=envstatus==0.and.len_trim(profile_file)>0
 if(real_profile)then
   open(newunit=unit,file=trim(profile_file),status='old',action='read')
   read(unit,*)nlayers
   ix=0
   do layer=1,nlayers
     read(unit,*)thickness,ncells,hyd,texture
     do jj=1,ncells
       ix=ix+1
       call require(ix<=numnod,'profile size')
       coeff(1,ix)=hyd(1);coeff(2,ix)=hyd(2);coeff(3,ix)=hyd(7);coeff(4,ix)=hyd(3)
       coeff(5,ix)=hyd(6);coeff(6,ix)=hyd(5);coeff(7,ix)=1-1/hyd(5)
       sand(ix)=texture(1);silt(ix)=texture(2);clay(ix)=texture(3);organic(ix)=texture(4)
     end do
   end do
   close(unit)
   call require(ix==numnod,'profile size exact')
 end if
 call initialize_b110_default_mvg_parameters(mvg,coeff)
 geom%parameter_set_id=91002_int64;geom%active_nodes=numnod;geom%z=z;geom%dz=dz;geom%node_distance=disnod(1:numnod)
 call bind_b2_darcian_surface_capacity_provider(capacity,geom,mvg,-275000d0,.false.,.false.,ok)
 call require(ok,'Darcian binding')
 call bind_b110_default_mvg_provider(constitutive,mvg,dt)
 drain=0;irrigation=0;none=0
 call bind_b110_source_sink_provider(source,drain,irrigation,none)
 rp%active_nodes=numnod;rp%hlim3l=-800;rp%hlim3h=-200;rp%hlim4=-8000;rp%adcrl=.1d0;rp%adcrh=.5d0
 rq%rooted_nodes=numnod
 if(real_profile)rq%rooted_nodes=count(z>=-50d0)
 allocate(rq%cumulative_root_fraction(rq%rooted_nodes+1))
 rq%cumulative_root_fraction(1)=0
 do i=1,rq%rooted_nodes
   rq%cumulative_root_fraction(i+1)=real(i,real64)/rq%rooted_nodes
   if(real_profile)rq%cumulative_root_fraction(i+1)=sum(dz(1:i))/sum(dz(1:rq%rooted_nodes))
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
 if(real_profile)then
   call initialize_soil_temperature_from_texture(geom%dz,geom%node_distance,sat,sand,silt,clay,organic,hp,status)
 else
   call initialize_soil_temperature_parameters(geom%dz,geom%node_distance,sat,fq,fc,fo,hp,status)
 end if
 call require(status==SOIL_TEMP_OK,'heat parameters')
 hf%bottom_boundary_mode=SOIL_TEMP_BOTTOM_PRESCRIBED_TEMPERATURE
 hf%prescribed_bottom_temperature_c=14.5d0
 if(real_profile)then
   temp0=12d0+4d0*exp(z/50d0)
   hf%bottom_boundary_mode=SOIL_TEMP_BOTTOM_ZERO_HEAT_FLUX
 else
   do i=1,numnod
     temp0(i)=16d0-.5d0*(i-1)
   end do
 end if
 ! Supply immutable parameter and forcing carriers to the existing F-KT.
 params%experimental_enabled=.true.;params%geometry=geom;params%hydraulics=mvg;params%heat=hp
 params%water_numerical=request%numerical;params%heat_numerical=hn;params%rootS=rp;params%boesten=bp
 params%surface_head_cm=-275000d0
 if(real_profile)params%bottom_mode=7
 params%flux_tol=1d-7;params%water_tol=1d-7;params%heat_tol=1d-4;params%temp_tol=1d-5
 params%theta_scale=1d-3;params%temperature_scale=.1d0;params%canopy_scale_cm=1d-3
 params%boesten_scale_cm=.01d0;params%canopy_heat_scale_j_cm2=.1d0;params%et_scale_cm=.001d0
 config%transaction%temporal_tolerance=1;config%transaction%mass_tolerance=1d-7
 config%transaction%max_retries=8
 forcing%surface=f;forcing%surface%rain_temperature_available=.true.;forcing%surface%rain_temperature_c=11
 forcing%canopy=ct;forcing%roots=rq;forcing%heat=hf
 head0=-50d0
 if(real_profile)head0=-75d0
 request%base_state%pressure_head=head0
 call constitutive%evaluate(head0,request%base_state%water_content,kk,cc,dd)
 call initialize_interception_window(1_int64,0d0,dt,.03d0,forcing%window,status)
 call initialize_rutter_source_state(forcing%window,.02d0,canopy,status)
 call initialize_soil_temperature_state(temp0,hs,status)
 allocate(b2_kernel_state_t::initial)
 select type(initial)
 type is(b2_kernel_state_t)
   initial%parameter_set_id=geom%parameter_set_id;initial%water=request%base_state
   initial%heat=hs;initial%canopy=canopy;initial%canopy_sensible_j_cm2=4.18d0*.02d0*14d0
 end select
 initial_water=sum(geom%dz*request%base_state%water_content)+.02d0
 call committed%initialize(11_int64,initial,ok,0d0,params)
 call require(ok,'certified kernel initial state')
 call executor%bind_model(model)
 params%experimental_enabled=.false.
 call executor%advance_interval(params,committed,forcing,config,0d0,dt,result,candidate1,kd)
 call require(result%status==KERNEL_STATUS_NOT_ADMITTED,'default route not admitted')
 params%experimental_enabled=.true.
 config%transaction%temporal_tolerance=0;config%transaction%max_retries=0
 call executor%advance_interval(params,committed,forcing,config,0d0,dt,result,candidate1,kd)
 call require(.not.result%completed.and..not.candidate1%ready().and.kd%temporal_rejections>0.and. &
   committed%current_revision()==0,'full-half tolerance rejection does not publish')
 print *, 'forced temporal rejections',kd%temporal_rejections
 config%transaction%temporal_tolerance=1;config%transaction%max_retries=8
 call committed%capture_checkpoint(checkpoint,ok)
 call require(ok,'initial checkpoint')
 call executor%advance_interval(params,committed,forcing,config,0d0,dt,result,candidate1,kd,checkpoint)
 if(.not.result%completed)print *, 'kernel status',result%status,kd%attempts,kd%solver_rejections,kd%temporal_rejections,kd%mass_rejections,kd%max_abs_step_mass_residual
 call require(result%completed.and.candidate1%ready(),'kernel native wet interval')
 print *, 'first interval accepted/retried/temporal rejects',kd%accepted_substeps,kd%retries,kd%temporal_rejections
 call require(committed%current_revision()==0,'kernel prepare did not publish')
 call executor%advance_interval(params,committed,forcing,config,0d0,dt,result,candidate2,kd,checkpoint)
 call require(result%completed.and.candidate2%ready(),'repeat checkpoint interval')
 call executor%commit_candidate(committed,candidate1,kd,ok,commit_status)
 call require(ok.and.committed%current_revision()==1,'kernel accepted only once')
 call executor%commit_candidate(committed,candidate2,kd,ok,commit_status)
 call require(.not.ok.and.committed%current_revision()==1,'stale sibling rejected')
 call committed%snapshot(snapshot,available)
 call require(available,'first accepted snapshot')
 select type(state=>snapshot)
 type is(b2_kernel_state_t)
   call require(abs(state%receipts%rain_cm-.03d0)<1d-12,'rain counted once despite siblings')
   call require(state%canopy%accepted_until()==dt,'source cursor accepted once')
 end select
 expected_rain=.03d0
 ! Continuous native wet-to-dry sequence, four forcing events. No state reset.
 accepted=0;rejected=0
 do step=2,5
   elapsed=(step-1)*dt;rain_mm=0
   if(step==4)rain_mm=.04d0
   call initialize_interception_window(int(step,int64),elapsed,elapsed+dt,rain_mm,forcing%window,status)
   call executor%advance_interval(params,committed,forcing,config,elapsed,elapsed+dt,result,candidate1,kd)
   if(.not.result%completed)print *, 'kernel status',result%status,kd%attempts,kd%solver_rejections,kd%temporal_rejections,kd%mass_rejections
   call require(result%completed.and.result%mass%complete,'canonical event complete')
   call require(abs(result%mass%residual)<1d-7,'canonical event mass')
   accepted=accepted+kd%accepted_substeps;rejected=rejected+kd%temporal_rejections
   call executor%commit_candidate(committed,candidate1,kd,ok,commit_status)
   call require(ok.and.committed%current_revision()==step,'accepted event')
   expected_rain=expected_rain+rain_mm
 end do
 call committed%snapshot(snapshot,available)
 call require(available,'final accepted snapshot')
 select type(state=>snapshot)
 type is(b2_kernel_state_t)
   expected_et=state%receipts%interception_cm+state%receipts%soil_evaporation_cm+state%receipts%transpiration_cm
   bal=sum(geom%dz*state%water%water_content)+state%canopy%canopy_storage()-initial_water-expected_rain+expected_et+state%receipts%bottom_out_cm
   call require(abs(state%receipts%rain_cm-expected_rain)<1d-12.and.abs(bal)<1d-7,'independent whole event sequence')
   call require(state%receipts%max_abs_combined_residual_j_cm2<1d-5,'accepted energy ledger')
   call copy_soil_temperature_profile(state%heat,t1,status)
   if(real_profile)call require(state%receipts%bottom_out_cm>0.and.state%receipts%bottom_sensible_j_cm2<0,'free drainage water and heat')
   print '(a,i0,a,f10.3)','nodes ',numnod,' depth cm ',sum(dz)
   print '(a,2es16.8)','bottom water out cm / signed bottom heat J/cm2: ',state%receipts%bottom_out_cm,state%receipts%bottom_sensible_j_cm2
   print '(a,i0,a,i0)','later accepted substeps ',accepted,' temporal rejects ',rejected
   print '(a,5es16.8)','rain/Ei/Es/T/whole mass cm: ',expected_rain,state%receipts%interception_cm,state%receipts%soil_evaporation_cm,state%receipts%transpiration_cm,bal
   print '(a,4es16.8)','Rn/H/LE/G J/cm2: ',state%receipts%rn_j_cm2,state%receipts%h_j_cm2,state%receipts%le_j_cm2,state%receipts%g_j_cm2
   print '(a,3es16.8)','canopy storage/heat/maximum energy residual: ',state%canopy%canopy_storage(),state%canopy_sensible_j_cm2,state%receipts%max_abs_combined_residual_j_cm2
   print '(a,*(f12.6,1x))','final soil temperatures C: ',t1
 end select
 print '(a)','PASS B2 native F-KT full/half transaction, stale sibling and cumulative accepted receipts'
contains
 subroutine require(okay,msg)
 logical,intent(in)::okay
 character(*),intent(in)::msg
 if(.not.okay)then
   print *,msg
   error stop 1
 end if
 end subroutine
end program
