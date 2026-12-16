"""Explicit CURRENT-chart numerical hints on owned operational Shared copies.

Default FALSE keeps the original seeding route. TRUE never imports a prior
inventory/provider: FromPrevious selects charts on copied CURRENT contexts and
encodes only prior produced coordinate metadata with CURRENT native properties.
Any unusable hint returns to the original request with this flag FALSE.
Apply after ground_callback_patch; before shared_probe/quasi/cache/profile.
The request layout changes: recompile every dependent object.
"""
from pathlib import Path


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(('material coordinate hint anchor', old[:110], s.count(old)))
    return s.replace(old, new, 1)


def patch_shared(path):
    path = Path(path); s = path.read_text()
    s = once(s, '  logical::operational_constitutive_probes=.false.\n',
             '  logical::operational_constitutive_probes=.false.\n'
             '  logical::operational_material_coordinate_hint=.false.\n')
    s = once(s, '  logical::point_only\n', '  logical::point_only,encoded_material_hint\n')
    s = once(s, '  type(b2_surface_request_t)::ground_request\n',
             '  type(b2_surface_request_t)::ground_request,unencoded_request\n')
    # Explicit hints require selected CURRENT charts; mode0 guesses cannot be
    # interpreted across subsequent automatic chart changes.
    start = s.index(' recursive subroutine trial_b2_shared_surface(')
    at = s.index('  point_only=.false.\n', start)
    s = s[:at] + '''  if(r%operational_material_coordinate_hint.and..not.present(initial_guess))then
   ! An ordinary call must not label its later internal restart guesses as
   ! externally encoded coordinates. Enter the complete legacy route once.
   unencoded_request=r;unencoded_request%operational_material_coordinate_hint=.false.
   call trial_b2_shared_surface(unencoded_request,y,reference_prescribed_newton,diagnostics_unit, &
    frozen_transfer_jacobian,initial_guess,diagnostic_canopy_topology,dry_condensation_branch, &
    air_condensation_branch,reduced_search_enabled,clear_regime_retry,dry_complementarity_retry, &
    opposite_dry_branch_retry,saturated_regime_retry,operational_point_certificate)
   return
  endif
  encoded_material_hint=r%operational_material_coordinate_hint.and.present(initial_guess)
  if(encoded_material_hint)then
   if(.not.all(ieee_is_finite(initial_guess)))return
   if(.not.allocated(r%operational_wet_context).and..not.allocated(r%operational_ground_context))return
   if(allocated(r%operational_wet_context))then
    if(operational_wet_mode(r%operational_wet_context)<1.or.operational_wet_mode(r%operational_wet_context)>2)return
    call decode_operational_wet_coordinate(r%operational_wet_context,initial_guess(1), &
     branch_chi,branch_hv,branch_hc,wet_status)
    if(wet_status/=0)return
   endif
   if(allocated(r%operational_ground_context))then
    if(operational_ground_mode(r%operational_ground_context)<1.or.operational_ground_mode(r%operational_ground_context)>2)return
    call decode_operational_ground_coordinate(r%operational_ground_context,initial_guess(3), &
     branch_chi,branch_hv,branch_hc,ground_status)
    if(ground_status/=0)return
   endif
  endif
''' + s[at:]
    for kind in ['wet', 'ground']:
        s = once(s, f'    (operational_{kind}_mode(r%operational_{kind}_context)==2.and..not.point_only))then\n',
                 f'    (operational_{kind}_mode(r%operational_{kind}_context)==2.and..not.point_only.and. &\n'
                 '     .not.encoded_material_hint))then\n')
        s = once(s, f'    if(operational_{kind}_mode(r%operational_{kind}_context)==2.and..not.point_only)then\n',
                 f'    if(operational_{kind}_mode(r%operational_{kind}_context)==2.and..not.point_only.and. &\n'
                 '     .not.encoded_material_hint)then\n')
    begin = s.index(' subroutine trial_b2_shared_surface_from_previous(')
    at = s.index('  usable=previous_success%produced.and.previous_success%status==B2_ENERGY_OK\n', begin)
    s = s[:at] + '''  if(r%operational_material_coordinate_hint)then
   call trial_operational_material_from_previous(r,previous_success,y,diagnostics_unit)
   return
  endif
''' + s[at:]
    previous = PREVIOUS.replace('  ! OPTIONAL_CURRENT_JACOBIAN\n', JACOBIAN if 'operational_previous_jacobian=.false.' in s else '')
    # A profiled frozen copy also contains a separate profiling module.
    # Append only inside the actual Shared owner, never that companion.
    owner = s.index('module mod_b2_shared_surface_energy\n')
    end = s.index('\nend module\n', owner)
    s = s[:end] + '\n' + PACK + previous + s[end:]
    path.write_text(s, newline='\n')


def patch_ground(path):
    """The discarded scalar SEARCH has no current operational chart owner."""
    path = Path(path); s = path.read_text()
    s = once(s, '   scalar_request%operational_constitutive_probes=.false.\n',
             '   scalar_request%operational_constitutive_probes=.false.\n'
             '   scalar_request%operational_material_coordinate_hint=.false.\n')
    path.write_text(s, newline='\n')


