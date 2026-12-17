! APP observations of ACCEPTED operational B2 intervals, never a physics owner.
module mod_operational_b2_native_daily
 use iso_fortran_env,only:real64,real128,int64
 use ieee_arithmetic,only:ieee_is_finite
 use mod_operational_b2_boundary
 use mod_b2_shared_surface_energy,only:b2_surface_result_t
 use mod_operational_b2_ground_pond
 use mod_phase_energy13,only:observe_specific_enthalpy_phase_energy13,PE_OK
 use MOD_snow,only:ssnow,slw
 use mod_operational_b2_daily_output
 use mod_operational_b2_step_output,only:flush_operational_step_output
 use mod_operational_b2_capacity_event,only:operational_capacity_event_t
 use mod_b2_surface_phase_pool,only:b2_phase_pool_state_t,b2_phase_pool_result_t
 use mod_pure_water_phase31,only:PW31_LIQUID_CP,PW31_FUSION
 use MOD_grid,only:numnod,dz
 use MOD_SoilTemperature,only:tsoil
 use MOD_re_global,only:qrosum
 use variables,only:theta,h,pond,gwl,dt,t1900,tstart,spev,saev,reva,epd
 use MOD_swap_mp,only:wasrdm1,wasrdm2,iqmpoutdrrap
 use MOD_integral,only:igrai,isnrai,igsnow,igird,irunon,iqssdi,iqbup,iqbdo, &
  iintc,iruno,iqrot,iepd,ievap,isubl,iqdra
 implicit none
 private
 public::begin_native_daily,accept_native_daily,clock_native_daily,emit_native_daily,capacity_native_daily
 public::supported_operational_surface_residual
 integer,parameter::nf=73,ns=35,nr=25
 character(48),parameter::fn(nf)=[character(48):: &
  'rain_mm','snow_mm','canopy_evap_gross_mm','canopy_wet_dew_mm', &
  'canopy_dry_dew_liquid_mm','canopy_dry_dew_ice_mm','canopy_vapor_net_mm', &
  'soil_pond_vapor_net_mm','soil_pond_evap_gross_mm','soil_pond_dew_mm', &
  'pack_vapor_net_mm','pack_sublimation_gross_mm','pack_deposition_mm', &
  'transpiration_actual_mm','transpiration_potential_mm','native_soil_evap_mm', &
  'native_pond_evap_mm','native_root_uptake_mm','canopy_throughfall_liquid_mm', &
  'canopy_throughfall_ice_mm','canopy_throughfall_snow_origin_mm','ground_to_top_mm', &
  'air_condensate_liquid_export_mm','air_condensate_ice_export_mm','reference_vapor_net_mm', &
  'surface_ET_net_mm','native_precip_mm','native_irrigation_gross_mm','native_runon_mm', &
  'native_subirrigation_mm','native_bottom_up_mm','native_bottom_down_mm','native_lateral_drain_mm', &
  'native_runoff_mm','native_macropore_drain_mm','native_canopy_vapor_net_mm','native_pack_vapor_net_mm', &
  'native_top_flux_up_mm','net_radiation_J_m2','reference_sensible_out_J_m2', &
  'surface_sensible_out_J_m2','latent_diagnostic_J_m2','soil_conduction_down_J_m2', &
  'wet_vapor_enthalpy_out_J_m2','dry_vapor_enthalpy_out_J_m2','ground_vapor_enthalpy_out_J_m2', &
  'air_vapor_enthalpy_out_J_m2','root_liquid_enthalpy_in_J_m2','dry_condensate_enthalpy_in_J_m2', &
  'air_condensate_enthalpy_export_J_m2','canopy_phase_heat_in_J_m2','ground_phase_heat_in_J_m2', &
  'soil_pond_liquid_enthalpy_in_J_m2','surface_composed_residual_J_m2','air_node_residual_J_m2', &
  'canopy_energy_change_J_m2','ground_energy_change_J_m2','canopy_fusion_mm','canopy_freezing_mm', &
  'ground_fusion_mm','ground_freezing_mm','capacity_release_liquid_mm','capacity_release_ice_mm', &
  'capacity_to_pond_mm','capacity_energy_residual_J_m2','bare_ground_vapor_enthalpy_out_J_m2', &
  'native_phase_liquid_source_mm','native_top_liquid_enthalpy_in_J_m2', &
  'native_top_liquid_enthalpy_out_J_m2','native_runoff_liquid_enthalpy_out_J_m2','native_pond_view_adjustment_mm', &
  'declared_soil_vapor_mm','declared_surface_liquid_vapor_mm']
 character(48),parameter::sn(ns)=[character(48):: &
  'canopy_liquid_mm','canopy_ice_mm','canopy_snow_origin_mm','canopy_water_temperature_C','canopy_water_energy_J_m2', &
  'ground_liquid_mm','ground_ice_mm','ground_snow_origin_mm','ground_water_temperature_C','ground_water_energy_J_m2', &
  'native_pond_mm','matrix_soil_water_mm','macropore_domain1_mm','macropore_domain2_mm', &
  'boesten_spev_cm','boesten_saev_cm','native_groundwater_level_cm', &
  'theta_10p5cm','theta_22p5cm','theta_42p5cm','theta_82p5cm','theta_162p5cm', &
  'soil_temperature_10p5cm_C','soil_temperature_22p5cm_C','soil_temperature_42p5cm_C', &
  'soil_temperature_82p5cm_C','soil_temperature_162p5cm_C', &
  'pressure_head_10p5cm_cm','pressure_head_22p5cm_cm','pressure_head_42p5cm_cm', &
  'pressure_head_82p5cm_cm','pressure_head_162p5cm_cm', &
  'ground_free_liquid_mm','ground_retained_liquid_mm','native_pond_view_error_mm']
 character(48),parameter::rn(nr)=[character(48):: &
  'canopy_native_mass_mm','ground_native_mass_mm','canopy_native_energy_J_m2','ground_native_energy_J_m2', &
  'canopy_composed_energy_J_m2','ground_composed_energy_J_m2','surface_composed_energy_W_m2', &
  'air_node_energy_W_m2','air_node_mass_mm','actual_root_feedback_mm','actual_soil_pond_feedback_mm', &
  'whole_water_mm','capacity_event_water_mm','capacity_event_energy_J_m2', &
  'canopy_composed_energy_W_m2','ground_composed_energy_W_m2', &
  'pond_projection_mm','phase_source_feedback_mm','raw_liquid_input_feedback_mm','pond_vapor_feedback_mm', &
  'pond_view_adjustment_feedback_mm','canopy_energy_stock_scale_J_m2','ground_energy_stock_scale_J_m2', &
  'soil_vapor_source_feedback_mm','surface_liquid_vapor_source_feedback_mm']
 type(operational_daily_t),save::daily
 logical,save::initialized=.false.,begun=.false.,pending=.false.
 integer,save::day_index=1,unit=0,profile_nodes(5)=0
 integer(int64),save::ordinal=1
 real(real64),save::step_clock=0,clock=0,old(ns)=0,new(ns)=0,flux(nf)=0,residual(nr)=0,old_native(16)=0
