! Read-only actual native surface-water observation; no persistent state owner.
module mod_surface_water_observation71
 use iso_fortran_env,only:real64,real128
 implicit none
 private
 type,public::surface_water71_t
  logical::ready=.false.
  integer::nodes=0,regime=0
  real(real64)::dt_day=0,pond0_cm=0,pond1_cm=0,qtop_cm_day=0
  real(real64)::rain_cm_day=0,bare_evaporation_cm_day=0,pond_evaporation_cm_day=0,runoff_cm=0
  real(real64)::pond0_kg_m2=0,pond1_kg_m2=0,rain_kg_m2=0
  real(real64)::bare_evaporation_kg_m2=0,pond_evaporation_kg_m2=0,runoff_kg_m2=0
  real(real64)::infiltration_kg_m2=0
  real(real128)::surface_mass_residual_kg_m2=0
 end type
end module
