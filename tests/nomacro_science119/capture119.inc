 function bits(x)result(v)
  real(real64),intent(in)::x(:)
  integer(int64),allocatable::v(:)
  v=transfer(x,[0_int64],size(x))
 end function
 subroutine append(v,x)
  integer(int64),allocatable,intent(inout)::v(:)
  real(real64),allocatable,intent(in)::x(:)
  if(allocated(x))then
   v=[v,1_int64,int(size(x),int64),bits(x)]
  else
   v=[v,0_int64]
  endif
 end subroutine
 function capture_soil(q)result(v)
  type(soil_energy08_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%complete_for_soil_contract), &
   merge(1_int64,0_int64,q%full_swap_energy_complete),merge(1_int64,0_int64,q%top_temperature_constrained), &
   bits([q%top_reaction_energy,q%storage_change,q%external_energy,q%residual])]
  call append(v,q%temperature);call append(v,q%conductive_energy);call append(v,q%water_energy);call append(v,q%gas_energy)
  call append(v,q%cell_storage_change);call append(v,q%cell_external_energy);call append(v,q%cell_residual)
 end function
 function capture_input(q)result(v)
  type(soil_canopy20_request_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[bits([q%soil%material%theta_sat,q%soil%material%solid_heat_capacity_j_cm3_k,q%soil%material%liquid_heat_capacity_j_cm3_k, &
    q%soil%material%gas_heat_capacity_j_cm3_k,q%soil%material%reference_temperature_c]), &
   merge(1_int64,0_int64,q%soil%material%initialized),bits([q%soil%water_boundary_t,q%soil%gas_boundary_t, &
    q%soil%heat_into,q%soil%contact,q%soil%contact_t]),merge(1_int64,0_int64,q%soil%water_boundary_available), &
   merge(1_int64,0_int64,q%soil%gas_boundary_available),merge(1_int64,0_int64,q%soil%heat_available), &
   merge(1_int64,0_int64,q%soil%contact_available),merge(1_int64,0_int64,q%soil%phase_change_active), &
   merge(1_int64,0_int64,q%soil%vapor_active),merge(1_int64,0_int64,q%soil%snow_active), &
   merge(1_int64,0_int64,q%soil%macro_active),merge(1_int64,0_int64,q%soil%mechanical_active), &
   merge(1_int64,0_int64,q%soil%water_source_available),merge(1_int64,0_int64,q%soil%gas_source_available), &
   bits([q%skin%radiation,q%skin%air_contact,q%skin%air_temperature,q%skin%soil_contact,q%skin%rain,q%skin%rain_temperature,q%skin%evaporation,q%skin%runoff]), &
   merge(1_int64,0_int64,q%skin%forcing_available),merge(1_int64,0_int64,q%skin%rain_temperature_available), &
   merge(1_int64,0_int64,q%skin%actual_water_fluxes),merge(1_int64,0_int64,q%skin%bare_massless_domain_declared), &
   transfer(q%weather,[0_int64],storage_size(q%weather)/64),transfer(q%site,[0_int64],storage_size(q%site)/64), &
   transfer(q%canopy,[0_int64],storage_size(q%canopy)/64),bits([q%transpiration,q%duration_days,q%temperature_range]), &
   merge(1_int64,0_int64,q%actual_root_water_owned),merge(1_int64,0_int64,q%caloric_range_available), &
   merge(1_int64,0_int64,q%dry_massless_domain_declared),merge(1_int64,0_int64,q%other_canopy_heat_or_storage_active)]
  call append(v,q%soil%dz);call append(v,q%soil%water0);call append(v,q%soil%water1);call append(v,q%soil%temperature0)
  call append(v,q%soil%conductance);call append(v,q%soil%water_face);call append(v,q%soil%gas_face)
  call append(v,q%soil%water_in);call append(v,q%soil%water_out);call append(v,q%soil%gas_in);call append(v,q%soil%gas_out)
  call append(v,q%soil%water_source_t);call append(v,q%soil%gas_source_t);call append(v,q%root_withdrawal)
 end function
 function capture_result(q)result(v)
  type(soil_tissue119_result_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[int(q%status,int64),int(q%soil_status,int64),int(q%tissue_status,int64), &
   merge(1_int64,0_int64,q%produced),merge(1_int64,0_int64,q%soil_trial_produced), &
   merge(1_int64,0_int64,q%tissue_trial_attempted),merge(1_int64,0_int64,q%complete_for_declared_sensible_inventory), &
   merge(1_int64,0_int64,q%whole_crop_energy_complete),merge(1_int64,0_int64,q%full_swap_energy_complete), &
   merge(1_int64,0_int64,q%joint_native_publication_qualified),capture_soil(q%soil), &
   int(q%tissue%status,int64),int(q%tissue%parent_status,int64),merge(1_int64,0_int64,q%tissue%produced), &
   merge(1_int64,0_int64,q%tissue%complete_for_declared_sensible_inventory), &
   merge(1_int64,0_int64,q%tissue%zero_material_limit_reused),merge(1_int64,0_int64,q%tissue%whole_crop_energy_complete), &
   merge(1_int64,0_int64,q%tissue%full_swap_energy_complete), &
   bits([q%tissue%temperature_C,q%tissue%root_energy,q%tissue%air_energy,q%tissue%rain_energy,q%tissue%vapor_energy, &
    q%tissue%water_storage0,q%tissue%water_storage1,q%tissue%water_storage_change, &
    q%tissue%material_storage0,q%tissue%material_storage1,q%tissue%material_storage_change, &
    q%tissue%material_in_energy,q%tissue%material_out_energy,q%tissue%root_mass_residual,q%tissue%water_mass_residual, &
    q%tissue%material_mass_residual,q%tissue%energy_residual,q%skin_temperature,q%raw_net,q%net,q%contact, &
    q%air_temperature,q%soil_storage_change,q%external_except_root,q%root_internal_energy, &
    q%skin_air_energy,q%skin_vapor_energy,q%rain_energy,q%runoff_energy,q%combined_residual])]
 end function
 function capture_input119(q)result(v)
  type(soil_tissue119_request_t),intent(in)::q
  integer(int64),allocatable::v(:)
  v=[capture_input(q%coupled),bits([q%time0,q%time1]),merge(1_int64,0_int64,q%declared_warm_soil_skin_tissue_domain), &
   transfer(q%tissue%caloric_identity,[0_int64],8),transfer(q%tissue%inventory_caloric_identity,[0_int64],8), &
   transfer(q%tissue%port_caloric_identity,[0_int64],8), &
   bits([q%tissue%heat_capacity_J_g_K,q%tissue%mass0_g_cm2,q%tissue%mass1_g_cm2,q%tissue%in_g_cm2,q%tissue%out_g_cm2, &
    q%tissue%temperature0_C,q%tissue%in_temperature_C,q%tissue%water%interception_in,q%tissue%water%interception_vapor, &
    q%tissue%water%rain_temperature,q%tissue%water%water0,q%tissue%water%water1,q%tissue%water%temperature0, &
    q%tissue%water%leaf%radiation,q%tissue%water%leaf%air_contact,q%tissue%water%leaf%air_temperature, &
    q%tissue%water%leaf%transpiration,q%tissue%water%leaf%temperature_range]), &
   merge(1_int64,0_int64,[q%tissue%finite_tissue_domain_declared,q%tissue%material_inventory_owned, &
    q%tissue%material_ports_owned,q%tissue%caloric_properties_available,q%tissue%chemical_energy_active, &
    q%tissue%other_heat_or_storage_active,q%tissue%water%actual_interception_owned,q%tissue%water%rain_donor_available, &
    q%tissue%water%actual_inventory_owned,q%tissue%water%initial_temperature_available, &
    q%tissue%water%finite_water_warm_leaf_declared,q%tissue%water%leaf%forcing_available, &
    q%tissue%water%leaf%actual_water_owned,q%tissue%water%leaf%donors_available,q%tissue%water%leaf%caloric_range_available, &
    q%tissue%water%leaf%dry_massless_warm_leaf_declared,q%tissue%water%leaf%other_heat_or_storage_active])]
  call append(v,q%tissue%water%leaf%root_withdrawal);call append(v,q%tissue%water%leaf%soil_withdrawal)
  call append(v,q%tissue%water%leaf%donor_temperature)
 end function