PACK = ''' subroutine pack_operational_material_hint(r,previous,request,seed,usable)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::previous
  type(b2_surface_request_t),intent(out)::request
  real(real64),intent(inout)::seed(5)
  logical,intent(out)::usable
  real(real64)::t,chi,hc,hv
  integer::mode,status
  request=r;usable=.false.
  if(.not.allocated(r%air_phase_parameters))return
  if(.not.allocated(r%operational_wet_context).and..not.allocated(r%operational_ground_context))return
  if(allocated(request%operational_wet_context))then
   if(.not.previous%operational_wet%available)return
   mode=previous%operational_wet%coordinate_mode
   if(mode/=1.and.mode/=2)return
   t=previous%operational_wet%target_c;chi=previous%operational_wet%target_ice_fraction
   if(.not.all(ieee_is_finite([t,chi])).or.chi<0.or.chi>1)return
   call select_operational_wet_mode(request%operational_wet_context,mode)
   seed(1)=t
   if(mode==2)then
    call observe_b2_condensate_enthalpy(r%air_phase_parameters,t,chi,hc,hv,status)
    if(status/=0)return
    seed(1)=hc/B2_LIQUID_CP
   endif
  endif
  if(allocated(request%operational_ground_context))then
   if(.not.previous%operational_ground%available)return
   mode=previous%operational_ground%coordinate_mode
   if(mode/=1.and.mode/=2)return
   t=previous%operational_ground%target_c;chi=previous%operational_ground%target_ice_fraction
   if(.not.all(ieee_is_finite([t,chi])).or.chi<0.or.chi>1)return
   call select_operational_ground_mode(request%operational_ground_context,mode)
   seed(3)=t
   if(mode==2)then
    call observe_b2_condensate_enthalpy(r%air_phase_parameters,t,chi,hc,hv,status)
    if(status/=0)return
    seed(3)=hc/B2_LIQUID_CP
   endif
  endif
  request%operational_material_coordinate_hint=.true.
  usable=all(ieee_is_finite(seed))
 end subroutine
'''


JACOBIAN = '''  request%operational_jacobian_available=.false.
  if(r%operational_previous_jacobian.and.previous%operational_jacobian_available)then
   if(all(ieee_is_finite(previous%operational_jacobian)))then
    request%operational_jacobian=previous%operational_jacobian
    request%operational_jacobian_key=previous%operational_jacobian_key
    request%operational_jacobian_available=.true.
   endif
  endif
'''

PREVIOUS = ''' subroutine trial_operational_material_from_previous(r,previous,y,diagnostics_unit)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::previous
  type(b2_surface_result_t),intent(out)::y
  integer,optional,intent(in)::diagnostics_unit
  type(b2_surface_request_t)::request,fallback
  real(real64)::seed(5)
  integer::dry_branch,air_branch,reason
  logical::usable
  fallback=r;fallback%operational_material_coordinate_hint=.false.
  usable=previous%produced.and.previous%status==B2_ENERGY_OK
  usable=usable.and.all(ieee_is_finite(previous%temperature)).and.ieee_is_finite(previous%node_q)
  dry_branch=0;air_branch=0
  if(usable)then
   seed(:4)=previous%temperature;seed(5)=1000*previous%node_q
   if(r%lai==0)seed(:2)=previous%temperature(4)
   if(r%canopy_phase_active.and..not.allocated(r%operational_wet_context))seed(1)=r%canopy_temperature_c
   if(r%ground_phase_active.and..not.allocated(r%operational_ground_context))seed(3)=r%ground_temperature_c
   if(r%dew_model==1.and.r%lai>0)then
    dry_branch=previous%dry_condensation_branch
    if(dry_branch/=1.and.dry_branch/=2)usable=.false.
    if(dry_branch==2)then
     if(.not.allocated(r%air_phase_parameters))usable=.false.
     seed(2)=previous%dry_condensate_specific_j_kg/B2_LIQUID_CP
    endif
   endif
   if(r%air_condensate_export)then
    air_branch=1
    if(previous%condensate_air_mm>0)then
     air_branch=2
     if(.not.allocated(r%air_phase_parameters))usable=.false.
     seed(4)=previous%condensate_air_specific_j_kg/B2_LIQUID_CP
    endif
   endif
   if(usable)call pack_operational_material_hint(r,previous,request,seed,usable)
   usable=usable.and.all(ieee_is_finite(seed))
  endif
  if(.not.usable)then
   call trial_b2_shared_surface(fallback,y,diagnostics_unit=diagnostics_unit)
   return
  endif
  ! OPTIONAL_CURRENT_JACOBIAN
  call trial_b2_shared_surface(request,y,initial_guess=seed,dry_condensation_branch=dry_branch, &
   air_condensation_branch=air_branch,diagnostics_unit=diagnostics_unit)
  if(y%produced)then
   y%previous_seed_attempted=.true.;y%previous_seed_accepted=.true.;return
  endif
  reason=y%solver_reason
  if(present(diagnostics_unit))write(diagnostics_unit,*)'OPERATIONAL_CURRENT_MATERIAL_HINT_REJECT', &
   y%status,reason,y%solver_iterations,seed,y%solver_last_temperature,y%solver_last_residual
  call trial_b2_shared_surface(fallback,y,diagnostics_unit=diagnostics_unit)
  y%previous_seed_attempted=.true.;y%previous_seed_fallback_reason=reason
 end subroutine
'''
