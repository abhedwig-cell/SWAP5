! Native experimental chronological B2 application. No public run_water dispatch.
program b2_native
 use iso_fortran_env,only:real64,int64,int8,iostat_end
 use ieee_arithmetic,only:ieee_is_finite
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_b110_source_sink_provider
 use mod_b110_surface_evaporation_capacity_provider
 use mod_surface_evaporation_capacity_contract,only:surface_evaporation_capacity_provider_t
 use mod_b2_darcian_surface_capacity_provider
 use mod_reference_richards_legacy_binding
 use mod_b2_shared_surface_energy
 use mod_b2_coupled_interval
 use mod_b2_interval_state
 use mod_b2_restart_file
 use mod_soil_energy08
 use mod_linear_mixture_sensible_storage
 use mod_restricted_soil_temperature,only:initialize_soil_temperature_from_texture,evaluate_soil_temperature_material
 use mod_soil_temperature_contract,only:soil_temperature_parameters_t,SOIL_TEMP_OK
 use mod_wofost_rate_table
 use mod_crop_root_profile_static
 implicit none
 type(soil_water_parameter_set_t),target::geometry
 type(b110_default_mvg_parameters_t),target::hp
 type(b110_default_mvg_provider_t),target::hyd
 type(b110_source_sink_provider_t),target::source
 class(surface_evaporation_capacity_provider_t),allocatable::capacity
 type(reference_richards_legacy_solver_t)::solver
 type(reference_richards_legacy_workspace_t)::workspace
 type(soil_water_solve_request_t)::request
 type(b2_surface_request_t)::atmosphere
 type(soil_energy08_request_t)::heat
 type(soil_temperature_parameters_t)::thermal
 type(wofost_rate_table_t)::roots
 type(b2_interval_state_t)::state,candidate
 type(b2_interval_result_t)::result
 real(real64),allocatable,target::drain(:,:),zero(:)
 real(real64),allocatable::cof(:,:),sand(:),silt(:),clay(:),organic(:),sat(:),h0(:),t0(:),theta0(:)
 real(real64),allocatable::kk(:),cc(:),dk(:),capacity_heat(:),conductivity(:),xb(:),yb(:),zbottom(:)
 real(real64)::rootdepth,cofred,cap_lai,rsc,width,attenuation,d,z0m,z0h,fm,fh,uh,kh
 real(real64)::start_s,duration_s,air,q,pressure,sw,lw,rain,wind,zref,height,lai,cover,blh,rain_t
 real(real64)::maxstep,seconds,end_s,expected_start,delta,s0,tc0,spev,saev,solid,old_time
 real(real64)::component_le(3),root_gas_j_m2
 real(real64),parameter::cg=.001212d0,cw=4.18d0
 integer::n,nforcing,nknots,unit,forcing_unit,ledger,profiles,status,ios,i,j,record,retries,statunit,parameter_unit
 integer(int64)::before
 logical::ok,restarting
 character(2048)::case_path,forcing_path,out,restart_path,arg
 character(32)::capacity_mode,transfer_mode
 character(160)::configuration_words
 integer(int64)::configuration_fingerprint
 real(real64)::actual_ra,actual_rb,actual_rf
 character(128)::magic,label
 character(64)::identity
 call get_command_argument(1,case_path);call get_command_argument(2,forcing_path);call get_command_argument(3,out)
 call get_command_argument(4,arg);maxstep=900
 if(len_trim(arg)>0)then
  read(arg,*,iostat=ios)maxstep
  if(ios/=0)error stop 'invalid maxstep argument'
 endif
 if(len_trim(case_path)==0.or.len_trim(forcing_path)==0.or.len_trim(out)==0)error stop 'usage: b2_native CASE FORCING NEW_OUTPUT [maxstep_seconds] [restart]'
 if(.not.ieee_is_finite(maxstep).or.maxstep<5.or.maxstep>3600)error stop 'maxstep must be5..3600 seconds'
 call get_command_argument(5,restart_path);restarting=len_trim(restart_path)>0.and.trim(restart_path)/='-'
 call get_command_argument(6,capacity_mode)
 if(len_trim(capacity_mode)==0)capacity_mode='arithmetic'
 if(trim(capacity_mode)/='arithmetic'.and.trim(capacity_mode)/='darcian')error stop 'capacity_mode must be arithmetic or darcian'
 call get_command_argument(7,transfer_mode)
 if(len_trim(transfer_mode)==0)transfer_mode='neutral'
 if(trim(transfer_mode)/='neutral'.and.trim(transfer_mode)/='rsl')error stop 'transfer_mode must be neutral or rsl'
 configuration_fingerprint=0
 if(trim(capacity_mode)/='arithmetic'.or.trim(transfer_mode)/='neutral')then
  configuration_words='B2-PHYSICAL-ROUTES-V2:'//trim(capacity_mode)//':'//trim(transfer_mode)
  ! Corrected MO flux-to-scale conversion is a different experimental physical
  ! route. An old ustar**2 RSL checkpoint must not silently enter ustar**3.
  if(trim(transfer_mode)=='rsl')configuration_words= &
   'B2-PHYSICAL-ROUTES-V3-MO-FLUX-U3:'//trim(capacity_mode)//':'//trim(transfer_mode)
  configuration_fingerprint=b2_crc64(transfer(configuration_words,[0_int8],len(configuration_words)))
 endif
 ! NEW_OUTPUT is an existing caller-created directory. This new file prevents overwrite.
 open(newunit=statunit,file=trim(out)//'/run_status.txt',status='new',action='write',iostat=ios)
 if(ios/=0)error stop 'NEW_OUTPUT must exist and contain no prior run_status.txt'
 write(statunit,'(a)')'INCOMPLETE_EXPERIMENTAL_NOT_QUALIFIED';close(statunit)
 open(newunit=unit,file=trim(case_path),status='old',action='read',iostat=ios)
 if(ios/=0)error stop 'cannot read case'
 read(unit,'(a)',iostat=ios)magic
 if(ios/=0.or.trim(magic)/='SWAP5_B2_CALORIC_CASE_V1')error stop 'case schema'
 read(unit,*,iostat=ios)identity
 if(ios/=0)error stop 'case identity'
 read(unit,*,iostat=ios)n,nforcing,nknots
 if(ios/=0.or.n<2.or.n>100000.or.nforcing<1.or.nforcing>1000000.or.nknots<2.or.nknots>10000)error stop 'case dimensions'
 read(unit,*,iostat=ios)s0,tc0,spev,saev
 if(ios/=0)error stop 'case initial storage'
 read(unit,*,iostat=ios)rootdepth,cofred,cap_lai,rsc,width,attenuation
 if(ios/=0)error stop 'case canopy parameters'
 if(min(rootdepth,cofred,cap_lai,rsc,width,attenuation)<=0)error stop 'positive physical parameters required'
 atmosphere%root_parameters%active_nodes=n
 read(unit,*,iostat=ios)atmosphere%root_parameters%hlim3h,atmosphere%root_parameters%hlim3l, &
 atmosphere%root_parameters%hlim4,atmosphere%root_parameters%adcrh,atmosphere%root_parameters%adcrl
 if(ios/=0)error stop 'case Feddes'
 allocate(xb(nknots),yb(nknots))
 do i=1,nknots
  read(unit,*,iostat=ios)xb(i),yb(i)
  if(ios/=0)error stop 'case root knots'
 enddo
 call construct_wofost_rate_table(xb,yb,roots,status)
 if(status/=0)error stop 'native root table rejected'
 geometry%active_nodes=n;geometry%parameter_set_id=1
 allocate(geometry%z(n),geometry%dz(n),geometry%node_distance(n),zbottom(n),cof(24,n), &
 sand(n),silt(n),clay(n),organic(n),sat(n),h0(n),t0(n),theta0(n),kk(n),cc(n),dk(n),capacity_heat(n),conductivity(n))
 cof=0
 do i=1,n
  read(unit,*,iostat=ios)geometry%dz(i),h0(i),t0(i),sand(i),silt(i),clay(i),organic(i), &
   cof(1,i),cof(2,i),cof(4,i),cof(6,i),cof(5,i),cof(3,i)
  if(ios/=0)error stop 'case soil row'
  if(.not.all(ieee_is_finite([geometry%dz(i),h0(i),t0(i),cof(1:6,i)])))error stop 'nonfinite soil input'
  if(geometry%dz(i)<=0.or.cof(6,i)<=1.or.cof(4,i)<=0.or.cof(3,i)<=0)error stop 'invalid hydraulic parameters'
  cof(7,i)=1-1/cof(6,i);cof(8,i)=cof(4,i);cof(10,i)=cof(3,i);cof(11,i)=.999d0
  cof(12,i)=.99d0*cof(3,i);cof(22,i)=-1d6;cof(23,i)=1d-12
  sat(i)=cof(2,i)
  zbottom(i)=-sum(geometry%dz(:i));geometry%z(i)=zbottom(i)+geometry%dz(i)/2
  if(i==1)then
   geometry%node_distance(i)=geometry%dz(i)/2
  else
   geometry%node_distance(i)=(geometry%dz(i-1)+geometry%dz(i))/2
  endif
 enddo
 read(unit,*,iostat=ios)arg
 if(ios/=iostat_end)error stop 'unexpected trailing case content'
 close(unit)
 call materialize_static_root_profile(roots,zbottom,rootdepth,rootdepth,atmosphere%root_request%rooted_nodes, &
 atmosphere%root_request%cumulative_root_fraction,status)
 if(status/=0)error stop 'native root profile rejected'
 call initialize_b110_default_mvg_parameters(hp,cof)
 call bind_b110_default_mvg_provider(hyd,hp,maxstep/86400d0)
 call hyd%evaluate(h0,theta0,kk,cc,dk)
 call initialize_soil_temperature_from_texture(geometry%dz,geometry%node_distance,sat,sand,silt,clay,organic,thermal,status)
 if(status/=SOIL_TEMP_OK)error stop 'native texture thermal material rejected'
 call evaluate_soil_temperature_material(thermal,theta0,capacity_heat,conductivity,status)
 if(status/=SOIL_TEMP_OK)error stop 'initial native DeVries rejected'
 allocate(heat%material(n),heat%dz(n),heat%water0(n),heat%water1(n),heat%temperature0(n),heat%conductance(n-1))
 allocate(heat%water_face(n+1),heat%gas_face(n+1),heat%water_in(n),heat%water_out(n),heat%gas_in(n),heat%gas_out(n))
 allocate(heat%water_source_t(n),heat%gas_source_t(n),heat%water_source_available(n),heat%gas_source_available(n))
 do i=1,n
  solid=capacity_heat(i)-cw*theta0(i)-cg*(sat(i)-theta0(i))
  call initialize_linear_mixture_sensible_storage_parameters(sat(i),solid,cw,cg,0d0,heat%material(i),status)
  if(status/=0)error stop 'native heat inventory parameters rejected'
 enddo
 heat%dz=geometry%dz;heat%water_face=0;heat%gas_face=0;heat%water_in=0;heat%water_out=0
 heat%gas_in=0;heat%gas_out=0;heat%water_source_t=0;heat%gas_source_t=0
 heat%water_source_available=.false.;heat%gas_source_available=.false.
 heat%heat_available=.true.;heat%contact_available=.true.;heat%contact=0;heat%contact_t=0
 heat%water_boundary_t=tc0;heat%gas_boundary_t=tc0
 allocate(drain(1,n),zero(n));drain=0;zero=0
 call bind_b110_source_sink_provider(source,drain,zero,zero)
 if(trim(capacity_mode)=='arithmetic')then
  allocate(b110_surface_evaporation_capacity_provider_t::capacity)
  select type(capacity)
  type is(b110_surface_evaporation_capacity_provider_t)
   call bind_b110_surface_evaporation_capacity_provider(capacity,geometry,hp,1,.false.,.false.,ok)
  end select
 else
  allocate(b2_darcian_surface_capacity_provider_t::capacity)
  select type(capacity)
  type is(b2_darcian_surface_capacity_provider_t)
   call bind_b2_darcian_surface_capacity_provider(capacity,geometry,hp,.false.,.false.,ok)
  end select
 endif
 if(.not.ok)error stop 'native capacity bind rejected'
 open(newunit=parameter_unit,file=trim(out)//'/capacity_mode.txt',status='new',action='write')
 write(parameter_unit,'(a)')trim(capacity_mode);close(parameter_unit)
 request%parameters=>geometry;request%evaluation%constitutive=>hyd;request%evaluation%source_sink=>source
 request%boundary%bottom_mode=7
 request%numerical%max_iterations=100;request%numerical%max_backtracking=20
 request%numerical%conductivity_mean_method=1;request%numerical%min_step_duration=5d0/86400d0
 request%numerical%compartment_balance_tolerance=1d-9;request%numerical%total_balance_tolerance=1d-9
 request%numerical%head_abs_tolerance=1d-7;request%numerical%head_rel_tolerance=1d-7;request%numerical%ponding_tolerance=1d-10
 state%identity=identity;state%water%active_nodes=n;state%water%pressure_head=h0;state%water%water_content=theta0
 state%water%groundwater_level=-10000;state%soil_temperature_c=t0
 state%canopy_storage_mm=s0;state%canopy_temperature_c=tc0;state%boesten%spev=spev;state%boesten%saev=saev
 state%configuration_fingerprint=configuration_fingerprint
 if(.not.validate_b2_interval_state(state))error stop 'initial accepted state invalid'
 if(restarting)then
  call read_b2_restart(trim(restart_path),identity,state,status,configuration_fingerprint)
  if(status/=0)error stop 'restart identity or format rejected'
  if(state%water%active_nodes/=n)error stop 'restart geometry differs'
 endif
 atmosphere%experimental_enabled=.true.;atmosphere%caloric_mode=.true.;atmosphere%caloric_inputs_available=.true.
 atmosphere%boesten_parameters%cofred=cofred
 open(newunit=forcing_unit,file=trim(forcing_path),status='old',action='read',iostat=ios)
 if(ios/=0)error stop 'forcing unavailable'
 read(forcing_unit,'(a)',iostat=ios)magic
 if(ios/=0.or.trim(magic)/='SWAP5_B2_CALORIC_FORCING_V1')error stop 'forcing schema'
 open(newunit=ledger,file=trim(out)//'/intervals.csv',status='new',action='write')
 write(ledger,'(a)')'timestamp,start_seconds,seconds,rain_mm,EIC_mm,dew_mm,soil_mm,potential_transpiration_mm,transpiration_mm,storage_mm,Rn_W_m2,H_W_m2,LE_W_m2,G_W_m2,vapor_enthalpy_air_W_m2,water_residual_mm,whole_storage_J_m2,whole_external_J_m2,whole_residual_J_m2,top_flux_cm_day,bottom_flux_cm_day,canopy_T_C,soil_skin_T_C,dry_leaf_T_C,iterations,retries,Tnode_C,node_q_kg_kg,ra_s_m,rb_s_m,rf_s_m,Rn_wet_W_m2,Rn_dry_W_m2,Rn_soil_W_m2,H_wet_W_m2,H_dry_W_m2,H_soil_W_m2,LE_wet_signed_W_m2,LE_dry_W_m2,LE_soil_signed_W_m2,boesten_SPEV_cm,boesten_SAEV_cm,root_endpoint_mismatch_mm,heat_interface_mismatch_W_m2,root_enthalpy_mismatch_W_m2,top_liquid_mismatch_W_m2,top_liquid_W_m2,root_liquid_W_m2,mean_wet_fraction,air_C,air_q_kg_kg,pressure_Pa,air_density_kg_m3,top_gas_energy_J_m2,bottom_gas_energy_J_m2,root_replacement_gas_J_m2,rain_T_C,canopy_capacity_mm,cover,LAI,wind_m_s,zref_m,canopy_height_m,BLH_m,rain_enthalpy_J_m2,bottom_conduction_J_m2,bottom_liquid_J_m2,gas_external_J_m2'
 open(newunit=profiles,file=trim(out)//'/profiles.csv',status='new',action='write')
 write(profiles,'(a)')'time_seconds,node,H_cm,theta,T_C,root_sink_cm_day'
 ! Initial accepted profile and caloric parameters make stock0 independently auditable.
 do i=1,n
  write(profiles,'(es24.16,",",i0,4(",",es24.16))')state%time_seconds,i,state%water%pressure_head(i), &
   state%water%water_content(i),state%soil_temperature_c(i),0d0
 enddo
 open(newunit=parameter_unit,file=trim(out)//'/parameters.csv',status='new',action='write')
 write(parameter_unit,'(a)')'node,dz_cm,theta_sat,solid_cp_J_cm3_K,liquid_cp_J_cm3_K,gas_cp_J_cm3_K,sand,silt,clay,organic'
 do i=1,n
  write(parameter_unit,'(i0,9(",",es24.16))')i,geometry%dz(i),heat%material(i)%theta_sat, &
   heat%material(i)%solid_heat_capacity_j_cm3_k,heat%material(i)%liquid_heat_capacity_j_cm3_k, &
   heat%material(i)%gas_heat_capacity_j_cm3_k,sand(i),silt(i),clay(i),organic(i)
 enddo
 close(parameter_unit)
 open(newunit=parameter_unit,file=trim(out)//'/initial_state.csv',status='new',action='write')
 write(parameter_unit,'(a)')'time_seconds,canopy_storage_mm,canopy_T_C,boesten_SPEV_cm,boesten_SAEV_cm,pond_cm,gwl_cm,accepted_steps'
 write(parameter_unit,'(7(es24.16,","),i0)')state%time_seconds,state%canopy_storage_mm,state%canopy_temperature_c, &
 state%boesten%spev,state%boesten%saev,state%water%ponding_depth,state%water%groundwater_level,state%accepted_steps
 close(parameter_unit)
 expected_start=-1
 do record=1,nforcing
  read(forcing_unit,*,iostat=ios)label,start_s,duration_s,air,q,pressure,sw,lw,rain,wind,zref,height,lai,cover,blh,rain_t
  if(ios/=0)error stop 'forcing row malformed or missing'
  if(.not.all(ieee_is_finite([start_s,duration_s,air,q,pressure,sw,lw,rain,wind,zref,height,lai,cover,blh,rain_t])))error stop 'nonfinite forcing'
  if(duration_s<=0.or.start_s<0.or.rain<0.or.wind<=0.or.height<=0.or.lai<=0.or.cover<=0.or.cover>=1)error stop 'forcing domain'
  if(trim(transfer_mode)=='neutral')then
   if(zref<2*height.or.zref>.1d0*blh)error stop 'forcing reference height outside declared transfer screen'
  else
   if(zref<height)error stop 'actual meteorological reference must be above the canopy'
  endif
  if(expected_start>=0)then
   if(abs(start_s-expected_start)>1d-6)error stop 'forcing is not contiguous'
  endif
  expected_start=start_s+duration_s;end_s=expected_start
  if(end_s<=state%time_seconds+1d-7)cycle
  if(state%time_seconds<start_s-1d-7.or.state%time_seconds>=end_s)error stop 'restart does not align with forcing'
  d=2*height/3;z0m=.123d0*height;z0h=.1d0*z0m
  fm=log((zref-d)/z0m);fh=log((zref-d)/z0h)
  uh=wind*log((height-d)/z0m)/fm;kh=.16d0*wind*(height-d)/fm
  atmosphere%ra=fm*fh/(.16d0*wind)
   ! Lhomme et al. (2015), Appendix B Eq.(B2), exp(-alpha_w/2).
   ! https://hess.copernicus.org/articles/19/3287/2015/hess-19-3287-2015.pdf
   ! Previous exp(-attenuation) runs are retained as a superseded control.
   atmosphere%rb=attenuation*sqrt(width/uh)/(4*.005d0*(1-exp(-attenuation/2))*lai)
  atmosphere%rf=height*exp(attenuation)/(attenuation*kh)*(exp(-attenuation*.01d0/height)-exp(-attenuation*(d+z0m)/height))
  atmosphere%stomatal=rsc/(lai/(.3d0*lai+1.2d0))
  atmosphere%air_c=air;atmosphere%air_q=q;atmosphere%pressure_pa=pressure
  atmosphere%air_density=pressure/(287.05d0*(air+273.15d0)*(1+.609133d0*q))
  atmosphere%sw_down=sw;atmosphere%lw_down=lw;atmosphere%cover=cover;atmosphere%lai=lai
  atmosphere%canopy_capacity_mm=cap_lai*lai;atmosphere%rain_temperature_c=rain_t
  atmosphere%dynamic_transfer=trim(transfer_mode)=='rsl'
  atmosphere%transfer_parameters%height_m=height
  atmosphere%transfer_parameters%reference_height_m=zref
  atmosphere%transfer_parameters%source_height_m=(2d0/3+.123d0)*height
  atmosphere%transfer_parameters%wind_m_s=wind
  atmosphere%transfer_parameters%lai=lai
  atmosphere%transfer_parameters%leaf_width_m=width
  atmosphere%transfer_parameters%blh_m=blh
  do while(state%time_seconds<end_s-1d-7)
   seconds=min(maxstep,end_s-state%time_seconds);retries=0
   do
    before=b2_state_fingerprint(state);old_time=state%time_seconds
    request%base_state=state%water;request%step_duration=seconds/86400d0
    call bind_b110_default_mvg_provider(hyd,hp,request%step_duration)
    heat%water0=state%water%water_content;heat%water1=heat%water0;heat%temperature0=state%soil_temperature_c
    call evaluate_soil_temperature_material(thermal,heat%water0,capacity_heat,conductivity,status)
    if(status/=SOIL_TEMP_OK)error stop 'native actual moisture thermal properties rejected'
    do i=1,n-1
     heat%conductance(i)=2/(geometry%dz(i)/conductivity(i)+geometry%dz(i+1)/conductivity(i+1))*seconds/86400d0
    enddo
    heat%contact(1)=2*conductivity(1)/geometry%dz(1)*seconds/86400d0;heat%contact(2)=0
    atmosphere%seconds=seconds;atmosphere%rain_mm=rain*seconds/duration_s
    atmosphere%storage_mm=state%canopy_storage_mm;atmosphere%canopy_water_temperature0_c=state%canopy_temperature_c
    atmosphere%boesten_state=state%boesten
    call trial_b2_coupled_interval(solver,workspace,request,atmosphere,heat,capacity,result)
    if(b2_state_fingerprint(state)/=before)error stop 'trial mutated committed state'
    if(result%produced)exit
    retries=retries+1
    if(seconds/2<5)then
     write(*,*)'INCOMPLETE at',label,state%time_seconds,'status',result%status,'seconds',seconds
     call write_b2_restart(trim(out)//'/last_accepted.b2state',state,status)
     error stop 'bounded retry exhausted; retained INCOMPLETE outputs'
    endif
    seconds=seconds/2
   enddo
   call stage_b2_interval_candidate(state,result%water%candidate_state,result%heat%temperature, &
    result%surface%storage_end_mm,result%surface%canopy_water_temperature1_c,result%surface%boesten_candidate,seconds, &
    result%produced,candidate,status)
   if(status/=0)error stop 'candidate staging rejected'
   call accept_b2_interval_candidate(state,candidate,state%accepted_steps,status)
   if(status/=0)error stop 'candidate accept rejected'
   write(ledger,'(a,23(",",es24.16),2(",",i0))',advance='no')trim(label),old_time,seconds,atmosphere%rain_mm, &
    result%surface%interception_mm,result%surface%dew_mm,result%surface%soil_mm,result%surface%potential_transpiration_mm, &
    result%surface%transpiration_mm,state%canopy_storage_mm,result%surface%rn,result%surface%h,result%surface%le,result%surface%g, &
    result%surface%vapor_air_w_m2,result%full_water_residual_mm,result%whole_storage_change_j_m2,result%whole_external_j_m2, &
    result%whole_caloric_residual_j_m2,result%water%top_flux,result%water%bottom_flux,state%canopy_temperature_c, &
    result%surface%temperature(3),result%surface%temperature(2),result%iterations,retries
   component_le=(B2_LATENT_REF+(B2_VAPOR_CP-B2_LIQUID_CP)*result%surface%temperature(1:3))* &
    [result%surface%interception_mm-result%surface%dew_mm,result%surface%transpiration_mm,result%surface%soil_mm]/seconds
   root_gas_j_m2=sum(result%surface%root_sink_cm_day*request%step_duration)*cg*atmosphere%air_c*1d4
   actual_ra=atmosphere%ra;actual_rb=atmosphere%rb;actual_rf=atmosphere%rf
   if(atmosphere%dynamic_transfer)then
    actual_ra=result%surface%transfer%ra;actual_rb=result%surface%transfer%rb;actual_rf=result%surface%transfer%rf
   endif
   write(ledger,'(42(",",es24.16))')result%surface%temperature(4),result%surface%node_q, &
    actual_ra,actual_rb,actual_rf,result%surface%component_rn_w_m2,result%surface%component_h_w_m2, &
    component_le,state%boesten%spev,state%boesten%saev,result%root_endpoint_mismatch_mm, &
    result%heat_interface_residual_w_m2,result%root_enthalpy_mismatch_w_m2,result%top_liquid_mismatch_w_m2, &
    result%surface%top_liquid_w_m2,result%surface%root_liquid_w_m2,result%surface%mean_wet_fraction, &
    atmosphere%air_c,atmosphere%air_q,atmosphere%pressure_pa,atmosphere%air_density, &
    result%heat%gas_energy(1)*1d4,result%heat%gas_energy(n+1)*1d4,root_gas_j_m2, &
    rain_t,atmosphere%canopy_capacity_mm,cover,lai,wind,zref,height,blh, &
    result%rain_enthalpy_j_m2,result%bottom_conduction_j_m2,result%bottom_liquid_j_m2,result%gas_external_j_m2
   do i=1,n
    write(profiles,'(es24.16,",",i0,4(",",es24.16))')state%time_seconds,i,state%water%pressure_head(i), &
     state%water%water_content(i),state%soil_temperature_c(i),result%surface%root_sink_cm_day(i)
   enddo
   flush(ledger);flush(profiles)
  enddo
 enddo
 read(forcing_unit,*,iostat=ios)arg
 if(ios/=iostat_end)error stop 'unexpected forcing rows beyond case count'
 if(abs(state%time_seconds-expected_start)>1d-6)error stop 'restart or final time outside forcing extent'
 close(forcing_unit);close(ledger);close(profiles)
 call write_b2_restart(trim(out)//'/final.b2state',state,status)
 if(status/=0)error stop 'final native restart write failed'
 open(newunit=statunit,file=trim(out)//'/run_status.txt',status='replace',action='write')
 write(statunit,'(a)')'COMPLETE_EXPERIMENTAL_NOT_QUALIFIED';close(statunit)
 write(*,*)'COMPLETE_EXPERIMENTAL_NOT_QUALIFIED',state%accepted_steps,state%time_seconds
end program
