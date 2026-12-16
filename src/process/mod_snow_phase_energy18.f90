! Source-bound original isothermal snow phase packet -> qualified caloric ledger.
! This is an observation/trial binding, not a phase/temperature solver or commit.
module mod_snow_phase_energy18
  use iso_fortran_env,only:real64
  use ieee_arithmetic,only:ieee_is_finite
  use mod_snow_process
  use mod_phase_energy13
  implicit none
  private
  integer,parameter,public::SE18_OK=0,SE18_PROPERTIES=1810,SE18_PHASE=1811,SE18_CALORIC=1812
  type,public::snow_caloric18_inputs_t
    ! All active properties are supplied. No historical ice Cp is inferred.
    real(real64)::kg_m2_per_cm=0d0,cp(3)=0d0,href(3)=0d0,tref=0d0,tmin=0d0,tmax=0d0
    logical::properties_available=.false.,depth_mass_conversion_available=.false.
    character(len=128)::properties_owner='',conduction_owner=''
    integer::conduction_role=0
    real(real64)::snow_donor_temperature_c=0d0,rain_donor_temperature_c=0d0
    logical::snow_donor_known=.false.,rain_donor_known=.false.
    real(real64)::conduction_j_m2(2)=0d0,external_heat_j_m2=0d0
    logical::conduction_known(2)=.false.,external_heat_known=.false.
  end type
  type,public::snow_phase_energy18_result_t
    integer::status=SE18_PROPERTIES
    logical::evaluated=.false.,admissible=.false.,candidate_available=.false.
    logical::phase_equilibrium_qualified=.false.,whole_swap_energy_qualified=.false.
    type(snow_state_t)::candidate_state
    ! Explicitly uncommitted original observations remain visible on refusal.
    type(snow_state_t)::observed_state
    type(snow_flux_result_t)::observed_fluxes
    type(snow_diagnostics_t)::observed_diagnostics
    type(snow_phase_observation18_t)::phase
    type(phase_energy13_result_t)::energy
  end type
  public::evaluate_snow_phase_energy18
contains
  subroutine evaluate_snow_phase_energy18(parameters,prior,forcing,t0,t1,caloric,out)
    type(snow_parameters_t),intent(in)::parameters
    type(snow_state_t),intent(in)::prior
    type(snow_forcing_t),intent(in)::forcing
    real(real64),intent(in)::t0,t1
    type(snow_caloric18_inputs_t),intent(in)::caloric
    type(snow_phase_energy18_result_t),intent(out)::out
    type(phase_energy13_request_t)::r
    type(snow_phase_energy18_result_t)::v
    real(real64)::scale
    out=snow_phase_energy18_result_t();v=snow_phase_energy18_result_t()
    call evaluate_snow_phase_reference_call(parameters,prior,forcing,t0,t1, &
      v%observed_state,v%observed_fluxes,v%observed_diagnostics,v%phase)
    v%status=SE18_PHASE
    if(.not.v%phase%available)then
      out=v;return
    endif
    v%status=SE18_PROPERTIES
    if(.not.caloric%properties_available.or..not.caloric%depth_mass_conversion_available)then
      out=v;return
    endif
    if(.not.ieee_is_finite(caloric%kg_m2_per_cm).or.caloric%kg_m2_per_cm<=0d0)then
      out=v;return
    endif
    if(len_trim(caloric%properties_owner)==0)then
      out=v;return
    endif
    ! Explicit named caloric datum consistent with the admitted E13 candidate
    ! and actual original snow constants. Ice Cp remains a required input.
    if(caloric%tref/=0d0.or.caloric%cp(1)/=4180d0.or.caloric%cp(2)/=1819d0.or. &
       any(caloric%href/=[0d0,2501000d0,-333580d0]))then
      out=v;return
    endif
    scale=caloric%kg_m2_per_cm
    r%phase=[PE_LIQUID,PE_VAPOR,PE_ICE];r%cp=caloric%cp;r%href=caloric%href
    r%tref=caloric%tref;r%tmin=caloric%tmin;r%tmax=caloric%tmax
    r%properties_available=.true.;r%solid_role=PE_SENSIBLE_SOLID
    r%phase_owner='original-isothermal-snow18/'//trim(caloric%properties_owner)
    r%conduction_role=caloric%conduction_role;r%conduction_owner=caloric%conduction_owner
    ! Original snow owns an isothermal zero-C inventory, not donor temperature
    ! or an atmospheric heat budget. Both external inputs retain availability.
    r%t0=[v%phase%original_isothermal_temperature_c];r%t1=r%t0;r%solid=[0d0]
    allocate(r%m0(3,1),r%m1(3,1),r%face(3,2),r%source_in(3,1),r%source_out(3,1))
    allocate(r%source_t(3,1),r%boundary_t(3,2),r%transfer(3,3,1))
    allocate(r%inventory_known(3,2),r%source_t_known(3,1),r%boundary_t_known(3,2))
    r%m0(:,1)=scale*[v%phase%liquid0_cm,0d0,v%phase%ice0_cm]
    r%m1(:,1)=scale*[v%phase%liquid1_cm,0d0,v%phase%ice1_cm]
    r%face=0d0;r%source_in=0d0;r%source_out=0d0;r%transfer=0d0
    r%source_in(PE_LIQUID,1)=scale*v%phase%rain_cm
    r%source_in(PE_ICE,1)=scale*v%phase%snowfall_cm
    r%source_out(PE_LIQUID,1)=scale*v%phase%liquid_export_cm
    r%source_out(PE_VAPOR,1)=scale*v%phase%sublimation_cm
    r%transfer(PE_ICE,PE_LIQUID,1)=scale*v%phase%ice_melt_cm
    r%transfer(PE_ICE,PE_VAPOR,1)=scale*v%phase%sublimation_cm
    r%source_t(:,1)=[caloric%rain_donor_temperature_c,0d0,caloric%snow_donor_temperature_c]
    r%source_t_known(:,1)=[caloric%rain_donor_known,.false.,caloric%snow_donor_known]
    r%boundary_t=0d0;r%boundary_t_known=.false.;r%inventory_known=.true.
    r%transfer_known=[.true.];r%solid_known=[.true.]
    r%conduction=caloric%conduction_j_m2;r%conduction_known=caloric%conduction_known
    r%heat=[caloric%external_heat_j_m2];r%heat_known=[caloric%external_heat_known]
    call evaluate_phase_energy13(r,v%energy)
    v%evaluated=v%energy%evaluated;v%admissible=v%energy%admissible;v%status=SE18_CALORIC
    if(v%admissible)then
      v%status=SE18_OK;v%candidate_available=.true.;v%candidate_state=v%observed_state
    endif
    out=v
  end subroutine
end module mod_snow_phase_energy18