contains
 pure real(real64) function supported_operational_surface_residual(y,canq,groundq,seconds)result(value)
  type(b2_surface_result_t),intent(in)::y
  real(real64),intent(in)::canq,groundq,seconds
  real(real64)::dry_h
  dry_h=y%dry_condensation_mm*y%dry_condensate_specific_j_kg
  value=y%rn-sum(y%component_h_w_m2)-y%g-(canq+groundq)/seconds+y%root_liquid_w_m2 &
   -y%vapor_surface_w_m2(2)-dry_h/seconds
 end function
 subroutine native_integrals(v)
  real(real64),intent(out)::v(16)
  ! Read the SAME native ledger as original CSV BALDEV, including macropores.
  v=10*[igrai+isnrai+igsnow,igird,irunon,iqssdi,iqbup,iqbdo,iqdra,iruno, &
   iqmpoutdrrap,iintc,isubl,iqrot,iepd,ievap,0d0,0d0]
 end subroutine
 real(real64) function water_total(s)result(v)
  real(real64),intent(in)::s(ns)
  ! Native Pond is a hydraulic VIEW already included in canonical ground L.
  v=sum(s([1,2,6,7,12,13,14]))
 end function
 real(real64) function pool_energy(s)result(v)
  type(b2_phase_pool_state_t),intent(in)::s
  ! Same zero-C reference and properties as actual native PW31/E13, water only.
  v=real(real(s%water%liquid,real128)*PW31_LIQUID_CP*s%water%temperature+ &
   real(s%water%ice,real128)*(real(operational_pool%phase%ice_cp,real128)*s%water%temperature-PW31_FUSION),real64)
 end function
 subroutine read_states(v)
  real(real64),intent(out)::v(ns)
  type(ground_pond_snapshot_t)::snapshot
  type(ground_pond_projection_t)::projection
  type(b2_phase_pool_state_t)::ground
  integer::status
  call observe_ground_pond(operational_pond_owner,pond,ssnow,slw,snapshot,projection,status)
  if(status/=GP_OK)error stop 'native daily stale canonical ground Pond stock'
  call ground_pond_snapshot_state(snapshot,ground,projection,status)
  if(status/=GP_OK)error stop 'native daily canonical ground Pond snapshot'
  v(1:5)=[operational_canopy_base%water%liquid,operational_canopy_base%water%ice, &
   operational_canopy_base%snow_ice,operational_canopy_base%water%temperature,pool_energy(operational_canopy_base)]
  v(6:10)=[ground%water%liquid,ground%water%ice,ground%snow_ice, &
   ground%water%temperature,pool_energy(ground)]
  v(11:17)=[pond*10,sum(theta(1:numnod)*dz(1:numnod))*10,wasrdm1*10,wasrdm2*10,spev,saev,gwl]
  v(18:22)=theta(profile_nodes);v(23:27)=tsoil(profile_nodes);v(28:32)=h(profile_nodes)
  v(33:35)=[projection%free_liquid_mm,projection%retained_liquid_mm,projection%native_alias_error_mm]
  if(.not.all(ieee_is_finite(v)))error stop 'native daily nonfinite physical state'
 end subroutine
 subroutine begin_native_daily()
  character(48)::fu(nf),su(ns),ru(nr)
  real(real64)::centers(numnod),depths(5)
  integer::i,status
  if(.not.operational_b2_enabled())return
  if(pending)error stop 'native daily pending accepted step not clocked'
  if(.not.initialized)then
   if(t1900/=tstart)error stop 'native daily first observation missing'
   centers(1)=dz(1)/2
   do i=2,numnod
    centers(i)=centers(i-1)+(dz(i-1)+dz(i))/2
   enddo
   depths=[10.5d0,22.5d0,42.5d0,82.5d0,162.5d0]
   do i=1,5
    profile_nodes(i)=minloc(abs(centers-depths(i)),dim=1)
    if(abs(centers(profile_nodes(i))-depths(i))>1d-8)error stop 'native daily unsupported depth support'
   enddo
   fu='mm';fu(39:57)='J_m-2';fu(65:66)='J_m-2';fu(68:70)='J_m-2'
   su='mm';su([4,9,23,24,25,26,27])='degC';su([5,10])='J_m-2'
   su([15,16,17,28,29,30,31,32])='cm';su(18:22)='m3_m-3'
   ru='mm';ru([3,4,5,6,14])='J_m-2';ru([7,8,15,16])='W_m-2'
   ru(22:23)='J_m-2'
   call initialize_operational_daily(daily,1,0d0,ordinal,fn,fu,sn,su,rn,ru,status)
   if(status/=0)error stop 'native daily initialization refused'
   open(newunit=unit,file='operational_b2_daily.csv',status='new',action='write',iostat=status)
   if(status/=0)error stop 'native daily output already exists or cannot open'
   initialized=.true.
  endif
  step_clock=(t1900-tstart)*86400d0
  if(step_clock/=clock)error stop 'native daily begin clock discontinuity'
  call read_states(old)
  call native_integrals(old_native)
  begun=.true.
 end subroutine
 subroutine accept_native_daily()
  real(real64)::s,canq,groundq,soil_h,dry_h,surface_r,native(16),net_ic,soil_v,pack_v,can_r,ground_r,phase_source,soil_in
  real(real128)::hl
  type(b2_phase_pool_result_t)::phase
  type(ground_pond_projection_t)::projection
  logical::matched
  integer::status
  if(.not.operational_b2_enabled())return
  if(.not.begun.or.pending)error stop 'native daily missing or duplicate step acceptance'
  if(.not.operational_result%produced)error stop 'native daily unproduced physical result'
  call read_states(new)
  call native_integrals(native)
  native=native-old_native
  s=dt*86400d0
  net_ic=operational_canopy_candidate%allocation%evaporation_mm-operational_canopy_candidate%allocation%dew_mm
  soil_v=operational_actual_ports%reva_mm+operational_actual_ports%epd_mm
  pack_v=operational_ground_information%pool_vapor_mm
  canq=sum(operational_canopy_candidate%phase%caloric%heat)
  groundq=sum(operational_ground_candidate%caloric%heat)
  soil_h=0
  if(operational_ground_information%bare_soil)then
   soil_h=operational_result%operational_ground%soil_sensible_source_j_m2
  endif
  dry_h=operational_result%dry_condensation_mm*operational_result%dry_condensate_specific_j_kg
  can_r=operational_result%canopy_nonadvective_w_m2*s-canq
  ground_r=(operational_result%ground_nonadvective_w_m2-operational_result%g)*s-groundq
  surface_r=supported_operational_surface_residual(operational_result,canq,groundq,s)
  ! Canonical groundq includes the empty-interface vapor/soil donor ports.
  ! The old separate bare correction would count their enthalpy twice here.
  flux=0;residual=0
  flux(1:7)=[operational_precipitation%rain,operational_precipitation%snow, &
   operational_canopy_candidate%allocation%evaporation_mm, &
   operational_canopy_candidate%allocation%dew_mm-operational_canopy_candidate%allocation%dry_condensation_mm, &
   operational_result%dry_condensate_liquid_mm,operational_result%dry_condensate_ice_mm,net_ic]
  flux(8:18)=[soil_v,max(0d0,soil_v),max(0d0,-soil_v),pack_v,max(0d0,pack_v),max(0d0,-pack_v), &
   operational_result%transpiration_mm,operational_result%potential_transpiration_mm,reva*10*dt,epd*10*dt,qrosum*10*dt]
  flux(19:26)=[operational_canopy_candidate%liquid_throughfall,operational_canopy_candidate%ice_throughfall, &
   operational_canopy_candidate%snow_ice_throughfall,operational_drain, &
   operational_result%condensate_air_liquid_mm,operational_result%condensate_air_ice_mm, &
   operational_result%reference_vapor_mm,net_ic+soil_v+pack_v+operational_result%transpiration_mm]
  flux(27:37)=native(1:11)
  ! Native qtop is available as the actually accepted top flux, separately from drainage.
  block
   use variables,only:qtop
   flux(38)=qtop*10*dt
  end block
  flux(39:55)=[operational_result%rn*s,operational_result%h*s, &
   sum(operational_result%component_h_w_m2)*s,operational_result%le*s,operational_result%g*s, &
   operational_result%vapor_surface_w_m2*s,operational_result%vapor_air_w_m2*s, &
   operational_result%root_liquid_w_m2*s,dry_h,operational_result%condensate_air_w_m2*s, &
   canq,groundq,soil_h,surface_r*s,operational_result%residual(4)*s]
  flux(56:61)=[new(5)-old(5),new(10)-old(10), &
   operational_canopy_candidate%phase%caloric%transfer(3,1,1),operational_canopy_candidate%phase%caloric%transfer(1,3,1), &
   operational_ground_candidate%caloric%transfer(3,1,1),operational_ground_candidate%caloric%transfer(1,3,1)]
  residual(1:11)=[operational_canopy_candidate%phase%ledger%water_column,operational_ground_candidate%ledger%water_column, &
   operational_canopy_candidate%phase%ledger%energy_column,operational_ground_candidate%ledger%energy_column, &
   can_r,ground_r,surface_r,operational_result%residual(4),operational_result%residual(5)*s/2.45d6, &
   operational_result%transpiration_mm-native(12),soil_v-native(13)-native(14)]
  residual(12)=water_total(new)-water_total(old)-(sum(native(1:5))-sum(native(6:14)))
  if(operational_ground_information%bare_soil)flux(66)=operational_result%vapor_surface_w_m2(3)*s
  call observe_ground_pond_trial(operational_pond_trial,phase,projection,phase_source,matched,status,soil_in_j_m2=soil_in)
  if(status/=GP_OK.or..not.matched)error stop 'native daily missing actual ground Pond transaction'
  call observe_specific_enthalpy_phase_energy13(phase%caloric,1,phase%candidate%water%temperature,.true.,hl,status)
  if(status/=PE_OK)error stop 'native daily Pond liquid donor enthalpy'
  flux(67:70)=[operational_actual_ports%phase_source_applied_mm,soil_in, &
   real(real(max(0d0,-operational_actual_ports%qtop_mm),real128)*hl,real64), &
   real(real(operational_actual_ports%runoff_mm,real128)*hl,real64)]
  residual(15:16)=[can_r/s,ground_r/s]
  residual(17:20)=[operational_pond_view_error,operational_pond_source_error, &
   operational_pond_input_error,operational_pond_vapor_error]
  flux(71)=operational_actual_ports%view_source_applied_mm
  flux(72:73)=[operational_ground_information%soil_vapor_mm, &
   operational_ground_information%surface_liquid_vapor_mm]
  residual(21)=operational_view_source_error
  residual(22:23)=[max(abs(old(5)),abs(new(5))),max(abs(old(10)),abs(new(10)))]
  residual(24:25)=[abs(operational_actual_ports%reva_mm-operational_ground_information%soil_vapor_mm), &
   abs(operational_actual_ports%epd_mm-operational_ground_information%surface_liquid_vapor_mm)]
  pending=.true.;begun=.false.
 end subroutine
 subroutine clock_native_daily()
  real(real64)::endpoint
  integer::status
  if(.not.operational_b2_enabled())return
  if(.not.pending)error stop 'native daily no accepted interval at clock advance'
  ! Native TimeControl(3) has advanced/snapped its own calendar. Amounts above
  ! retain the real physics dt; only this I/O coverage uses its actual endpoints.
  endpoint=(t1900-tstart)*86400d0
  call accept_operational_daily(daily,day_index,step_clock,endpoint-step_clock,ordinal,flux,old,new,residual,status)
  if(status/=0)then
   write(*,*)'OPERATIONAL_DAILY_CLOCK_REFUSAL',status,day_index,step_clock,endpoint,ordinal
   error stop 'native daily accepted interval refused'
  endif
  clock=endpoint;ordinal=ordinal+1;pending=.false.
 end subroutine
 subroutine capacity_native_daily(old_canopy,old_ground,old_pond,event,old_projection)
  type(b2_phase_pool_state_t),intent(in)::old_canopy,old_ground
  real(real64),intent(in)::old_pond ! native cm
  type(operational_capacity_event_t),intent(in)::event
  type(ground_pond_projection_t),optional,intent(in)::old_projection
  real(real64)::before(ns),after(ns),amount(nf),errors(nr)
  integer::status
  if(.not.operational_b2_enabled())return
  if(.not.event%produced)error stop 'native daily unproduced capacity event'
  if(.not.event%changed)return
  if(.not.initialized.or.pending)error stop 'native daily event outside accepted clock'
  call read_states(after)
  before=after
  before(1:5)=[old_canopy%water%liquid,old_canopy%water%ice,old_canopy%snow_ice, &
   old_canopy%water%temperature,pool_energy(old_canopy)]
  before(6:10)=[old_ground%water%liquid,old_ground%water%ice,old_ground%snow_ice, &
   old_ground%water%temperature,pool_energy(old_ground)]
  before(11)=old_pond*10
  ! Event old-ground canonical L includes Pond; only its free/retained view
  ! changes at zero elapsed time. Never add native Pond to unique water twice.
  before(33)=old_pond*10
  before(34)=old_ground%water%liquid-old_pond*10
  before(35)=0
  if(present(old_projection))before(33:35)=[old_projection%free_liquid_mm, &
   old_projection%retained_liquid_mm,old_projection%native_alias_error_mm]
  amount=0;errors=0
  amount(56)=after(5)-before(5);amount(57)=after(10)-before(10)
  amount(60)=event%ground%caloric%transfer(3,1,1);amount(61)=event%ground%caloric%transfer(1,3,1)
  amount(62:65)=[event%release%liquid_mm,event%release%ice_mm,event%Pond_add_mm,event%energy_defect_j_m2]
  errors(12)=water_total(after)-water_total(before)
  errors(13:14)=[event%mass_defect_mm,event%energy_defect_j_m2]
  errors(22:23)=[max(abs(before(5)),abs(after(5))),max(abs(before(10)),abs(after(10)))]
  call accept_operational_daily_event(daily,day_index,clock,ordinal,amount,before,after,errors,status)
  if(status/=0)error stop 'native daily capacity event discontinuity'
  ordinal=ordinal+1
 end subroutine
 subroutine emit_native_daily()
  integer::status
  if(.not.operational_b2_enabled())return
  if(pending)error stop 'native daily pending step before day output'
  if(clock/=real(day_index,real64)*86400d0)return
  call flush_operational_step_output(status)
  if(status/=0)error stop 'native daily accepted step output flush refused'
  call write_operational_daily(daily,unit,status)
  if(status/=0)error stop 'native daily day output refused'
  day_index=day_index+1
 end subroutine
end module

subroutine operational_b2_daily_begin()
 use mod_operational_b2_native_daily,only:begin_native_daily
 call begin_native_daily()
end subroutine
subroutine operational_b2_daily_accept()
 use mod_operational_b2_native_daily,only:accept_native_daily
 call accept_native_daily()
end subroutine
subroutine operational_b2_daily_clock()
 use mod_operational_b2_native_daily,only:clock_native_daily
 call clock_native_daily()
end subroutine
subroutine operational_b2_daily_emit()
 use mod_operational_b2_native_daily,only:emit_native_daily
 call emit_native_daily()
end subroutine
