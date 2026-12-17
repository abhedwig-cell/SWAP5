! Reusable source-event driver for the native B2 F-KT route.
! The executable links actual HeadCalc with the profile-materialized F-SI04 context.
! It does not replace the canonical timestep or transaction authority.
program run_b2_kalmthout_event
 use iso_fortran_env,only:real64,int64
 use MOD_grid,only:numnod,z,dz,disnod
 use mod_b110_default_mvg_provider
 use mod_fmr_b2_kernel_application
 use mod_fmr_b2_shared_surface_trial,only:b2_reference_admitted
 use mod_kernel_transactions
 use mod_canonical_contracts
 use mod_transaction_reference,only:transaction_state_t
 use mod_restricted_soil_temperature
 use mod_rutter_interception_process
 use mod_rutter_source_window_processor
 use mod_interception_source_window_runtime
 implicit none
 type(b2_kernel_parameters_t),target::p
 type(b2_kernel_forcing_t)::f
 type(b2_kernel_model_t),target::model
 type(b110_default_mvg_provider_t)::constitutive
 type(kernel_executor_t)::executor
 type(kernel_committed_state_t)::committed
 type(kernel_candidate_state_t)::candidate
 type(kernel_result_t)::result
 type(kernel_diagnostics_t)::kd
 type(canonical_numerical_config_t)::config
 type(b2_accepted_receipts_t)::old
 class(transaction_state_t),allocatable::initial,snapshot
 real(real64)::coeff(24,numnod),sat(numnod),sand(numnod),silt(numnod),clay(numnod),organic(numnod)
 real(real64)::head(numnod),temp(numnod),water(numnod),kk(numnod),cc(numnod),dd(numnod)
 real(real64),allocatable::fractions(:),profile(:)
 real(real64)::thickness,hyd(9),texture(4),rain,elapsed,endpoint,dt,tstart,tend,lai,cover,kdir,rsc,canopycap
 real(real64)::spev,saev,initial_water,storage,ledger,rain_t,interval_le_over_rn_j,accepted_et
 integer::unit,forcing_unit,out,profile_out,status,nlayers,ncells,layer,i,k,ix,nroot,nstate,nrecords,rec,hour,part,nhours
 integer::hydro_status,water_status,heat_status,surface_status,atm_out,unsupported_mask
 integer(int64)::case_id
 character(len=256)::stem
 logical::ok
 character(len=4096)::directory,destination,arg
 call get_command_argument(1,directory);call get_command_argument(2,destination);call get_command_argument(3,arg)
 if(len_trim(directory)==0.or.len_trim(destination)==0.or.len_trim(arg)==0)error stop 'input dir, output prefix, rain T required'
 read(arg,*)rain_t
 call get_command_argument(4,stem)
 case_id=39183162_int64
 if(len_trim(stem)>0)then
   call get_command_argument(5,arg);read(arg,*)case_id
 else
   stem="kalmthout"
 end if
 call get_command_argument(6,arg)
 if(len_trim(arg)>0.and.trim(arg)/='finite-depth'.and.trim(arg)/='finite-depth-gustiness'.and.trim(arg)/='finite-depth-full-stability')error stop 'unknown atmosphere mode'
 f%surface%finite_depth_exchange=trim(arg)=='finite-depth'.or.trim(arg)=='finite-depth-gustiness'.or.trim(arg)=='finite-depth-full-stability'
 f%surface%convective_gustiness=trim(arg)=='finite-depth-gustiness'.or.trim(arg)=='finite-depth-full-stability'
 f%surface%extended_stable_bh=trim(arg)=='finite-depth-full-stability'
 if(f%surface%extended_stable_bh)print *, 'EXPERIMENTAL stable BH range 0 <= zeta < 10'
 if(f%surface%convective_gustiness)print *, 'EXPERIMENTAL convective gustiness beta=1; unstable search domain -100<zeta; stable range as configured'
 if(f%surface%finite_depth_exchange)print *, 'EXPERIMENTAL finite-depth local K-profile; no nonlocal transport'
 if(rain_t<=0.or.rain_t>65)error stop 'invalid rain temperature scenario'
 if(trim(stem)=='kalmthout')then
   open(newunit=unit,file=trim(directory)//'/kalmthout_3918_3162_profile.txt',status='old',action='read')
 else
   open(newunit=unit,file=trim(directory)//'/'//trim(stem)//'_profile.txt',status='old',action='read')
 end if
 read(unit,*)nlayers
 ix=0;coeff=0
 do layer=1,nlayers
   read(unit,*)thickness,ncells,hyd,texture
   do k=1,ncells
     ix=ix+1
     if(ix>numnod)error stop 'profile exceeds geometry'
     if(abs(dz(ix)-thickness/ncells)>1d-10)error stop 'profile geometry mismatch'
     coeff(1,ix)=hyd(1);coeff(2,ix)=hyd(2);coeff(3,ix)=hyd(7);coeff(4,ix)=hyd(3)
     coeff(5,ix)=hyd(6);coeff(6,ix)=hyd(5);coeff(7,ix)=1-1/hyd(5)
     sand(ix)=texture(1);silt(ix)=texture(2);clay(ix)=texture(3);organic(ix)=texture(4)
   end do
 end do
 close(unit)
 if(ix/=numnod)error stop 'profile size mismatch'
 call initialize_b110_default_mvg_parameters(p%hydraulics,coeff)
 p%geometry%parameter_set_id=case_id;p%geometry%active_nodes=numnod
 p%geometry%z=z;p%geometry%dz=dz;p%geometry%node_distance=disnod(1:numnod)
 sat=coeff(2,:)
 call initialize_soil_temperature_from_texture(dz,disnod(1:numnod),sat,sand,silt,clay,organic,p%heat,status)
 if(status/=SOIL_TEMP_OK)error stop 'soil thermal properties'
 p%experimental_enabled=.true.;p%bottom_mode=7;p%surface_head_cm=-275000d0
 p%water_numerical%max_iterations=30;p%water_numerical%max_backtracking=16
 p%water_numerical%consistent_provider_conductivity=.true.
 p%water_numerical%conductivity_implicit_mode=0;p%water_numerical%conductivity_mean_method=1
 p%water_numerical%min_step_duration=1d-9
 p%water_numerical%compartment_balance_tolerance=1d-9;p%water_numerical%total_balance_tolerance=1d-9
 p%water_numerical%head_abs_tolerance=1d-6;p%water_numerical%head_rel_tolerance=1d-8;p%water_numerical%ponding_tolerance=1d-10
 p%flux_tol=1d-7;p%water_tol=1d-7;p%heat_tol=1d-4;p%temp_tol=1d-5
 p%theta_scale=1d-3;p%temperature_scale=.1d0;p%canopy_scale_cm=1d-3;p%boesten_scale_cm=.01d0
 p%canopy_heat_scale_j_cm2=.1d0;p%et_scale_cm=.001d0
 config%transaction%temporal_tolerance=1;config%transaction%mass_tolerance=1d-7;config%transaction%max_retries=8
 open(newunit=unit,file=trim(directory)//'/'//trim(stem)//'_event_state.txt',status='old',action='read')
 read(unit,*)nstate,nroot
 if(nstate/=numnod.or.nroot<1.or.nroot>numnod)error stop 'checkpoint geometry mismatch'
 allocate(fractions(nroot+1));read(unit,*)spev,saev;read(unit,*)head;read(unit,*)temp;read(unit,*)fractions
 close(unit)
 p%roots%active_nodes=numnod;f%roots%rooted_nodes=nroot;f%roots%cumulative_root_fraction=fractions
 call bind_b110_default_mvg_provider(constitutive,p%hydraulics,1d0/96)
 call constitutive%evaluate(head,water,kk,cc,dd)
 initial_water=sum(dz*water)
 open(newunit=forcing_unit,file=trim(directory)//'/'//trim(stem)//'_event_forcing.txt',status='old',action='read')
 read(forcing_unit,*)nrecords
 read(forcing_unit,*)f%surface%h,lai,cover,f%surface%ac,kdir,rsc,canopycap,p%boesten%cofred, &
   p%roots%hlim3h,p%roots%hlim3l,p%roots%hlim4,p%roots%adcrh,p%roots%adcrl
 f%surface%d=2*f%surface%h/3;f%surface%z0m=.123d0*f%surface%h;f%surface%z0h=.1d0*f%surface%z0m
 f%surface%fs=1-exp(-kdir*lai);f%surface%fl=1-exp(-.5d0*lai)
 f%surface%rb=25d0/cover;f%surface%rf=150d0
 f%surface%rstom=rsc/(lai/(.3d0*lai+1.2d0))
 ! Existing optical/floor/aerodynamic priors; no inference of wet/dry albedos.
 f%surface%asoil=.15d0;f%surface%rain_temperature_available=.true.;f%surface%rain_temperature_c=rain_t
 f%canopy%wetness_law=RUTTER_WETNESS_LINEAR_STORAGE;f%canopy%vegetation_cover_fraction=cover
 f%canopy%canopy_storage_capacity_cm=canopycap
 f%heat%bottom_boundary_mode=SOIL_TEMP_BOTTOM_ZERO_HEAT_FLUX
 allocate(b2_kernel_state_t::initial)
 select type(s=>initial)
 type is(b2_kernel_state_t)
   s%parameter_set_id=p%geometry%parameter_set_id;s%water%active_nodes=numnod
   s%water%pressure_head=head;s%water%water_content=water
   ! The source free-drainage boundary does not prescribe a water table.
   s%water%groundwater_level=-200d0
   call initialize_soil_temperature_state(temp,s%heat,status)
   if(status/=SOIL_TEMP_OK)error stop 'checkpoint soil heat'
   s%boesten%spev=spev;s%boesten%saev=saev
 end select
 open(newunit=out,file=trim(destination)//'_intervals.csv',status='replace',action='write')
 write(out,'(a)')'record,part,end_day,rain_mm,interception_mm,soil_e_mm,transpiration_mm,potential_t_mm,bottom_out_mm,'// &
  'rn_j_cm2,h_j_cm2,le_j_cm2,g_j_cm2,bottom_heat_j_cm2,reflected_sw_j_cm2,canopy_mm,water_stock_mm,water_residual_cm,'// &
  'terminal_wet_c,terminal_dry_c,terminal_skin_c,terminal_node_c,terminal_ra_s_m,terminal_le_interception_w_m2,'// &
  'terminal_albedo,accepted_substeps,temporal_rejections,max_energy_residual_j_cm2'
 open(newunit=atm_out,file=trim(destination)//'_atmosphere.csv',status='replace',action='write')
 write(atm_out,'(a)')'record,part,terminal_zeta,terminal_effective_wind_m_s,terminal_convective_speed_m_s'
 open(newunit=profile_out,file=trim(destination)//'_profiles.csv',status='replace',action='write')
 write(profile_out,'(a)')'record,part,node,z_cm,dz_cm,head_cm,theta,temp_c'
 do i=1,numnod
   write(profile_out,'(i0,2(",",i0),5(",",es23.15e3))')0,0,i,z(i),dz(i),head(i),water(i),temp(i)
 end do
 call executor%bind_model(model)
 nhours=0;interval_le_over_rn_j=0
 do hour=1,nrecords
   read(forcing_unit,*)rec,f%surface%t,f%surface%q,f%surface%p,f%surface%ps,f%surface%wind,f%surface%z, &
      f%surface%blh,f%surface%sw,f%surface%lw,rain
   if(.not.b2_reference_admitted(f%surface))then
     print '(a,i0,a,3f12.4)','OUTSIDE_DECLARED_REFERENCE_DOMAIN record ',rec,' z/minimum z/maximum z m ', &
       f%surface%z,5*f%surface%h,.1d0*f%surface%blh
     exit
   end if
   tstart=real(rec-1,real64)/24;tend=real(rec,real64)/24
   call initialize_interception_window(int(rec,int64),tstart,tend,rain,f%window,status)
   if(status/=INTWIN_OK)error stop 'forcing event'
   if(hour==1)then
     select type(s=>initial)
     type is(b2_kernel_state_t)
       call initialize_rutter_source_state(f%window,0d0,s%canopy,status)
       if(status/=RUTTER_WINDOW_OK)error stop 'replay canopy initialization'
     end select
     call committed%initialize(case_id,initial,ok,tstart,p)
     if(.not.ok)error stop 'kernel state initialization'
   end if
   elapsed=tstart;dt=(tend-tstart)/4
   do part=1,4
     endpoint=tstart+part*dt
     if(part==4)endpoint=tend
     call executor%advance_interval(p,committed,f,config,elapsed,endpoint,result,candidate,kd)
     if(.not.result%completed.or..not.result%mass%complete)then
       call model%last_trial_status(hydro_status,water_status,heat_status,surface_status,unsupported_mask)
       print *, 'INCOMPLETE_NO_FILL',rec,part,' kernel/hydro/water/heat/surface',result%status,hydro_status,water_status,heat_status,surface_status, &
         'unsupported_mask',unsupported_mask,'solver/temporal/mass rejects',kd%solver_rejections,kd%temporal_rejections,kd%mass_rejections
       close(out);close(profile_out);close(atm_out);stop 2
     end if
     call executor%commit_candidate(committed,candidate,kd,ok)
     if(.not.ok)error stop 'kernel acceptance'
     call committed%snapshot(snapshot,ok)
     if(.not.ok)error stop 'accepted state unavailable'
     select type(s=>snapshot)
     type is(b2_kernel_state_t)
       associate(r=>s%receipts,x=>s%terminal_surface)
         storage=sum(dz*s%water%water_content)+s%canopy%canopy_storage()
         accepted_et=r%interception_cm+r%soil_evaporation_cm+r%transpiration_cm
         ledger=storage-initial_water-r%rain_cm+accepted_et+r%bottom_out_cm
         if(abs(ledger)>1d-7)error stop 'independent cumulative water ledger'
         interval_le_over_rn_j=interval_le_over_rn_j+max(0d0,(r%le_j_cm2-old%le_j_cm2)-(r%rn_j_cm2-old%rn_j_cm2))
         write(out,'(i0,",",i0,23(",",es23.15e3),2(",",i0),",",es23.15e3)')rec,part,endpoint, &
            10*(r%rain_cm-old%rain_cm),10*(r%interception_cm-old%interception_cm),10*(r%soil_evaporation_cm-old%soil_evaporation_cm), &
            10*(r%transpiration_cm-old%transpiration_cm),10*(r%potential_transpiration_cm-old%potential_transpiration_cm), &
            10*(r%bottom_out_cm-old%bottom_out_cm),r%rn_j_cm2-old%rn_j_cm2,r%h_j_cm2-old%h_j_cm2,r%le_j_cm2-old%le_j_cm2, &
            r%g_j_cm2-old%g_j_cm2,r%bottom_sensible_j_cm2-old%bottom_sensible_j_cm2,r%reflected_sw_j_cm2-old%reflected_sw_j_cm2, &
            10*s%canopy%canopy_storage(),10*storage,ledger,x%wet_t,x%dry_t,x%skin_t,x%node_t,x%ra,x%le_interception,x%albedo, &
            kd%accepted_substeps,kd%temporal_rejections,r%max_abs_combined_residual_j_cm2
         write(atm_out,'(i0,",",i0,3(",",es23.15e3))')rec,part,x%zeta,x%effective_wind,x%convective_speed
         old=r
       end associate
       call copy_soil_temperature_profile(s%heat,profile,status)
       if(status/=SOIL_TEMP_OK)error stop 'accepted temperature profile'
       do i=1,numnod
         write(profile_out,'(i0,2(",",i0),5(",",es23.15e3))')rec,part,i,z(i),dz(i),s%water%pressure_head(i),s%water%water_content(i),profile(i)
       end do
     end select
     flush(out);flush(profile_out);flush(atm_out)
     elapsed=endpoint
   end do
   nhours=nhours+1
 end do
 close(out);close(profile_out);close(atm_out);close(forcing_unit)
 if(nhours==nrecords)then
   print '(a,i0,a,f6.2)','PASS source-bound event hours ',nhours,' rain temperature C ',rain_t
 else
   print '(a,i0,a,i0)','INCOMPLETE_NO_FILL completed hours ',nhours,' requested hours ',nrecords
   if(nhours==0)stop 3
 end if
 print '(a,6f12.6)','rain/Ei/Es/T/Tpot/bottom mm ',10*[old%rain_cm,old%interception_cm,old%soil_evaporation_cm, &
   old%transpiration_cm,old%potential_transpiration_cm,old%bottom_out_cm]
 print '(a,5es15.7)','Rn/H/LE/G/bottom sensible J/cm2 ',old%rn_j_cm2,old%h_j_cm2,old%le_j_cm2,old%g_j_cm2,old%bottom_sensible_j_cm2
 print '(a,3es15.7)','water residual cm/max energy residual J/cm2/sum positive LE-Rn J/cm2 ', &
   ledger,old%max_abs_combined_residual_j_cm2,interval_le_over_rn_j
 if(nhours/=nrecords)stop 3
end program
