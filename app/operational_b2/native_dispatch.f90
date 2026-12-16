! External native assembly avoids a MOD_meteo <-> MOD_rootextraction module cycle.
! Experimental boundary only. No replacement water/heat kernel is introduced.
subroutine operational_native_root_query(potential,sink,total,status)
 use iso_fortran_env,only:real64,int64
 use mod_operational_b2_timing
 use MOD_grid,only:numnod
 use plant_interface,only:fl_cropemergence
 use MOD_meteo,only:ptra
 use MOD_rootextraction,only:RootExtraction
 use MOD_re_global
 use MOD_RWU_micro,only:PP,PL,UpwPot
 use variables,only:qrot,h,theta
 use mod_operational_b2_boundary,only:root_query_head,root_query_theta
 implicit none
 real(real64),intent(in)::potential
 real(real64),allocatable,intent(out)::sink(:)
 real(real64),intent(out)::total
 integer,intent(out)::status
 real(real64)::old_ptra,old_h(numnod),old_theta(numnod),saved_fixed(numnod,10),saved_scalar(9)
 real(real64),allocatable::saved_alpha(:,:),saved_upw(:),saved_q_tail(:,:),checked_tail(:,:)
 logical,save::tail_checked(2)=.false.
 logical::check_tail,tail_bad
 integer::regime
 integer(int64)::query_start
 call system_clock(query_start)
 ! The emitted/native kernels write only active nodes. The top-level
 ! NONEMERGED shortcut is the exception: it zeroes ALL qrot/qpotrot.
 regime=merge(1,2,fl_cropemergence);check_tail=.not.tail_checked(regime)
 if(.not.fl_cropemergence)then
  allocate(saved_q_tail(size(qrot)-numnod,2))
  saved_q_tail(:,1)=qrot(numnod+1:);saved_q_tail(:,2)=qpotrot(numnod+1:)
 endif
 if(check_tail)then
  allocate(checked_tail(size(qrot)-numnod,10))
  checked_tail(:,1)=qrot(numnod+1:)
  checked_tail(:,2)=qpotrot(numnod+1:)
  checked_tail(:,3)=hroot(numnod+1:)
  checked_tail(:,4)=mroot(numnod+1:)
  checked_tail(:,5)=mflux(numnod+1:)
  checked_tail(:,6)=qredwet(numnod+1:)
  checked_tail(:,7)=qreddry(numnod+1:)
  checked_tail(:,8)=qredsol(numnod+1:)
  checked_tail(:,9)=qredfrs(numnod+1:)
  checked_tail(:,10)=qredrwu(numnod+1:)
 endif
 saved_fixed(:,1)=qrot(1:numnod);saved_fixed(:,2)=qpotrot(1:numnod);saved_fixed(:,3)=hroot(1:numnod);saved_fixed(:,4)=mroot(1:numnod)
 saved_fixed(:,5)=mflux(1:numnod);saved_fixed(:,6)=qredwet(1:numnod);saved_fixed(:,7)=qreddry(1:numnod);saved_fixed(:,8)=qredsol(1:numnod)
 saved_fixed(:,9)=qredfrs(1:numnod);saved_fixed(:,10)=qredrwu(1:numnod)
 saved_scalar=[qrosum,qredwetsum,qreddrysum,qredsolsum,qredfrssum,alpwetnoddrz,alpdrynodrtz,PP,PL]
 if(allocated(alpwet))then
  allocate(saved_alpha(size(alpwet),5));saved_alpha(:,1)=alpwet;saved_alpha(:,2)=alpsol
  saved_alpha(:,3)=alpfrs;saved_alpha(:,4)=alpdry;saved_alpha(:,5)=alptot
 endif
 if(allocated(UpwPot))saved_upw=UpwPot
 old_h=h(1:numnod);old_theta=theta(1:numnod)
 if(allocated(root_query_head))then
  h(1:numnod)=root_query_head;theta(1:numnod)=root_query_theta
 endif
 old_ptra=ptra;ptra=potential
 call RootExtraction(2)
 allocate(sink(numnod));sink=qrot(1:numnod);total=qrosum
 ! Restore actual native RHS/diagnostics exactly, not a second root evaluation
 ! at the now-current (possibly accepted water-candidate) head.
 h(1:numnod)=old_h;theta(1:numnod)=old_theta
 ptra=old_ptra
 qrot(1:numnod)=saved_fixed(:,1);qpotrot(1:numnod)=saved_fixed(:,2);hroot(1:numnod)=saved_fixed(:,3);mroot(1:numnod)=saved_fixed(:,4)
 mflux(1:numnod)=saved_fixed(:,5);qredwet(1:numnod)=saved_fixed(:,6);qreddry(1:numnod)=saved_fixed(:,7);qredsol(1:numnod)=saved_fixed(:,8)
 qredfrs(1:numnod)=saved_fixed(:,9);qredrwu(1:numnod)=saved_fixed(:,10)
 qrosum=saved_scalar(1);qredwetsum=saved_scalar(2);qreddrysum=saved_scalar(3);qredsolsum=saved_scalar(4)
 qredfrssum=saved_scalar(5);alpwetnoddrz=saved_scalar(6);alpdrynodrtz=saved_scalar(7);PP=saved_scalar(8);PL=saved_scalar(9)
 if(allocated(saved_alpha))then
  alpwet=saved_alpha(:,1);alpsol=saved_alpha(:,2);alpfrs=saved_alpha(:,3);alpdry=saved_alpha(:,4);alptot=saved_alpha(:,5)
 endif
 if(allocated(saved_upw))UpwPot=saved_upw
 if(allocated(saved_q_tail))then
  qrot(numnod+1:)=saved_q_tail(:,1);qpotrot(numnod+1:)=saved_q_tail(:,2)
 endif
 if(check_tail)then
  tail_bad=.false.
  call verify_and_restore_tail(qrot,checked_tail(:,1),tail_bad)
  call verify_and_restore_tail(qpotrot,checked_tail(:,2),tail_bad)
  call verify_and_restore_tail(hroot,checked_tail(:,3),tail_bad)
  call verify_and_restore_tail(mroot,checked_tail(:,4),tail_bad)
  call verify_and_restore_tail(mflux,checked_tail(:,5),tail_bad)
  call verify_and_restore_tail(qredwet,checked_tail(:,6),tail_bad)
  call verify_and_restore_tail(qreddry,checked_tail(:,7),tail_bad)
  call verify_and_restore_tail(qredsol,checked_tail(:,8),tail_bad)
  call verify_and_restore_tail(qredfrs,checked_tail(:,9),tail_bad)
  call verify_and_restore_tail(qredrwu,checked_tail(:,10),tail_bad)
  if(tail_bad)then
   write(*,*)'OPERATIONAL_B2_ROOT_UNUSED_TAIL_WRITE_REFUSED',regime,numnod,size(qrot)
   call observe_operational_ticks(query_start,1);status=1;return
  endif
  tail_checked(regime)=.true.
  write(*,*)'OPERATIONAL_B2_ROOT_UNUSED_TAIL_PRESERVED',regime,numnod,size(qrot)
 endif
 call observe_operational_ticks(query_start,1)
 status=0
