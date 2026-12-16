 subroutine emit(q,v)
  type(soil_tissue119_request_t),intent(in)::q
  type(soil_tissue119_result_t),intent(in)::v
  write(*,'(*(es26.17e3,1x))')q%coupled%soil%material%theta_sat,q%coupled%soil%material%solid_heat_capacity_j_cm3_k, &
   q%coupled%soil%material%liquid_heat_capacity_j_cm3_k,q%coupled%soil%material%gas_heat_capacity_j_cm3_k,q%coupled%soil%material%reference_temperature_c
  write(*,'(*(es26.17e3,1x))')q%coupled%soil%dz,q%coupled%soil%water0,q%coupled%soil%water1,q%coupled%soil%temperature0,q%coupled%soil%conductance
  write(*,'(*(es26.17e3,1x))')q%coupled%soil%water_face,q%coupled%soil%gas_face,q%coupled%soil%water_in,q%coupled%soil%water_out, &
   q%coupled%soil%gas_in,q%coupled%soil%gas_out,q%coupled%soil%water_source_t,q%coupled%soil%gas_source_t
  write(*,'(*(es26.17e3,1x))')q%coupled%soil%water_boundary_t,q%coupled%soil%gas_boundary_t,q%coupled%soil%heat_into,q%coupled%soil%contact,q%coupled%soil%contact_t
  write(*,'(*(es26.17e3,1x))')q%coupled%duration_days,q%coupled%transpiration,q%coupled%root_withdrawal,q%coupled%temperature_range, &
   q%coupled%skin%soil_contact,q%coupled%skin%rain,q%coupled%skin%rain_temperature,q%coupled%skin%evaporation,q%coupled%skin%runoff
  write(*,'(*(es26.17e3,1x))')v%raw_net,v%net,v%contact,v%air_temperature
  write(*,'(*(es26.17e3,1x))')v%skin_temperature,v%tissue%temperature_C,v%soil%temperature
  write(*,'(*(es26.17e3,1x))')v%soil_storage_change,v%external_except_root,v%root_internal_energy, &
   v%skin_air_energy,v%skin_vapor_energy,v%rain_energy,v%runoff_energy,v%combined_residual
  write(*,'(*(es26.17e3,1x))')v%soil%conductive_energy,v%soil%water_energy,v%soil%gas_energy, &
   v%soil%cell_storage_change,v%soil%cell_external_energy,v%soil%cell_residual
  write(*,'(*(es26.17e3,1x))')q%tissue%heat_capacity_J_g_K,q%tissue%mass0_g_cm2,q%tissue%mass1_g_cm2,q%tissue%in_g_cm2, &
   q%tissue%out_g_cm2,q%tissue%temperature0_C,q%tissue%in_temperature_C,q%tissue%water%water0,q%tissue%water%water1, &
   q%tissue%water%temperature0,q%tissue%water%interception_in,q%tissue%water%interception_vapor,q%tissue%water%rain_temperature
  write(*,'(*(es26.17e3,1x))')v%tissue%root_energy,v%tissue%air_energy,v%tissue%rain_energy,v%tissue%vapor_energy, &
   v%tissue%water_storage0,v%tissue%water_storage1,v%tissue%water_storage_change, &
   v%tissue%material_storage0,v%tissue%material_storage1,v%tissue%material_storage_change, &
   v%tissue%material_in_energy,v%tissue%material_out_energy,v%tissue%root_mass_residual,v%tissue%water_mass_residual, &
   v%tissue%material_mass_residual,v%tissue%energy_residual
 end subroutine
