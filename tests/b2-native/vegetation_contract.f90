program vegetation_contract
 use iso_fortran_env,only:real64,int64
 use mod_b2_vegetation_root_composition
 use mod_process_hydraulic_view
 use mod_root_water_uptake_process
 use mod_root_micro_de_willigen_process
 use mod_root_micro_matric_flux_table
 use mod_bartholomeus_runtime_input
 use mod_bartholomeus_factor_provider
 use mod_b2_wofost_parameter_packet
 use mod_wofost_rate_parameters
 use mod_wofost_emergence_initialization
 use mod_wofost_crop_owner_state
 use mod_fmr_wofost_crop_transaction
 use mod_crop_root_depth_rate_owner
 use mod_crop_adaptive_root_profile_owner
 use mod_wofost_rate_table
 use mod_b2_accepted_crop_root_binding
 use mod_b2_grass_owner_packet
 use mod_b2_micro_root_packet
 use mod_b110_default_mvg_provider
 implicit none
 type(b2_vegetation_root_configuration_t)::c,c_saved
 type(b2_root_environment_t)::environment,unprepared
 type(b2_vegetation_root_diagnostics_t)::d_reference,d_prepared
 real(real64)::potentials(3)=[0d0,.01d0,.3d0]
 integer::trial
 integer(int64)::public_words(14)
 type(process_hydraulic_view_t)::h
 type(root_water_uptake_flux_result_t)::f,f2
 type(micro_de_willigen_result_t)::expected
 real(real64)::samples(MICRO_TABLE_POINTS),t(2),stress(2)
 real(real64),allocatable::factors(:)
 integer::i,s
 type(wofost_rate_parameter_bundle_t)::rates
 type(wofost_rate_scalar_parameters_t)::scalars
 character(1024)::packet
 type(wofost_crop_owner_state_t)::owner
 type(fmr_wofost_crop_transaction_state_t)::crop
 type(fmr_wofost_crop_transaction_parameters_t)::crop_parameters
 type(crop_root_depth_rate_parameters_t)::depth
 type(adaptive_root_profile_configuration_t)::profile
 type(b2_vegetation_root_configuration_t)::bound
 type(b110_default_mvg_parameters_t)::hydraulics
 type(b2_vegetation_root_configuration_t)::from_packet
 type(b2_vegetation_root_configuration_t)::macro
 type(b2_vegetation_root_diagnostics_t)::root_diagnostic
 real(real64)::cofgen(24,2)
 ! Actual Helsinki grass microscopic scalar parameters; hydraulic tables and
 ! root state here are deliberately manufactured, not an observed grass run.
 c%drought_switch=3;c%rooted_nodes=2
 c%micro%root_radius_cm=.0075d0;c%micro%root_conductance_cm_per_day=3.5d-5
 c%micro%stem_a0_per_day=3.1844d-5;c%micro%stem_a1_per_cm=.00017768d0
 c%micro%half_leaf_pressure_cm=16000d0;c%micro%campbell_exponent=5
 c%micro%pressure_tolerance_cm=1d-6;c%micro%newton_tolerance_cm=1d-5
 c%micro%residual_tolerance_cm_per_day=.0001d0;c%micro%max_iterations=500
 c%micro%oxygen_mode=1;c%micro%reduction_mode=1
 allocate(c%tables(2));samples=.01d0
 do i=1,2
  call build_micro_matric_flux_table(samples,.01d0,.01d0,c%tables(i),s)
  if(s/=MICRO_TABLE_OK)error stop 1
 enddo
 c%dz_cm=[10d0,10d0];c%root_length_density_cm_cm3=[.5d0,.25d0]
 h%active_nodes=2;h%pressure_head=[-100d0,-200d0];h%water_content=[.3d0,.3d0];t=15
 call evaluate_b2_vegetation_roots(c,h,t,.3d0,f,s)
 if(s/=B2_ROOT_OK)error stop 2
 stress=1
 call evaluate_micro_de_willigen(c%micro,h%pressure_head,c%dz_cm,c%root_length_density_cm_cm3,stress,2,.3d0,c%tables,expected)
 if(expected%status/=MICRO_DW_OK)error stop 3
 if(any(f%root_extraction_sink/=expected%root_extraction_sink))error stop 4
 call evaluate_b2_vegetation_roots(c,h,t,.3d0,f2,s)
 if(s/=B2_ROOT_OK.or.any(f2%root_extraction_sink/=f%root_extraction_sink))error stop 5
 ! Existing Bartho native factor owner: a nonzero respiratory demand with
 ! saturated gas porosity exercises zero activity INSIDE microscopic solve.
 c%oxygen_switch=2
 allocate(c%oxygen_soil%soil(2))
 do i=1,2
  c%oxygen_soil%soil(i)%saturated_water_content=.4d0
  c%oxygen_soil%soil(i)%percent_org_mat=5;c%oxygen_soil%soil(i)%percent_sand=50
  c%oxygen_soil%soil(i)%soil_density=1300;c%oxygen_soil%soil(i)%depth_m=.1d0
  c%oxygen_soil%soil(i)%waterfilm_capac_term=.001d0
  c%oxygen_soil%soil(i)%waterfilm_n_minus_1=.5d0;c%oxygen_soil%soil(i)%waterfilm_m_plus_1=1.333333333d0
  c%oxygen_soil%soil(i)%waterfilm_alpha_per_pa=.0001d0;c%oxygen_soil%soil(i)%waterfilm_gen_n=1.5d0
  c%oxygen_soil%soil(i)%diffusivity%term1=.01d0;c%oxygen_soil%soil(i)%diffusivity%exponent=3
  c%oxygen_soil%soil(i)%diffusivity%gfp100=.1d0
 enddo
 c%oxygen_crop%c_mroot=.001d0;c%oxygen_crop%f_senes=1;c%oxygen_crop%q10_root=2
 c%oxygen_crop%specific_resp_humus=.0016d0;c%oxygen_crop%q10_microbial=2.8d0
 c%oxygen_crop%microbial_shape_m=.2d0;c%oxygen_crop%root_shape_m=.2d0
 c%oxygen_crop%root_radius_m=.000075d0;c%oxygen_crop%max_resp_factor=1
 c%w_root_kg_m=[1d0/383571,1d0/383571];c%w_root_z0_kg_m3=[1d0,1d0]
 c%atmospheric_oxygen_kg_m3=.28d0
 h%water_content=.4d0
 call evaluate_b2_vegetation_roots(c,h,t,.3d0,f,s,factors)
 if(s/=B2_ROOT_OK)then
  print *, 'OXYGEN_STATUS',s
  error stop 6
 endif
 call evaluate_micro_de_willigen(c%micro,h%pressure_head,c%dz_cm,c%root_length_density_cm_cm3,factors,2,.3d0,c%tables,expected)
 if(expected%status/=MICRO_DW_OK)error stop 7
 if(any(f%root_extraction_sink/=expected%root_extraction_sink))error stop 8
 print *, 'OXYGEN_FACTORS ',factors,' UPTAKE ',f%actual_uptake_total
 ! Prepared oxygen and invocation-local exact MFP memo retain a fresh native
 ! potential-dependent uptake; exact stale environment dependencies refuse.
 h%water_content=.3d0
 call prepare_b2_root_environment(c,h,t,environment,s)
 if(s/=B2_ROOT_OK)error stop 60
 do trial=1,size(potentials)
  call evaluate_b2_vegetation_roots(c,h,t,potentials(trial),f,s,diagnostics=d_reference)
  if(s/=B2_ROOT_OK)error stop 61
  call evaluate_b2_vegetation_roots(c,h,t,potentials(trial),f2,s,diagnostics=d_prepared,environment=environment)
  if(s/=B2_ROOT_OK.or.any(f%root_extraction_sink/=f2%root_extraction_sink))error stop 62
  if(any(d_reference%oxygen_factor/=d_prepared%oxygen_factor))error stop 63
  if(d_reference%drought_loss/=d_prepared%drought_loss.or.d_reference%oxygen_loss/=d_prepared%oxygen_loss)error stop 64
  if(any(transfer(f%root_extraction_sink,[0_int64],size(f%root_extraction_sink))/= &
         transfer(f2%root_extraction_sink,[0_int64],size(f2%root_extraction_sink))))error stop 164
  if(transfer(f%actual_uptake_total,0_int64)/=transfer(f2%actual_uptake_total,0_int64))error stop 165
  if(any(transfer(d_reference%potential_root_sink,[0_int64],size(d_reference%potential_root_sink))/= &
         transfer(d_prepared%potential_root_sink,[0_int64],size(d_prepared%potential_root_sink))))error stop 166
  if(any(transfer(d_reference%root_sink_reduction,[0_int64],size(d_reference%root_sink_reduction))/= &
         transfer(d_prepared%root_sink_reduction,[0_int64],size(d_prepared%root_sink_reduction))))error stop 167
  if(any(transfer(d_reference%oxygen_factor,[0_int64],size(d_reference%oxygen_factor))/= &
         transfer(d_prepared%oxygen_factor,[0_int64],size(d_prepared%oxygen_factor))))error stop 168
  if(any(transfer([d_reference%drought_loss,d_reference%oxygen_loss,d_reference%frost_loss, &
                  d_reference%drought_factor],[0_int64],4)/= &
         transfer([d_prepared%drought_loss,d_prepared%oxygen_loss,d_prepared%frost_loss, &
                  d_prepared%drought_factor],[0_int64],4)))error stop 169
  if(d_reference%source_clipped_reduction.neqv.d_prepared%source_clipped_reduction)error stop 170
  public_words(1:2)=transfer(f%root_extraction_sink,public_words(1:2))
  public_words(3)=transfer(f%actual_uptake_total,0_int64)
  public_words(4:5)=transfer(d_reference%potential_root_sink,public_words(4:5))
  public_words(6:7)=transfer(d_reference%root_sink_reduction,public_words(6:7))
  public_words(8:9)=transfer(d_reference%oxygen_factor,public_words(8:9))
  public_words(10:13)=transfer([d_reference%drought_loss,d_reference%oxygen_loss, &
   d_reference%frost_loss,d_reference%drought_factor],public_words(10:13))
  public_words(14)=merge(1_int64,0_int64,d_reference%source_clipped_reduction)
  print '(a,i0,1x,14(z16.16,1x))','PREPARED_PUBLIC_WORDS ',trial,public_words
 enddo
 if(maxval(d_reference%oxygen_factor)<=0.or.f2%actual_uptake_total<=0)error stop 67
 print *, 'PREPARED_AEROBIC_FACTOR_AND_UPTAKE',d_reference%oxygen_factor,f2%actual_uptake_total
 call evaluate_b2_vegetation_roots(c,h,t,.3d0,f2,s,environment=unprepared)
 if(s/=B2_ROOT_INVALID.or.allocated(f2%root_extraction_sink))error stop 65
 h%pressure_head(1)=-101
 call stale_environment_refused()
 h%pressure_head(1)=-100;h%water_content(1)=.31d0
 call stale_environment_refused()
 h%water_content=.3d0;t(1)=16
 call stale_environment_refused()
 t=15;c_saved=c;c%w_root_z0_kg_m3(1)=2
 call stale_environment_refused()
 c=c_saved;c%oxygen_crop%max_resp_factor=.9d0
 call stale_environment_refused()
 c=c_saved;c%oxygen_soil%soil(1)%diffusivity%term1=.02d0
 call stale_environment_refused()
 c=c_saved;c%atmospheric_oxygen_kg_m3=.27d0
 call stale_environment_refused()
 c=c_saved;c%waterfilm_mode=-77
 call stale_environment_refused()
 c=c_saved;c%root_length_density_cm_cm3(1)=.6d0
 call stale_environment_refused()
 c=c_saved;c%dz_cm(1)=11
 call stale_environment_refused()
 c=c_saved;h%water_content=.4d0
 print '(a)','B2_PREPARED_ROOT_ENVIRONMENT_PARITY_AND_STALE_REFUSAL=PASS'
 print '(a)','B2_PREPARED_MICRO_LOOKUP_PUBLIC_WORD_PARITY=PASS'
 ! The original MICRO source refuses SWFROST=1: preparation cannot bypass it.
 c%frost_switch=1;t=[-1d0,1d0]
 call evaluate_b2_vegetation_roots(c,h,t,.3d0,f,s)
 if(s/=B2_ROOT_UNSUPPORTED.or.allocated(f%root_extraction_sink))error stop 171
 call evaluate_b2_vegetation_roots(c,h,t,.3d0,f2,s,environment=environment)
 if(s/=B2_ROOT_UNSUPPORTED.or.allocated(f2%root_extraction_sink))error stop 172
 c%frost_switch=0;t=15
 print '(a)','B2_MICRO_COLD_FROST_SOURCE_REFUSAL_UNCHANGED=PASS'

 c%frost_switch=1
 call evaluate_b2_vegetation_roots(c,h,t,.3d0,f,s)
 if(s/=B2_ROOT_UNSUPPORTED.or.allocated(f%root_extraction_sink))error stop 9
 c%frost_switch=0;c%drought_switch=2
 call evaluate_b2_vegetation_roots(c,h,t,.3d0,f,s)
 if(s/=B2_ROOT_UNSUPPORTED)error stop 10
 if(command_argument_count()>0)then
  call get_command_argument(1,packet)
  call read_b2_wofost_rate_packet(trim(packet),rates,s)
  if(s/=0.or..not.rates%ready())error stop 11
  scalars=rates%scalar_view()
  if(.not.scalars%grass_development)error stop 12
  if(scalars%conversion_efficiency_root/=.694d0.or.scalars%diffuse_extinction_coefficient/=.6d0)error stop 13
  call initialize_wofost_emergence_owner(875d0,rates,owner,s)
  if(s/=WOFOST_EMERGENCE_INIT_OK)error stop 14
  depth%initial_root_depth_cm=20;depth%maximum_root_depth_cm=30;depth%maximum_daily_extension_cm=1
  depth%negligible_transpiration=1d-10
  profile%adaptation%growth_adaptation_fraction=1;profile%adaptation%death_adaptation_fraction=1
  profile%adaptation%minimum_root_biomass_per_cm=1;profile%adaptation%specific_root_length_m_per_kg=383571
  profile%maximum_root_depth_cm=30;profile%ztop_cm=[0d0,-10d0,-20d0]
  profile%zbot_cm=[-10d0,-20d0,-30d0];profile%dz_cm=[10d0,10d0,10d0]
  call construct_wofost_rate_table([0d0,1d0],[1d0,0d0],profile%initial_density,s)
  if(s/=WOFOST_RATE_TABLE_OK)error stop 15
  call initialize_fmr_wofost_crop_transaction_state(owner,crop,s,enable_potential_shadow=.true., &
   root_depth_parameters=depth,root_profile_configuration=profile)
  if(s/=FMR_WOF38_OK.or..not.crop%ready())error stop 16
  call bind_b2_accepted_adaptive_crop_roots(crop,c,profile%dz_cm,2,383571d0,bound,s)
  if(s/=B2_ROOT_OK)error stop 17
  if(size(bound%root_cumulative_fraction)/=3.or.size(bound%root_length_density_cm_cm3)/=3)error stop 18
  if(bound%root_length_density_cm_cm3(3)/=0.or.sum(bound%root_length_density_cm_cm3)<=0)error stop 19
  if(any(bound%w_root_kg_m/=1d0/383571))error stop 20
  print *, 'SOURCE_EMERGENCE_ROOT_BIOMASS ',owner%biomass%root_biomass,' LRV ',bound%root_length_density_cm_cm3
  print '(a)','ACTUAL_HELSINKI_GRASS_PARAMETER_PACKET=PASS'
  if(command_argument_count()>1)then
   call get_command_argument(2,packet)
   call read_b2_grass_owner_packet(trim(packet),rates,[10d0,10d0,10d0],crop_parameters,crop,s)
   if(s/=0.or..not.crop_parameters%ready().or..not.crop%ready())error stop 21
   call bind_b2_accepted_adaptive_crop_roots(crop,c,[10d0,10d0,10d0],2,383571d0,bound,s)
   if(s/=B2_ROOT_OK)error stop 22
   print '(a)','ACTUAL_HELSINKI_GRASS_OWNER_CONSTRUCTION=PASS'
  endif
  if(command_argument_count()>2)then
   cofgen=0
   do i=1,2
    cofgen(1,i)=.05d0;cofgen(2,i)=.45d0;cofgen(3,i)=10d0;cofgen(4,i)=.01d0
    cofgen(5,i)=.5d0;cofgen(6,i)=1.5d0;cofgen(7,i)=1d0-1d0/1.5d0
    cofgen(8,i)=cofgen(4,i);cofgen(10,i)=cofgen(3,i);cofgen(11,i)=.999d0
    cofgen(12,i)=.99d0*cofgen(3,i);cofgen(22,i)=-1d6;cofgen(23,i)=1d-12
   enddo
   call initialize_b110_default_mvg_parameters(hydraulics,cofgen)
   call get_command_argument(3,packet)
   call read_b2_micro_root_packet(trim(packet),hydraulics,[10d0,10d0],0,from_packet,s)
   if(s/=0)error stop 23
   if(from_packet%micro%root_radius_cm/=.0075d0.or.from_packet%micro%half_leaf_pressure_cm/=16000d0)error stop 24
   if(from_packet%oxygen_crop%microbial_shape_m/=.9d0)error stop 25
   print '(a)','ACTUAL_HELSINKI_GRASS_MICRO_PARAMETER_PACKET=PASS'
  endif
 endif
 macro%drought_switch=1;macro%rooted_nodes=2;macro%frost_switch=1
 macro%feddes%active_nodes=2;macro%feddes%hlim3h=-200;macro%feddes%hlim3l=-800;macro%feddes%hlim4=-8000
 macro%feddes%adcrh=.5d0;macro%feddes%adcrl=.1d0
 macro%feddes_request%rooted_nodes=2;macro%feddes_request%cumulative_root_fraction=[0d0,.5d0,1d0]
 t=[-1d0,1d0]
 call evaluate_b2_vegetation_roots(macro,h,t,.3d0,f,s,diagnostics=root_diagnostic)
 if(s/=B2_ROOT_OK.or.f%root_extraction_sink(1)/=0d0.or.f%root_extraction_sink(2)<=0)error stop 26
 if(root_diagnostic%frost_loss<=0)error stop 27
 macro%drought_switch=0;macro%rooted_nodes=0
 call evaluate_b2_vegetation_roots(macro,h,t,0d0,f,s)
 if(s/=B2_ROOT_OK.or.any(f%root_extraction_sink/=0d0))error stop 28
 print '(a)','B2_VEGETATION_MACRO_FROST_AND_BARE=PASS'
 print '(a)','B2_VEGETATION_COMPOSITION=PASS'
contains
 subroutine stale_environment_refused()
  call evaluate_b2_vegetation_roots(c,h,t,.3d0,f2,s,environment=environment)
  if(s/=B2_ROOT_INVALID.or.allocated(f2%root_extraction_sink))error stop 66
 end subroutine
end program