contains
 subroutine verify_and_restore_tail(values,before,bad)
  real(real64),intent(inout)::values(:)
  real(real64),intent(in)::before(:)
  logical,intent(inout)::bad
  if(any(transfer(values(numnod+1:),0_int64,size(before))/=transfer(before,0_int64,size(before))))then
   bad=.true.;values(numnod+1:)=before
  endif
 end subroutine
end subroutine

subroutine operational_b2_apply_trial()
 use mod_operational_b2_timing,only:print_operational_timing
 use mod_operational_b2_step_output,only:open_operational_step_output
 use iso_fortran_env,only:real64
 use, intrinsic::ieee_arithmetic,only:ieee_is_finite
 use mod_operational_b2_boundary
 use mod_b2_shared_surface_energy
 use mod_operational_b2_snow,only:initialize_operational_snow
 use MOD_grid,only:numnod,dz,disnod
 use MOD_meteo,only:graidt,nraidt,aintcdt,ptra,ptra_dry,ptra_wet,peva,empreva,epond,wfrac
 use MOD_irrigation,only:gird,nird
 use MOD_soilwater,only:SoilWaterStateVar
 use MOD_top,only:observe_original_evaporation_capacity
 use MOD_cropdevelopment,only:cumdens_top
 use plant_interface,only:lai,vcover,ch,siccap,sicact,crsflx_in,crsflx_out,dt_interc_event,noddrz,rsc
 use MOD_SoilTemperature,only:tsoil,heacon,original_temperature_response_t, &
  prepare_current_original_temperature_response,query_original_temperature_response
 use variables,only:dt,t1900,tstart,h,theta,pond,spev,saev,cofred
 implicit none
 type(b2_surface_request_t)::r
 type(original_temperature_response_t)::thermal
 real(real64),allocatable,save::met(:,:)
 integer,save::count=0
 real(real64),save::boundary_cofred=0,boundary_width=0,boundary_attenuation=0
 integer::u,ios,i,index,thermal_status
 logical::available
 real(real64)::clock,record(14),captured,evaporation,overflow,dtseconds,thermal_g,thermal_alpha,thermal_beta,capacity_cm_day
 real(real64)::initial_storage,initial_c,initial_spev,initial_saev,root_depth,capacity_lai,input_stomatal
 integer::case_nodes,case_hours,case_kind
 character(128)::magic,date
 character(64),save::case_identity,phase_identity
 real(real64),save::phase_optics(4),phase_bonan(3),phase_bounds(2)
 integer,save::phase_models(3)
 real(real64)::unused_ground(4)
 interface
  subroutine operational_native_root_query(potential,sink,total,status)
   import real64
   real(real64),intent(in)::potential
   real(real64),allocatable,intent(out)::sink(:)
   real(real64),intent(out)::total
   integer,intent(out)::status
  end subroutine
 end interface
 if(.not.operational_b2_enabled())return
 ! Freeze the same accepted water origin that SoilWater(2) itself records.
 ! This is scratch rollback bookkeeping, not a second water integration.
 call SoilWaterStateVar(1)
 if(operational_pool%phase%available)call operational_b2_daily_begin()
 if(operational_pending)then
  operational_pending=.false.
  call operational_b2_publish_trial()
  return
 endif
 if(.not.allocated(met))then
  open(newunit=u,file='operational_b2_forcing.in',status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'operationalB2 missing genuine forcing'
  read(u,'(a)')magic
  if(trim(magic)/='SWAP5_B2_VEGETATION_FORCING_V1')error stop 'operationalB2 forcing schema'
  do
   read(u,*,iostat=ios)date,record
   if(ios/=0)exit
   count=count+1
  enddo
  rewind(u);read(u,'(a)')magic;allocate(met(14,count))
  do i=1,count
   read(u,*)date,met(:,i)
  enddo
  close(u)
  open(newunit=u,file='operational_b2_case.in',status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'operationalB2 missing declared physical parameters'
  read(u,'(a)')magic
  if(trim(magic)/='SWAP5_B2_VEGETATION_CASE_V1')error stop 'operationalB2 case schema'
  read(u,'(a)')case_identity
  if(len_trim(case_identity)/=64)error stop 'operationalB2 case identity length'
  read(u,*)case_nodes,case_hours,case_kind
  if(case_nodes/=numnod.or.case_hours/=count)error stop 'operationalB2 source geometry/clock mismatch'
  read(u,*)initial_storage,initial_c,initial_spev,initial_saev
  read(u,*)root_depth,boundary_cofred,capacity_lai,input_stomatal,boundary_width,boundary_attenuation
  close(u)
  if(boundary_cofred<=0.or.(case_kind/=0.and.boundary_width<=0)) &
   error stop 'operationalB2 declared parameter domain'
  spev=initial_spev;saev=initial_saev
  open(newunit=u,file='operational_b2_phase.in',status='old',action='read',iostat=ios)
  if(ios/=0)error stop 'operationalB2 missing declared PW31 properties'
  read(u,'(a)')magic
  if(trim(magic)/='SWAP5_B2_SEASONAL_PHASE_V5')error stop 'operationalB2 requires declared V5 phase packet'
  read(u,'(a)')phase_identity
  if(phase_identity/=case_identity)error stop 'operationalB2 case/phase identity mismatch'
  read(u,*)unused_ground
  call initialize_operational_snow(unused_ground(3),'EMPTY_INITIAL_STOCK',thermal_status)
  if(thermal_status/=0)error stop 'operationalB2 native snow initialization unavailable'
  read(u,*)operational_canopy_base%water%liquid,operational_canopy_base%water%ice,operational_canopy_base%water%temperature
  if(abs(sicact*10-operational_canopy_base%water%liquid-operational_canopy_base%water%ice)>1d-12) &
   error stop 'operationalB2 canopy initial native projection mismatch'
  read(u,*)operational_pool%phase%ice_cp,operational_pool%phase%tmin,operational_pool%phase%tmax, &
   operational_pool%retention,operational_pool%pond_capacity
  read(u,*)operational_pool%snow_density,operational_pool%ice_density,operational_pool%water_density, &
   operational_pool%snow_k,operational_pool%ice_k,operational_pool%water_k
  read(u,*)phase_optics
  read(u,*)phase_bonan
  read(u,*)phase_bounds
  read(u,*)phase_models
  close(u)
  if(.not.all(ieee_is_finite([phase_optics,phase_bonan,phase_bounds]))) &
   error stop 'operationalB2 nonfinite declared phase interface'
  if(phase_optics(1)<0.or.minval(phase_optics(2:3))<0.or.maxval(phase_optics(2:3))>1.or. &
     phase_optics(4)<=0.or.phase_optics(4)>1)error stop 'operationalB2 declared optical domain'
  if((case_kind/=0.and.phase_bonan(1)<=0).or.phase_bonan(2)<=0.or.phase_bonan(3)<phase_bonan(2)) &
   error stop 'operationalB2 declared transfer domain'
  if(phase_bounds(1)<-50.or.phase_bounds(1)>=0.or.phase_bounds(2)<=50.or.phase_bounds(2)>58.or. &
     phase_bounds(1)/=operational_pool%phase%tmin.or.phase_bounds(2)/=operational_pool%phase%tmax) &
   error stop 'operationalB2 declared V5 bounds mismatch'
  if(any(phase_models/=[2,1,1]))error stop 'operationalB2 unsupported declared phase models'
  operational_snow_albedo=phase_optics(2)
  ! Retained original soil kernel has no PW31 ice-impedance law. Report this
  ! declared parameter as unsupported soil physics, never apply a hidden law.
  write(*,*)'OPERATIONAL_B2_RETAINED_SOIL_ICE_IMPEDANCE_NOT_APPLIED',phase_optics(1)
  operational_pool%phase%available=.true.;operational_pool%phase%owner='OPERATIONAL_B2_DECLARED_PW31'
  call operational_b2_daily_begin()
  open(newunit=u,file='operational_b2_mode.json',status='new',action='write')
  write(u,'(a)')'{"schema":"OPERATIONAL_B2_MODE_V1",'
  write(u,'(a)')'"route":"ONE_NEWTON_NATIVE_WATER_HEAT",'
  write(u,'(a)')'"surface_seed_policy":"PREVIOUS_ACCEPTED_FIRST_FALLBACK_ORDINARY",'
  write(u,'(a)')'"phase_numerics":"NATIVE_CONSTITUTIVE_PROBES_FULL_FINAL_CERTIFICATE",'
  write(u,'(a)')'"canopy_numerics":"SAME_SIGNED_ODE_STABLE_GROWING_MOMENTS",'
  write(u,'(a)')'"jacobian_numerics":"PREVIOUS_J_HINT_ONE_TRUE_MERIT_TRIAL_THEN_FD_ONE_CHORD_STEP",'
  write(u,'(a)')'"transfer_numerics":"EXACT_NODE_T_Q_LOCAL_CACHE",'
  write(u,'(a)')'"transfer_root_selection":"EXPERIMENTAL_IMMUTABLE_PREVIOUS_ACCEPTED_CONTINUATION",'
  write(u,'(a)')'"transfer_initial_or_neutral_crossing":"ORIGINAL_BRACKET_PREDICTOR",'
  write(u,'(a)')'"transfer_dynamic_stability_claim":false,'
  write(u,'(a)')'"water_corrector_hint":"CURRENT_INTERVAL_PRODUCED_COORDINATES",'
  write(u,'(a)')'"case_identity":"'//trim(case_identity)//'",'
  write(u,'(a,es25.17e3,a)')'"boesten_cofred":',boundary_cofred,','
  write(u,'(a)')'"soil_thermal_scope":"ORIGINAL_CVBAR_CONDUCTION_NO_ADVECTIVE_FUSION",'
  write(u,'(a)')'"soil_ice_impedance":"DECLARED_NOT_APPLIED_RETAINED_NATIVE_KERNEL",'
  write(u,'(a)')'"legacy_mfp_endpoints":"DEFINED_NATIVE_DRY_ENDPOINTS",'
  write(u,'(a)')'"whole_caloric_qualified":false}'
  close(u)
  call open_operational_step_output('operational_b2_boundary.csv', &
   'clock_s,seconds,Twet_C,Tdry_C,Tskin_C,Tnode_C,soil_mm,potential_transpiration_mm,actual_transpiration_mm,canopy_vapor_mm,canopy_end_mm,surface_energy_W_m2,node_water_W_m2',ios)
  if(ios/=0)error stop 'operationalB2 accepted step output initialization refused'
 endif
 clock=(t1900-tstart)*86400d0;index=int(floor((clock+1d-5)/3600d0))+1
 if(index<1.or.index>count)error stop 'operationalB2 forcing clock'
 if(clock<met(1,index)-1d-4)error stop 'operationalB2 native/source clock alignment'
 dt=min(dt,(sum(met(1:2,index))-clock)/86400d0)
 if(dt<=0)error stop 'operationalB2 nonpositive source event step'
 if(clock/=operational_clock.or.dt/=operational_dt)then
  operational_clock=clock;operational_dt=dt;operational_correctors=0
 endif
 dtseconds=dt*86400d0
 r%seconds=dtseconds;r%air_c=met(3,index);r%air_q=met(4,index);r%pressure_pa=met(5,index)
 r%air_density=r%pressure_pa/(287.05d0*(r%air_c+273.15d0)*(1+.609133d0*r%air_q))
 r%sw_down=met(6,index);r%lw_down=met(7,index)
 if(abs(sicact*10-operational_canopy_base%water%liquid-operational_canopy_base%water%ice)>1d-12) &
  error stop 'operationalB2 canopy canonical/native projection stale'
 r%lai=lai;r%cover=vcover
 r%storage_mm=operational_canopy_base%water%liquid+operational_canopy_base%water%ice
 r%canopy_capacity_mm=siccap*10
 if(lai==0)then
  r%cover=0;r%storage_mm=0;r%canopy_capacity_mm=0
 endif
 if(gird/=0)error stop 'operationalB2 irrigation interface not yet supplied'
 r%rain_mm=met(8,index)*dtseconds/met(2,index);r%experimental_enabled=.true.
 r%rain_temperature_c=met(12,index)
 operational_precipitation%rain=r%rain_mm;operational_precipitation%rain_c=met(12,index)
 operational_precipitation%snow=met(13,index)*dtseconds/met(2,index)
 operational_precipitation%snow_c=met(14,index)
 r%caloric_mode=.true.;r%caloric_inputs_available=.true.;r%root_donor_c=tsoil(1:numnod)
 r%canopy_phase_precip_mm=r%cover*(operational_precipitation%rain+operational_precipitation%snow)
 r%stomatal=0
 if(lai>0)r%stomatal=rsc/(lai/(.3d0*lai+1.2d0))
 r%phase_temperature_bounds_c=phase_bounds
 r%ground_albedo=phase_optics(3);r%ground_emissivity=phase_optics(4)
 r%saturation_model=phase_models(1);r%air_condensate_export=phase_models(2)==1;r%dew_model=phase_models(3)
 r%air_phase_parameters=operational_pool
 r%dynamic_transfer=.true.;r%prepare_transfer_geometry=.true.
 r%operational_constitutive_probes=.true.
 r%operational_chord_newton=.true.
 r%operational_previous_jacobian=.true.
 r%transfer_parameters%canopy_active=lai>0
 r%transfer_parameters%lai=lai;r%transfer_parameters%height_m=ch/100
 r%transfer_parameters%reference_height_m=met(10,index)
 r%transfer_parameters%source_height_m=(2d0/3+.123d0)*ch/100
 r%transfer_parameters%wind_m_s=met(9,index);r%transfer_parameters%blh_m=met(11,index)
 r%transfer_parameters%leaf_width_m=boundary_width
 r%transfer_parameters%bonan_ground_and_beta=lai>0
 r%transfer_parameters%ground_air_layer_reference_m=phase_bonan(1)
 r%transfer_parameters%beta_lower=phase_bonan(2);r%transfer_parameters%beta_upper=phase_bonan(3)
 r%boesten_parameters%cofred=boundary_cofred
 r%boesten_state%spev=spev;r%boesten_state%saev=saev
 r%hydraulic%active_nodes=numnod;r%hydraulic%pressure_head=h(1:numnod)
 r%hydraulic%water_content=theta(1:numnod);r%hydraulic%ponding_depth=pond
 call observe_original_evaporation_capacity(capacity_cm_day,thermal_status)
 if(thermal_status/=0)error stop 'operationalB2 native evaporation envelope unavailable'
 r%hydraulic_capacity_mm=capacity_cm_day*10*dt
 if(pond>1d-10)r%hydraulic_capacity_mm=r%hydraulic_capacity_mm+pond*10+r%rain_mm
 call prepare_current_original_temperature_response(dt,theta(1:numnod),theta(1:numnod),tsoil(1:numnod),thermal,thermal_status)
 if(thermal_status/=0)error stop 'operationalB2 native thermal preparation refused'
 call query_original_temperature_response(thermal,0d0,thermal_g,thermal_status,thermal_alpha,thermal_beta)
 if(thermal_status/=0.or.thermal_alpha<=0)error stop 'operationalB2 native thermal response refused'
 r%heat_conductance=thermal_alpha;r%heat_intercept_c=-thermal_beta/thermal_alpha
 r%root_request%rooted_nodes=noddrz
 if(noddrz>0)r%root_request%cumulative_root_fraction=cumdens_top(1:noddrz+1)
 r%operational_root_query=>operational_native_root_query
 operational_request=r
 call evaluate_operational_boundary(r,operational_result,available)
 if(.not.available)then
  write(*,*)'OPERATIONAL_B2_BOUNDARY_REFUSAL',clock,operational_result%status, &
   operational_result%solver_reason,operational_result%solver_last_temperature, &
   operational_ground_information%status,operational_ground_information%energy_residual_j_m2
  write(*,*)'OPERATIONAL_B2_FAILED_SOLVER_R',operational_result%solver_last_residual
  write(*,*)'OPERATIONAL_B2_FAILED_SOLVER_X',operational_result%solver_last_x
  write(*,*)'OPERATIONAL_B2_FAILED_SOLVER_STEP',operational_result%solver_last_step
  call print_operational_timing()
  error stop 'operationalB2 native local boundary unavailable'
 endif
 operational_trial_ready=.true.
 call operational_b2_publish_trial()
end subroutine

subroutine operational_b2_publish_trial()
 use mod_operational_b2_boundary
 use MOD_meteo,only:graidt,nraidt,aintcdt,ptra,ptra_dry,ptra_wet,peva,empreva,epond,wfrac
 use MOD_irrigation,only:nird
 use MOD_snow,only:melt,snrai
 use plant_interface,only:vcover,crsflx_in,crsflx_out,dt_interc_event
 use variables,only:dt
 implicit none
 real(8)::captured,overflow,evaporation
 ptra=operational_result%potential_transpiration_mm/(10*dt)
 ptra_dry=ptra;ptra_wet=ptra
 empreva=operational_ground_information%soil_vapor_mm/(10*dt)
 ! BoundTop SWREDU0 consumes PEVA, not EMPREVA. Both carry the actual B2
 ! atmosphere/Boesten demand; native Darcy/pond water remains authoritative.
 peva=empreva;epond=empreva
 nraidt=operational_drain/(10*dt);nird=0
 graidt=operational_precipitation%rain/(10*dt)
 melt=0d0;snrai=0d0
 captured=vcover*(operational_precipitation%rain+operational_precipitation%snow)/(10*dt)
 overflow=(operational_canopy_candidate%liquid_throughfall+operational_canopy_candidate%ice_throughfall)/(10*dt)
 evaporation=(operational_canopy_candidate%allocation%evaporation_mm-operational_canopy_candidate%allocation%dew_mm)/(10*dt)
 crsflx_in=captured-overflow;crsflx_out=evaporation
 aintcdt=evaporation;wfrac=operational_result%mean_wet_fraction
 dt_interc_event=1d0
 call RootExtraction_native_refresh()
end subroutine

subroutine operational_b2_soil_temperature()
 use mod_operational_b2_boundary
 use MOD_SoilTemperature,only:SoilTemperature,original_temperature_response_t, &
  prepare_current_original_temperature_response,trial_original_temperature_response,commit_original_temperature_response,tsoil
 use MOD_grid,only:numnod
 use variables,only:dt,theta,thetm1
 implicit none
 type(original_temperature_response_t)::thermal
 real(8),allocatable::candidate(:)
 real(8)::g,interface_c
 integer::status
 if(.not.operational_b2_enabled())then
  call SoilTemperature(2);return
 endif
 ! Rebuild once at actual native accepted water, never inside atmospheric FD.
 call prepare_current_original_temperature_response(dt,thetm1(1:numnod),theta(1:numnod),tsoil(1:numnod),thermal,status)
 if(status/=0)error stop 'operationalB2 actualwater thermal preparation refused'
 allocate(candidate(numnod))
 call trial_original_temperature_response(thermal,operational_result%temperature(3),candidate,g,interface_c,status)
 if(status/=0)error stop 'operationalB2 final thermal application refused'
 if(abs(g-operational_result%g)>1d-4)then
  write(*,*)'OPERATIONAL_B2_THERMAL_FEEDBACK',g,operational_result%g
  error stop 'operationalB2 actualwater thermal response needs correction'
 endif
 call commit_original_temperature_response(thermal,operational_result%temperature(3),status)
 if(status/=0)error stop 'operationalB2 stale final thermal response'
 call operational_b2_finish_material()
end subroutine

subroutine RootExtraction_native_refresh()
 use MOD_rootextraction,only:RootExtraction
 use MOD_grid,only:numnod
 use mod_operational_b2_boundary,only:root_query_head,root_query_theta
 use variables,only:h,theta
 implicit none
 real(8)::old_h(numnod),old_theta(numnod)
 old_h=h(1:numnod);old_theta=theta(1:numnod)
 if(allocated(root_query_head))then
  h(1:numnod)=root_query_head;theta(1:numnod)=root_query_theta
 endif
 call RootExtraction(2)
 h(1:numnod)=old_h;theta(1:numnod)=old_theta
end subroutine

subroutine operational_b2_check_water(repeat)
 use mod_operational_b2_timing,only:corrector_calls
 use mod_operational_b2_boundary
 use mod_b2_shared_surface_energy
 use MOD_SoilTemperature,only:original_temperature_response_t, &
  prepare_current_original_temperature_response,query_original_temperature_response,tsoil
 use MOD_grid,only:numnod
 use MOD_re_global,only:qrosum
 use MOD_top,only:observe_original_evaporation_capacity
 use MOD_meteo,only:nraidt
 use variables,only:dt,h,theta,thetm1,reva,epd,pond,qrot
 implicit none
 logical,intent(out)::repeat
 type(original_temperature_response_t)::thermal
 type(b2_surface_request_t)::r
 type(b2_surface_result_t)::fresh
 real(8)::g,alpha,beta,error_water,error_root,capacity_cm_day
 integer::status
 logical::available
 repeat=.false.
 if(.not.operational_b2_enabled())return
 r=operational_request
 call prepare_current_original_temperature_response(dt,thetm1(1:numnod),theta(1:numnod),tsoil(1:numnod),thermal,status)
 if(status/=0)error stop 'operationalB2 actualwater response unavailable'
 call query_original_temperature_response(thermal,0d0,g,status,alpha,beta)
 if(status/=0.or.alpha<=0)error stop 'operationalB2 actualwater response invalid'
 r%heat_conductance=alpha;r%heat_intercept_c=-beta/alpha
 r%hydraulic%pressure_head=h(1:numnod);r%hydraulic%water_content=theta(1:numnod);r%hydraulic%ponding_depth=pond
 ! Query the demand-INDEPENDENT original native envelope at this actual water
 ! candidate. Previous energy-limited REVA must not become a hydraulic cap.
 call observe_original_evaporation_capacity(capacity_cm_day,status)
 if(status/=0)error stop 'operationalB2 fresh native evaporation envelope unavailable'
 r%hydraulic_capacity_mm=capacity_cm_day*10*dt
 if(pond>1d-10)r%hydraulic_capacity_mm=r%hydraulic_capacity_mm+pond*10+r%rain_mm
 call evaluate_operational_boundary(r,fresh,available,previous_surface=operational_result)
 if(.not.available)error stop 'operationalB2 actualwater local boundary unavailable'
 error_root=maxval(abs(qrot(1:numnod)*10*dt-fresh%root_sink_cm_day*10*dt))
 error_root=max(error_root,abs(qrosum*10*dt-fresh%transpiration_mm))
 error_water=max(abs((reva+epd)*10*dt-operational_ground_information%soil_vapor_mm),abs(nraidt*10*dt-operational_drain))
 if(max(error_root,error_water)<=1d-8)then
  operational_result=fresh;operational_request=r
  ! Native CURRENT fluxes/stocks remain untouched; final boundary is certified
  ! against these actual receipts. Only pending canopy/empirical states publish.
  return
 endif
 operational_correctors=operational_correctors+1
 corrector_calls=corrector_calls+1
 write(*,*)'OPERATIONAL_B2_PREDICT_CORRECT',operational_clock,operational_correctors,error_root,error_water
 ! Bounded additional SAME-S0 solution work; the native 1e-8 mm gate above
 ! remains authoritative. No candidate flux or stock is extrapolated.
 if(operational_correctors>=8)error stop 'operationalB2 bounded native corrector did not converge'
 operational_request=r;operational_result=fresh;operational_pending=.true.;repeat=.true.
end subroutine

subroutine operational_b2_accept_water()
 use mod_operational_b2_boundary
 use MOD_grid,only:numnod
 use MOD_snow,only:gsnow,subl,snrai,melt
 use MOD_meteo,only:aintcdt,wfrac
 use plant_interface,only:crsflx_in,crsflx_out
 use variables,only:dt,reva,epd
 use MOD_re_global,only:qrosum
 implicit none
 real(8)::captured,overflow
 if(.not.operational_b2_enabled())return
 if(.not.operational_trial_ready)error stop 'operationalB2 missing native trial'
 ! Actual native uptake/evaporation must agree; not a potential-as-actual export.
 if(abs(qrosum*10*dt-operational_result%transpiration_mm)>1d-8.or. &
    abs((reva+epd)*10*dt-operational_ground_information%soil_vapor_mm)>1d-8)then
  write(*,*)'OPERATIONAL_B2_ACTUAL_FLUX_MISMATCH',qrosum*10*dt,operational_result%transpiration_mm, &
   reva*10*dt,operational_result%soil_mm
  error stop 'operationalB2 current flux feedback requires correction'
 endif
 ! Publish CURRENT certified material/source rates before the native integral;
 ! do not overwrite the actual water RHS or advance either phase reservoir.
 gsnow=operational_precipitation%snow/(10*dt)
 subl=operational_ground_information%pool_vapor_mm/(10*dt);snrai=0;melt=0
 captured=operational_request%cover*(operational_precipitation%rain+operational_precipitation%snow)
 overflow=operational_canopy_candidate%liquid_throughfall+operational_canopy_candidate%ice_throughfall
 crsflx_in=(captured-overflow)/(10*dt)
 crsflx_out=(operational_canopy_candidate%allocation%evaporation_mm-operational_canopy_candidate%allocation%dew_mm)/(10*dt)
 aintcdt=crsflx_out;wfrac=operational_result%mean_wet_fraction
end subroutine

subroutine operational_b2_finish_material()
 use mod_operational_b2_timing,only:print_operational_timing
 use mod_operational_b2_step_output,only:append_operational_step_output
 use mod_operational_b2_boundary
 use mod_operational_b2_snow,only:operational_snow_flux_t,commit_operational_snow
 use variables,only:dt,t1900,tstart,spev,saev
 use plant_interface,only:sicact
 implicit none
 integer::status
 type(operational_snow_flux_t)::pack_flux
 real(8)::clock
 real(8),save::next_timing_s=86400d0
 ! Called only AFTER successful native heat commit. Every emitted row therefore
 ! represents an accepted water + heat + material interval, not a pending trial.
 if(.not.operational_b2_enabled())return
 pack_flux%rain_in=operational_ground_information%accepted_forcing%rain
 pack_flux%snow_in=operational_ground_information%accepted_forcing%snow
 pack_flux%material_in=operational_ground_information%accepted_forcing%material_liquid_in &
  +operational_ground_information%accepted_forcing%material_ice_in
 pack_flux%vapor_out=operational_ground_information%accepted_forcing%vapor_export
 pack_flux%drain_to_soil=operational_drain
 call commit_operational_snow(operational_ground_snapshot,operational_ground_candidate,pack_flux, &
  dt*86400d0,status,operational_precipitation%snow)
 if(status/=0)error stop 'operationalB2 pack transaction refused'
 spev=operational_result%boesten_candidate%spev;saev=operational_result%boesten_candidate%saev
 clock=(t1900-tstart)*86400d0
 call append_operational_step_output([clock,dt*86400,operational_result%temperature,operational_result%soil_mm, &
  operational_result%potential_transpiration_mm,operational_result%transpiration_mm, &
  operational_result%interception_mm-operational_result%dew_mm,operational_result%storage_end_mm, &
  operational_result%energy_residual,operational_result%residual(5)],status)
 if(status/=0)error stop 'operationalB2 accepted step output append refused'
 operational_trial_ready=.false.
 operational_surface_hint=operational_result
 if(clock+dt*86400d0>=next_timing_s)then
  write(*,*)'OPERATIONAL_B2_ACCEPTED_TIMING_CLOCK',clock+dt*86400d0
  call print_operational_timing()
  do while(next_timing_s<=clock+dt*86400d0)
   next_timing_s=next_timing_s+86400d0
  enddo
 endif
 operational_canopy_base=operational_canopy_candidate%phase%candidate
 sicact=(operational_canopy_base%water%liquid+operational_canopy_base%water%ice)/10
 call operational_b2_daily_accept()
end subroutine

subroutine operational_b2_native_water()
 use iso_fortran_env,only:int64
 use mod_operational_b2_boundary,only:operational_b2_enabled
 use mod_operational_b2_timing,only:observe_operational_ticks
 use MOD_soilwater,only:SoilWater
 implicit none
 integer(int64)::start
 if(.not.operational_b2_enabled())then
  call SoilWater(2);return
 endif
 call system_clock(start)
 call SoilWater(2)
 call observe_operational_ticks(start,3)
end subroutine

subroutine operational_b2_capacity_change(native_isintc)
 use iso_fortran_env,only:real64
 use mod_operational_b2_boundary,only:operational_b2_enabled
 use plant_interface,only:lai,siccap,fl_cropharvestday
 implicit none
 real(real64),intent(inout)::native_isintc
 real(real64)::capacity
 if(.not.operational_b2_enabled())return
 capacity=siccap*10
 if(lai==0.or.fl_cropharvestday)capacity=0
 call operational_b2_capacity_target(capacity,native_isintc)
end subroutine

subroutine operational_b2_reconcile_capacity()
 use iso_fortran_env,only:real64,real128
 use ieee_arithmetic,only:ieee_is_finite
 use mod_operational_b2_boundary,only:operational_b2_enabled,operational_canopy_base,operational_request,operational_result
 use MOD_integral,only:isintc
 implicit none
 real(real64)::capacity
 if(.not.operational_b2_enabled())return
 ! AFTER TimeControl(3) and daily clock acceptance; BEFORE any next interval
 ! water/S0/daily snapshot. This target is the actually solved interval's
 ! capacity, not a crop value which may change at the forthcoming day hook.
 if(.not.operational_result%produced)error stop 'operationalB2 capacity reconciliation requires accepted surface'
 capacity=operational_request%canopy_capacity_mm
 if(.not.all(ieee_is_finite([capacity,operational_canopy_base%water%liquid,operational_canopy_base%water%ice]))) &
  error stop 'operationalB2 nonfinite capacity reconciliation input'
 if(min(capacity,operational_canopy_base%water%liquid,operational_canopy_base%water%ice)<0) &
  error stop 'operationalB2 negative capacity reconciliation input'
 if(real(operational_canopy_base%water%liquid,real128)+real(operational_canopy_base%water%ice,real128)>real(huge(1d0),real128)) &
  error stop 'operationalB2 unrepresentable capacity reconciliation mass'
 ! Exact represented constraint only. No epsilon capacity or stock floor.
 if(operational_canopy_base%water%liquid+operational_canopy_base%water%ice<=capacity)return
 call operational_b2_capacity_target(capacity,isintc)
end subroutine

subroutine operational_b2_capacity_target(capacity,native_isintc)
 use iso_fortran_env,only:real64
 use mod_b2_surface_phase_pool,only:b2_phase_pool_state_t
 use ieee_arithmetic,only:ieee_is_finite
 use mod_operational_b2_boundary
 use mod_operational_b2_capacity_event
 use mod_operational_b2_snow,only:operational_snow_snapshot_t,operational_snow_flux_t, &
  observe_operational_snow,commit_operational_snow_material
 use mod_operational_b2_native_daily,only:capacity_native_daily
 use variables,only:pond
 use plant_interface,only:sicact,siccaploss
 implicit none
 real(real64),intent(inout)::native_isintc
 real(real64),intent(in)::capacity
 type(operational_snow_snapshot_t)::snapshot
 type(operational_snow_flux_t)::flux
 type(operational_capacity_event_t)::event
 type(b2_phase_pool_state_t)::old_canopy
 real(real64)::release_mm,new_pond,new_sicact,new_isintc,old_pond
 integer::status
 if(.not.operational_b2_enabled())return
 call observe_operational_snow(snapshot,status)
 if(status/=0)error stop 'operationalB2 capacity ground origin unavailable'
 old_canopy=operational_canopy_base;old_pond=pond
 call trial_operational_capacity_event(operational_pool,old_canopy,snapshot%pool,capacity,event)
 if(.not.event%produced)error stop 'operationalB2 capacity material transaction refused'
 if(.not.event%changed)then
  new_sicact=(old_canopy%water%liquid+old_canopy%water%ice)/10
  if(.not.ieee_is_finite(new_sicact).or.new_sicact<0)error stop 'operationalB2 invalid canonical capacity projection'
  sicact=new_sicact;siccaploss=0;return
 endif
 release_mm=event%release%liquid_mm+event%release%ice_mm
 new_pond=pond+event%Pond_add_mm/10
 new_sicact=(event%release%candidate%water%liquid+event%release%candidate%water%ice)/10
 new_isintc=native_isintc-release_mm/10
 ! Every native assignment is preflighted BEFORE the one canonical commit.
 if(.not.all(ieee_is_finite([release_mm,new_pond,new_sicact,new_isintc,pond,sicact,native_isintc]))) &
  error stop 'operationalB2 nonfinite capacity publication'
 if(min(release_mm,new_pond,new_sicact)<0)error stop 'operationalB2 invalid capacity publication'
 flux%material_in=release_mm;flux%drain_to_soil=event%Pond_add_mm
 call commit_operational_snow_material(snapshot,event%ground,flux,status)
 if(status/=0)error stop 'operationalB2 stale capacity material commit'
 operational_canopy_base=event%release%candidate
 sicact=new_sicact;pond=new_pond;native_isintc=new_isintc;siccaploss=0
 ! Structural release is INTERNAL: no rain, evaporation, elapsed time or
 ! atmosphere is manufactured; original IINTC/CAINTC remain untouched.
 call capacity_native_daily(old_canopy,snapshot%pool,old_pond,event)
end subroutine
