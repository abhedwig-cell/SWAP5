"""Join the native wet and ground maps in one shared Newton, on frozen copies.

Order: operational root patch, wet callback patch, then this patch. This file
does not modify the parent-owned ground provider or modern source originals.
"""
from pathlib import Path
import argparse


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(('ground callback anchor count', old[:100], text.count(old)))
    return text.replace(old, new, 1)


def patch_shared(path):
    path = Path(path)
    text = path.read_text()
    text = once(text, ' use mod_operational_b2_wet_callback\n',
        ' use mod_operational_b2_wet_callback\n use mod_operational_b2_ground_callback\n')
    text = once(text, '  type(operational_wet_context_t),allocatable::operational_wet_context\n',
        '  type(operational_wet_context_t),allocatable::operational_wet_context\n'
        '  type(operational_ground_context_t),allocatable::operational_ground_context\n'
        '  logical::operational_constitutive_probes=.false.\n')
    text = once(text, '  type(operational_wet_receipt_t)::operational_wet\n',
        '  type(operational_wet_receipt_t)::operational_wet\n'
        '  type(operational_ground_receipt_t)::operational_ground\n')
    # Wet material state must be CURRENT before any ground supply/reduction.
    late_start = text.index('    call trial_operational_wet_callback(')
    late_end = text.index('    if(.not.y%operational_wet%available)', late_start)
    text = text[:late_start] + '    ! Reuse the EARLY immutable-probe receipt below.\n' + text[late_end:]
    text = once(text, '  y%net_rain_mm=(1-r%cover)*r%rain_mm+can%overflow_mm\n',
        '''  if(allocated(r%operational_wet_context))then
   call trial_operational_wet_callback(r%operational_wet_context,coordinate(1),ew*r%seconds, &
    dry_gradient*r%seconds,can%dry_condensation_mm*(1-chi),can%dry_condensation_mm*chi, &
    x(2),x(4),y%operational_wet)
   if(.not.y%operational_wet%available)return
   if(y%operational_wet%canopy%allocation%mean_wet_fraction/=f.or. &
      y%operational_wet%canopy%allocation%storage_end_mm/=can%storage_end_mm)return
  endif
  y%net_rain_mm=(1-r%cover)*r%rain_mm+can%overflow_mm
''')
    # Decode physical skin temperature before radiation/saturation/transport.
    needle = '  if(air_branch==2)then\n   call decode_b2_condensate_coordinate'
    text = once(text, needle, '''  if(allocated(r%operational_ground_context))then
   call decode_operational_ground_coordinate(r%operational_ground_context,coordinate(3),x(3), &
    y%operational_ground%target_ice_fraction,y%operational_ground%condensed_specific_j_kg,root_status)
   if(root_status/=0)return
  endif
''' + needle)
    # Preserve the WHOLE original soil branch, including optional native soil
    # query callbacks, literally as the context-absent reference.
    start = text.index('  if(r%ground_phase_active)then\n   es=r%air_density')
    end = text.index('  hw=0;hd=0\n', start)
    old_soil = text[start:end]
    soil = '''  if(allocated(r%operational_ground_context))then
   y%ground_potential_vapor_mm=r%air_density*(ground_qsat(r,x(3))-x(5)/1000)/rf*r%seconds
   call trial_operational_ground_callback(r%operational_ground_context,coordinate(3), &
    y%operational_wet%canopy,y%ground_potential_vapor_mm,x(4),y%operational_ground)
   if(.not.y%operational_ground%available)return
   es=y%operational_ground%vapor_mm/r%seconds
   br%candidate_state=y%operational_ground%boesten_candidate
   br%status=BOESTEN_EVAP_AVAILABLE
  else
''' + old_soil + '  endif\n'
    text = text[:start] + soil + text[end:]
    # Ground qsat follows the explicit current phase owner, not its old hint.
    text = once(text, '  if(r%ground_phase_active.and.r%ground_ice.and.t<0)then',
        '  if(r%ground_phase_active.and.(r%ground_ice.or.allocated(r%operational_ground_context)).and.t<0)then')
    text = once(text, '   y%residual(3)=x(3)-r%ground_temperature_c\n',
        '''   if(allocated(r%operational_ground_context))then
    y%residual(3)=y%ground_nonadvective_w_m2-y%g-y%operational_ground%heat_j_m2/r%seconds
    if(y%operational_ground%bare_soil)y%residual(3)=y%residual(3)-y%vapor_surface_w_m2(3) &
     +y%operational_ground%soil_sensible_source_j_m2/r%seconds
   else
    y%residual(3)=x(3)-r%ground_temperature_c
   endif
''')
    text = once(text, '   if(r%caloric_mode.and.r%ground_ice.and.x(3)<0.and..not.r%ground_bare_soil)then',
        '''   if(r%caloric_mode.and.x(3)<0.and. &
    ((allocated(r%operational_ground_context).and..not.y%operational_ground%bare_soil).or. &
     (.not.allocated(r%operational_ground_context).and.r%ground_ice.and..not.r%ground_bare_soil)))then''')
    # The numerical auto-mode is independent of the physical input context.
    text = once(text, '  integer::wet_mode,wet_status\n',
        '  integer::wet_mode,wet_status,ground_mode,ground_status\n  type(b2_surface_request_t)::ground_request\n')
    begin = text.index(' recursive subroutine trial_b2_shared_surface(')
    at = text.index('  y=b2_surface_result_t()\n', begin) + len('  y=b2_surface_result_t()\n')
    arguments = ('ground_request,y,reference_prescribed_newton,diagnostics_unit,frozen_transfer_jacobian,initial_guess, &\n'
        '    diagnostic_canopy_topology,dry_condensation_branch,air_condensation_branch,reduced_search_enabled, &\n'
        '    clear_regime_retry,dry_complementarity_retry,opposite_dry_branch_retry,saturated_regime_retry')
    auto = '''  if(allocated(r%operational_ground_context))then
   if(.not.r%caloric_mode.or..not.r%ground_phase_active.or..not.allocated(r%root_donor_c))return
   if(size(r%root_donor_c)<1)return
   if(.not.valid_operational_ground_context(r%operational_ground_context,r%seconds,r%cover,r%rain_mm, &
    r%canopy_phase_precip_mm,r%hydraulic_capacity_mm,r%root_donor_c(1), &
    r%boesten_parameters,r%boesten_state,r%hydraulic%ponding_depth))return
   if(operational_ground_mode(r%operational_ground_context)==0)then
    ground_request=r
    ground_mode=preferred_operational_ground_mode(r%operational_ground_context)
    call select_operational_ground_mode(ground_request%operational_ground_context,ground_mode)
    call trial_b2_shared_surface(''' + arguments + ''')
    if(y%produced)return
    if(ground_mode==1.and..not.operational_ground_has_material(r%operational_ground_context))then
     if(.not.y%operational_ground%available)return
     if(y%operational_ground%bare_soil.and.y%operational_ground%potential_vapor_mm>=0)return
    endif
    call select_operational_ground_mode(ground_request%operational_ground_context,3-ground_mode)
    call trial_b2_shared_surface(''' + arguments + ''')
    return
   endif
  endif
'''
    text = text[:at] + auto + text[at:]
    text = once(text, '  if(allocated(r%operational_wet_context))allow_reduced=.false.\n',
        '  if(allocated(r%operational_wet_context).or.allocated(r%operational_ground_context))allow_reduced=.false.\n')
    text = once(text, '  if(r%ground_phase_active)x(3)=r%ground_temperature_c\n',
        '''  if(allocated(r%operational_ground_context))then
   if(.not.present(initial_guess).or.operational_ground_mode(r%operational_ground_context)==2)then
    call seed_operational_ground_coordinate(r%operational_ground_context,x(3),ground_status)
    if(ground_status/=0)return
   endif
  elseif(r%ground_phase_active)then
   x(3)=r%ground_temperature_c
  endif
''')
    text = once(text, 'fixed(3)=r%ground_phase_active\n',
        'fixed(3)=r%ground_phase_active.and..not.allocated(r%operational_ground_context)\n')
    text = once(text, '     if(j==2.and.r%dew_model==1.and.dry_branch==2)cycle\n',
        '''     if(j==3.and.allocated(r%operational_ground_context))then
      if(operational_ground_mode(r%operational_ground_context)==2)cycle
     endif
     if(j==2.and.r%dew_model==1.and.dry_branch==2)cycle
''')
    text = once(text, '    if(.not.plus_same.and..not.minus_same)then\n',
        '''    if(allocated(r%operational_ground_context))then
     if(plus%status==0)plus_same=plus_same.and. &
      (plus%operational_ground%bare_soil.eqv.base%operational_ground%bare_soil)
     if(minus%status==0)minus_same=minus_same.and. &
      (minus%operational_ground%bare_soil.eqv.base%operational_ground%bare_soil)
     if(j==3)then
      if(plus%status==0)plus_same=plus_same.and. &
       operational_ground_phase_class(plus%operational_ground)==operational_ground_phase_class(base%operational_ground)
      if(minus%status==0)minus_same=minus_same.and. &
       operational_ground_phase_class(minus%operational_ground)==operational_ground_phase_class(base%operational_ground)
     endif
    endif
    if(.not.plus_same.and..not.minus_same)then
''')
    text = once(text, '   do k=1,5\n    m=k-1+maxloc',
        '''   if(allocated(r%operational_ground_context))then
    ! Invertible row conditioning only; physical residual/merit untouched.
    factor=maxval(abs(a(3,1:5)))
    if(factor>0)a(3,:)=a(3,:)/factor
   endif
   do k=1,5
    m=k-1+maxloc''')
    text = once(text, '   if(r%ground_phase_active)seed(3)=r%ground_temperature_c\n',
        '   if(r%ground_phase_active.and..not.allocated(r%operational_ground_context))seed(3)=r%ground_temperature_c\n')
    # Optional trace observes ONLY a failed numerical recovery. Existing callers
    # without the optional unit retain the same operators and fallback route.
    begin = text.index(' subroutine trial_b2_shared_surface_from_previous(')
    end = text.index('\n end subroutine', begin) + len('\n end subroutine')
    previous = text[begin:end]
    previous = once(previous, ' subroutine trial_b2_shared_surface_from_previous(r,previous_success,y)\n',
        ' subroutine trial_b2_shared_surface_from_previous(r,previous_success,y,diagnostics_unit)\n')
    previous = once(previous, '  type(b2_surface_result_t),intent(out)::y\n',
        '  type(b2_surface_result_t),intent(out)::y\n  integer,optional,intent(in)::diagnostics_unit\n')
    previous = once(previous, '   call trial_b2_shared_surface(r,y,initial_guess=seed,dry_condensation_branch=dry_branch,air_condensation_branch=air_branch)\n',
        '   call trial_b2_shared_surface(r,y,initial_guess=seed,dry_condensation_branch=dry_branch,air_condensation_branch=air_branch,diagnostics_unit=diagnostics_unit)\n')
    previous = once(previous, '   reason=y%solver_reason\n', '''   reason=y%solver_reason
   if(present(diagnostics_unit))then
    write(diagnostics_unit,*)'OPERATIONAL_PREVIOUS_SEED_REJECT status reason iterations dry air; seed; last_x; physical_T; residual; step'
    write(diagnostics_unit,*)y%status,y%solver_reason,y%solver_iterations,dry_branch,air_branch, &
     seed,y%solver_last_x,y%solver_last_temperature,y%solver_last_residual,y%solver_last_step
   endif
''')
    previous = previous.replace('   call trial_b2_shared_surface(r,y)\n',
        '   call trial_b2_shared_surface(r,y,diagnostics_unit=diagnostics_unit)\n')
    text = text[:begin] + previous + text[end:]
    text = once(text, '   if(allocated(r%operational_wet_context))y%operational_wet=base%operational_wet\n',
        '   if(allocated(r%operational_wet_context))y%operational_wet=base%operational_wet\n'
        '   if(allocated(r%operational_ground_context))y%operational_ground=base%operational_ground\n')
    text = patch_point_certificate(text)
    # Observe the FIRST native material evaluation before any failed-evaluate
    # early return or automatic alternate-coordinate retry. Diagnostics only.
    anchor = '   call evaluate(r,x,base,root_environment,topology,dry_branch,air_branch,transfer_geometry)\n'
    text = once(text, anchor, anchor + '''   if(it==1.and.present(diagnostics_unit))then
    write(diagnostics_unit,*)'OPERATIONAL_FIRST_EVALUATE',x,base%status
    if(allocated(r%operational_wet_context))write(diagnostics_unit,*) &
     'OPERATIONAL_FIRST_WET',operational_wet_mode(r%operational_wet_context), &
     base%operational_wet%available,base%operational_wet%status, &
     base%operational_wet%canopy%produced,base%operational_wet%canopy%status, &
     base%operational_wet%canopy%phase%produced,base%operational_wet%canopy%phase%status
    if(allocated(r%operational_ground_context))write(diagnostics_unit,*) &
     'OPERATIONAL_FIRST_GROUND',operational_ground_mode(r%operational_ground_context), &
     base%operational_ground%available,base%operational_ground%status, &
     base%operational_ground%phase%produced,base%operational_ground%phase%status, &
     base%operational_ground%phase%infiltration,base%operational_ground%phase%runoff, &
     base%operational_ground%phase%candidate%water%liquid, &
     base%operational_ground%phase%candidate%water%ice, &
     base%operational_ground%phase%candidate%snow_ice,base%operational_ground%phase%pond_liquid
   endif
''')
    path.write_text(text, newline='\n')


def patch_point_certificate(text):
    start = text.index(' recursive subroutine trial_b2_shared_surface(')
    end = text.index('\n', start)
    signature = text[start:end]
    text = once(text, signature, signature[:-1] + ',operational_point_certificate)')
    text = once(text, '  logical::bare,fixed(5),use_reference,use_frozen,in_hull,plus_same,minus_same,base_dew\n',
        '  logical::point_only\n  logical::bare,fixed(5),use_reference,use_frozen,in_hull,plus_same,minus_same,base_dew\n')
    text = once(text, '  logical,optional,intent(in)::reference_prescribed_newton\n',
        '  logical,optional,intent(in)::reference_prescribed_newton\n'
        '  logical,optional,intent(in)::operational_point_certificate\n')
    text = once(text, '    if(initial_guess(j)<=-50.or.initial_guess(j)>=65)candidate_range=.false.\n',
        '''    if(j==1.and.allocated(r%operational_wet_context))then
     if(operational_wet_mode(r%operational_wet_context)==2)cycle
    endif
    if(j==3.and.allocated(r%operational_ground_context))then
     if(operational_ground_mode(r%operational_ground_context)==2)cycle
    endif
    if(initial_guess(j)<=-50.or.initial_guess(j)>=65)candidate_range=.false.
''')
    at = text.index('  y=b2_surface_result_t()\n', start) + len('  y=b2_surface_result_t()\n')
    text = text[:at] + '''  point_only=.false.
  if(present(operational_point_certificate))point_only=operational_point_certificate
  if(present(operational_point_certificate))then
   if(operational_point_certificate)then
    if(.not.present(initial_guess))return
    if(r%air_condensate_export)then
     if(.not.present(air_condensation_branch))return
     if(air_condensation_branch==0)return
    endif
    if(r%dew_model==1.and.r%lai>0)then
     if(.not.present(dry_condensation_branch))return
     if(dry_condensation_branch==0)return
    endif
    if(allocated(r%operational_wet_context))then
     if(operational_wet_mode(r%operational_wet_context)==0)return
    endif
    if(allocated(r%operational_ground_context))then
     if(operational_ground_mode(r%operational_ground_context)==0)return
    endif
   endif
  endif
''' + text[at:]
    text = once(text, '   if(.not.present(initial_guess).or.operational_wet_mode(r%operational_wet_context)==2)then\n',
        '''   if(.not.present(initial_guess).or. &
    (operational_wet_mode(r%operational_wet_context)==2.and..not.point_only))then
''')
    text = once(text, '   if(.not.present(initial_guess).or.operational_ground_mode(r%operational_ground_context)==2)then\n',
        '''   if(.not.present(initial_guess).or. &
    (operational_ground_mode(r%operational_ground_context)==2.and..not.point_only))then
''')
    text = once(text, '    if(wet_status/=0)return\n',
        """    if(wet_status/=0)return
    if(operational_wet_mode(r%operational_wet_context)==2.and..not.point_only)then
     if(preferred_operational_wet_mode(r%operational_wet_context)==1)then
      call observe_b2_condensate_enthalpy(r%air_phase_parameters,0d0,.5d0,branch_hc,branch_hv,wet_status)
      if(wet_status/=0)return
      x(1)=branch_hc/B2_LIQUID_CP
     endif
    endif
""")
    text = once(text, '    if(ground_status/=0)return\n',
        """    if(ground_status/=0)return
    if(operational_ground_mode(r%operational_ground_context)==2.and..not.point_only)then
     if(preferred_operational_ground_mode(r%operational_ground_context)==1)then
      call observe_b2_condensate_enthalpy(r%air_phase_parameters,0d0,.5d0,branch_hc,branch_hv,ground_status)
      if(ground_status/=0)return
      x(3)=branch_hc/B2_LIQUID_CP
     endif
    endif
""")
    text = once(text, '   norm=maxval(abs(base%residual))\n',
        '''   if(present(operational_point_certificate))then
    if(operational_point_certificate.and.allocated(r%operational_wet_context))then
     if(base%operational_wet%empty_gauge.or.base%mean_wet_fraction==0) &
      base%residual(1)=base%canopy_nonadvective_w_m2-base%operational_wet%heat_j_m2/r%seconds
    endif
   endif
   norm=maxval(abs(base%residual))
''')
    text = once(text, '   if(use_frozen)then\n    ! Quasi-Newton preconditioner only:',
        '''   if(present(operational_point_certificate))then
    if(operational_point_certificate)then
     y=base;y%produced=.false.;y%status=B2_ENERGY_SOLVE
     y%solver_reason=30;y%solver_iterations=it
     return ! No FD, line search, continuation, alternate root or acceptance.
    endif
   endif
   if(use_frozen)then
    ! Quasi-Newton preconditioner only:''')
    text = once(text, '   if(topology/=0)return\n',
        '''   if(present(operational_point_certificate))then
    if(operational_point_certificate)return
   endif
   if(topology/=0)return
''')
    text = once(text, ' public::trial_b2_shared_surface_from_previous\n',
        ' public::trial_b2_shared_surface_from_previous,certify_operational_shared_phase_point\n')
    text = once(text, '\nend module\n', '\n' + POINT_CERTIFICATE + '\nend module\n')
    return text


POINT_CERTIFICATE = '''
 subroutine certify_operational_shared_phase_point(r,previous,fresh)
  use iso_fortran_env,only:real128
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::previous
  type(b2_surface_result_t),intent(out)::fresh
  type(b2_surface_request_t)::request
  real(real64)::seed(5),t,chi,hc,hv,m,exported
  real(real128)::pre_mass
  integer::mode,status,dry_branch,air_branch
  logical::ok
  fresh=b2_surface_result_t()
  if(.not.previous%produced.or.previous%status/=B2_ENERGY_OK)return
  request=r
  seed(:4)=previous%temperature;seed(5)=1000*previous%node_q
  if(allocated(request%operational_wet_context))then
   if(.not.previous%operational_wet%available)return
   mode=previous%operational_wet%coordinate_mode
   call select_operational_wet_mode(request%operational_wet_context,mode)
   m=previous%operational_wet%canopy%phase%candidate%water%liquid+ &
     previous%operational_wet%canopy%phase%candidate%water%ice
   t=previous%operational_wet%target_c;chi=previous%operational_wet%target_ice_fraction
   if(m>0)then
    t=previous%operational_wet%canopy%phase%candidate%water%temperature
    chi=previous%operational_wet%canopy%phase%candidate%water%ice/m
   elseif(any(previous%operational_wet%canopy%phase%caloric%source_out(:,1)>0))then
    ! The material/vapor export has an actual native donor temperature.
    t=previous%operational_wet%canopy%phase%caloric%t1(1)
    if(t/=0)chi=merge(1d0,0d0,t<0)
   endif
   call encode(mode,t,chi,seed(1),ok)
   if(.not.ok)return
  endif
  if(allocated(request%operational_ground_context))then
   if(.not.previous%operational_ground%available)return
   mode=previous%operational_ground%coordinate_mode
   call select_operational_ground_mode(request%operational_ground_context,mode)
   t=previous%operational_ground%target_c;chi=previous%operational_ground%target_ice_fraction
   m=previous%operational_ground%phase%candidate%water%liquid+ &
     previous%operational_ground%phase%candidate%water%ice
   if(m>0)then
    t=previous%operational_ground%phase%candidate%water%temperature
   elseif(any(previous%operational_ground%phase%caloric%source_out(:,1)>0))then
    t=previous%operational_ground%phase%caloric%t1(1)
   endif
   ! Native ground drains LIQUID only: reconstruct phase fraction BEFORE
   ! drain, AFTER vapor, rather than the biased retained I/(I+L).
   pre_mass=sum(real(previous%operational_ground%phase%caloric%m1(:,1),real128))+ &
     real(previous%operational_ground%phase%caloric%source_out(1,1),real128)
   if(pre_mass>0)chi=real(real(previous%operational_ground%phase%caloric%m1(3,1),real128)/pre_mass,real64)
   if(t/=0)chi=merge(1d0,0d0,t<0)
   call encode(mode,t,chi,seed(3),ok)
   if(.not.ok)return
  endif
  dry_branch=previous%dry_condensation_branch;air_branch=previous%air_condensation_branch
  if(r%dew_model==1.and.dry_branch==2)seed(2)=previous%dry_condensate_specific_j_kg/B2_LIQUID_CP
  if(air_branch==2)seed(4)=previous%condensate_air_specific_j_kg/B2_LIQUID_CP
  call trial_b2_shared_surface(request,fresh,initial_guess=seed,dry_condensation_branch=dry_branch, &
   air_condensation_branch=air_branch,reduced_search_enabled=.false.,clear_regime_retry=.false., &
   dry_complementarity_retry=.false.,opposite_dry_branch_retry=.false.,saturated_regime_retry=.false., &
   operational_point_certificate=.true.)
 contains
  subroutine encode(kind,temperature,ice_fraction,value,available)
   integer,intent(in)::kind
   real(real64),intent(in)::temperature,ice_fraction
   real(real64),intent(out)::value
   logical,intent(out)::available
   value=temperature;available=kind==1
   if(kind/=2)return
   available=.false.
   if(.not.allocated(request%air_phase_parameters))return
   call observe_b2_condensate_enthalpy(request%air_phase_parameters,temperature,ice_fraction,hc,hv,status)
   if(status/=0)return
   value=hc/B2_LIQUID_CP;available=.true.
  end subroutine
 end subroutine
'''


def patch_canopy(path):
    """Reuse the SAME wet receipt certificate; its fresh point is not a solve."""
    path = Path(path)
    text = path.read_text()
    text = once(text, ' public::trial_operational_canopy_closure,trial_operational_canopy_one_newton\n',
        ' public::trial_operational_canopy_closure,trial_operational_canopy_one_newton\n'
        ' public::certify_operational_canopy_receipt\n')
    text = once(text, '   if(allocated(local%operational_wet_context))deallocate(local%operational_wet_context)\n',
        '''   if(.not.allocated(local%operational_ground_context))then
    if(allocated(local%operational_wet_context))deallocate(local%operational_wet_context)
   endif
''')
    text = once(text, '   call trial_b2_shared_surface_from_previous(local,surface,fresh)\n',
        '''   if(allocated(local%operational_ground_context))then
    call certify_operational_shared_phase_point(local,surface,fresh)
   else
    call trial_b2_shared_surface_from_previous(local,surface,fresh)
   endif
''')
    text = patch_canopy_certificate_diagnostics(text)
    path.write_text(text, newline='\n')


def patch_canopy_certificate_diagnostics(text):
    start = text.index(' subroutine certify_operational_canopy_receipt(')
    end = text.index('\n  end subroutine', start)
    body = text[start:end]
    body = once(body, '   valid=.false.\n',
        '   valid=.false.;mass_error=huge(1d0);energy_error=huge(1d0);legacy_invalid=.false.\n')
    body = once(body, '   type(b2_canopy_demand_comparison_t)::original,comparison\n',
        '   type(b2_canopy_demand_comparison_t)::original,comparison,legacy\n   logical::legacy_invalid\n')
    # A hybrid old EW / fresh dry allocation is not an actual operator. Keep
    # successful old controls literal; on refusal re-evaluate the ACTUAL fresh
    # self-map. All actual original-to-fresh gross bounds below are unchanged.
    anchor = '''   if(.not.comparison%comparison_valid)return
'''
    body = once(body, anchor, '''   if(.not.comparison%comparison_valid)then
    legacy=comparison;legacy_invalid=.true.
    call compare_b2_phase_canopy_demands(p,canopy_base,r%canopy_capacity_mm,input%rain,input%snow, &
     input%rain_c,input%snow_c,fresh%temperature(4),fresh%canopy_potential_vapor_mm, &
     fresh%canopy_potential_vapor_mm,q,comparison,min(0d0,fresh%dry_potential_vapor_mm), &
     fresh%dry_condensate_liquid_mm,fresh%dry_condensate_ice_mm,fresh%temperature(2))
    write(6,*)'OPERATIONAL_CANOPY_ACTUAL_SELF_MAP legacyValid actualValid legacyStatus actualStatus', &
     legacy%comparison_valid,comparison%comparison_valid,legacy%status,comparison%status
    write(6,*)'OPERATIONAL_CANOPY_LEGACY_HYBRID previousProduced currentProduced previousPhaseStatus currentPhaseStatus', &
     legacy%previous%produced,legacy%current%produced,legacy%previous%phase%status,legacy%current%phase%status
    write(6,*)'OPERATIONAL_CANOPY_FRESH_ACTUAL_INPUT EWold EWfresh nodeC dryDemand dryL dryI dryC sameQ', &
     surface%canopy_potential_vapor_mm,fresh%canopy_potential_vapor_mm,fresh%temperature(4), &
     min(0d0,fresh%dry_potential_vapor_mm),fresh%dry_condensate_liquid_mm,fresh%dry_condensate_ice_mm,fresh%temperature(2),q
   endif
'''+anchor)
    body = once(body, '   surface=fresh;valid=.true.', '''   if(legacy_invalid)write(6,*)'OPERATIONAL_CANOPY_ACTUAL_SELF_GROSS_GATES_PASSED massError energyError tolerance', &
    mass_error,energy_error,tolerance
   surface=fresh;valid=.true.
''')
    guards = [
        ('info%evaluations>=64', 'evaluation_budget'),
        ('.not.fresh%produced', 'fresh_full_point'),
        ('abs(r%seconds*fresh%canopy_nonadvective_w_m2-q)>tolerance', 'fresh_canopy_energy'),
        ('.not.original%comparison_valid', 'original_demand_comparison'),
        ('.not.comparison%comparison_valid', 'fresh_demand_comparison'),
        ('.not.allocated(fresh%root_sink_cm_day).or..not.allocated(surface%root_sink_cm_day)', 'root_sink_unallocated'),
        ('size(fresh%root_sink_cm_day)/=size(surface%root_sink_cm_day)', 'root_sink_shape'),
        ('mass_error>1d-12.or.energy_error>tolerance', 'gross_mass_energy'),
    ]
    for condition, stage in guards:
        body = once(body, '   if('+condition+')return\n',
            "   if("+condition+")then\n    call report_wet_certificate('"+stage+"');return\n   endif\n")
    guard = '''   if(any(original%current%phase%caloric%m1/=pool%phase%caloric%m1).or. &
      any(original%current%phase%caloric%source_out/=pool%phase%caloric%source_out).or. &
      any(original%current%phase%caloric%source_in/=pool%phase%caloric%source_in))return
'''
    body = once(body, guard, guard[:-7]+'''then
    call report_wet_certificate('original_exact_material_ports');return
   endif
''')
    return text[:start]+body+WET_CERTIFICATE_DIAGNOSTICS+text[end:]


WET_CERTIFICATE_DIAGNOSTICS = '''
 contains
  subroutine report_wet_certificate(stage)
   character(*),intent(in)::stage
   write(6,*)'OPERATIONAL_WET_CERTIFICATE_FAILURE stage',stage
   write(6,*)'OPERATIONAL_WET_CERTIFICATE_MARGINS massError energyError tolerance dt Q freshNonadv', &
    mass_error,energy_error,tolerance,r%seconds,q,fresh%canopy_nonadvective_w_m2
   write(6,*)'OPERATIONAL_WET_CERTIFICATE_SURFACE originalProduced freshProduced freshStatus reason iterations T nodeQ residual', &
    surface%produced,fresh%produced,fresh%status,fresh%solver_reason,fresh%solver_iterations, &
    fresh%temperature,fresh%node_q,fresh%residual
   write(6,*)'OPERATIONAL_WET_CERTIFICATE_BASE L I T snowI C rain snow rainC snowC', &
    canopy_base%water%liquid,canopy_base%water%ice,canopy_base%water%temperature,canopy_base%snow_ice, &
    r%canopy_capacity_mm,input%rain,input%snow,input%rain_c,input%snow_c
   write(6,*)'OPERATIONAL_WET_CERTIFICATE_INPUT nodeC EW dryDemand dryL dryI dryC', &
    surface%temperature(4),surface%canopy_potential_vapor_mm,min(0d0,surface%dry_potential_vapor_mm), &
    surface%dry_condensate_liquid_mm,surface%dry_condensate_ice_mm,surface%temperature(2)
   write(6,*)'OPERATIONAL_WET_CERTIFICATE_COMPARISONS originalValid originalStatus freshValid freshStatus', &
    original%comparison_valid,original%status,comparison%comparison_valid,comparison%status
   if(allocated(original%current%phase%caloric%m1).and.allocated(pool%phase%caloric%m1))then
    write(6,*)'OPERATIONAL_WET_CERTIFICATE_EXACT_DIFF M1 sourceOut sourceIn', &
     maxval(abs(original%current%phase%caloric%m1-pool%phase%caloric%m1)), &
     maxval(abs(original%current%phase%caloric%source_out-pool%phase%caloric%source_out)), &
     maxval(abs(original%current%phase%caloric%source_in-pool%phase%caloric%source_in))
   endif
   call report_wet_phase('CURRENT',pool%phase)
   call report_wet_phase('ORIGINAL_PREVIOUS',original%previous%phase)
   call report_wet_phase('ORIGINAL_CURRENT',original%current%phase)
   call report_wet_phase('FRESH_CURRENT',comparison%current%phase)
  end subroutine
  subroutine report_wet_phase(name,phase)
   character(*),intent(in)::name
   type(b2_phase_pool_result_t),intent(in)::phase
   write(6,*)'OPERATIONAL_WET_CERTIFICATE_PHASE ',name,' produced status nativeStatus ledgerStatus admissible L I T snowI', &
    phase%produced,phase%status,phase%native_status,phase%ledger%status,phase%ledger%admissible, &
    phase%candidate%water%liquid,phase%candidate%water%ice,phase%candidate%water%temperature,phase%candidate%snow_ice
   if(allocated(phase%caloric%m0))write(6,*)'OPERATIONAL_WET_CERTIFICATE_M0 ',name,phase%caloric%m0
   if(allocated(phase%caloric%m1))write(6,*)'OPERATIONAL_WET_CERTIFICATE_M1 ',name,phase%caloric%m1
   if(allocated(phase%caloric%source_in))write(6,*)'OPERATIONAL_WET_CERTIFICATE_SOURCE_IN ',name,phase%caloric%source_in
   if(allocated(phase%caloric%source_out))write(6,*)'OPERATIONAL_WET_CERTIFICATE_SOURCE_OUT ',name,phase%caloric%source_out
   if(allocated(phase%caloric%source_t))write(6,*)'OPERATIONAL_WET_CERTIFICATE_SOURCE_T ',name,phase%caloric%source_t
   if(allocated(phase%caloric%heat))write(6,*)'OPERATIONAL_WET_CERTIFICATE_HEAT ',name,phase%caloric%heat
   if(allocated(phase%caloric%t0))write(6,*)'OPERATIONAL_WET_CERTIFICATE_T0_T1 ',name,phase%caloric%t0,phase%caloric%t1
   if(allocated(phase%ledger%energy_residual))write(6,*)'OPERATIONAL_WET_CERTIFICATE_ENERGY_RESIDUAL ',name,phase%ledger%energy_residual
  end subroutine
'''


def patch_ground(path):
    path = Path(path)
    text = path.read_text()
    text = once(text, ' use iso_fortran_env,only:real64\n', ' use iso_fortran_env,only:real64,int64\n')
    text = once(text, ' use mod_b2_shared_surface_energy\n',
        ' use mod_b2_shared_surface_energy\n use mod_operational_b2_ground_callback\n'
        ' use mod_operational_b2_wet_callback\n use mod_b2_canopy_interval,only:B2_CANOPY_OK\n')
    text = once(text, ' use mod_operational_b2_canopy_closure,only:trial_operational_canopy_closure\n',
        ' use mod_operational_b2_canopy_closure,only:trial_operational_canopy_closure, &\n'
        '  certify_operational_canopy_receipt,operational_canopy_closure_info_t\n')
    text = once(text, ' public::trial_operational_ground_closure\n',
        ' public::trial_operational_ground_closure,trial_operational_ground_one_newton\n')
    text = once(text, '\nend module\n', '\n' + COUPLED_WRAPPER + '\nend module\n')
    path.write_text(text, newline='\n')


COUPLED_WRAPPER = '''
 subroutine trial_operational_ground_one_newton(p,ground_base,canopy_base,r,y,ground,canopy, &
  drain_to_soil_mm,available,input_forcing,information,previous_surface)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::ground_base,canopy_base
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(out)::y
  type(b2_phase_pool_result_t),intent(out)::ground
  type(b2_phase_canopy_result_t),intent(out)::canopy
  real(real64),intent(out)::drain_to_soil_mm
  logical,intent(out)::available
  type(b2_phase_pool_forcing_t),optional,intent(in)::input_forcing
  type(operational_ground_closure_info_t),optional,intent(out)::information
  type(b2_surface_result_t),optional,intent(in)::previous_surface
  type(b2_phase_pool_forcing_t)::incoming,caught,zero
  type(b2_surface_request_t)::request,scalar_request
  type(b2_surface_result_t)::surface,certificate,scalar_seed,diagnostic_surface
  type(b2_phase_pool_result_t)::scalar_ground
  type(b2_phase_canopy_result_t)::scalar_canopy
  type(operational_ground_closure_info_t)::info,scalar_info
  type(operational_canopy_closure_info_t)::wet_info
  real(real64)::coordinate,t,chi,hc,mass_error,energy_error,ground_error,ground_energy,tolerance,wet_q,scalar_drain
  integer::status,trace_status
  integer(int64)::scalar_started,scalar_finished,scalar_rate
  integer(int64),save::scalar_search_calls=0
  character(8)::trace_value
  logical::ok,trace_shared,failure_trace
  y=b2_surface_result_t();ground=b2_phase_pool_result_t();canopy=b2_phase_canopy_result_t()
  available=.false.;drain_to_soil_mm=0;info=operational_ground_closure_info_t()
  certificate=b2_surface_result_t()
  mass_error=huge(1d0);energy_error=huge(1d0);ground_error=huge(1d0);tolerance=huge(1d0);wet_q=0
  ok=.false.
  trace_value=''
  call get_environment_variable('SWAP_OPERATIONAL_TRACE',trace_value,status=trace_status)
  trace_shared=trace_status==0.and.trim(trace_value)=='1'
  trace_value=''
  call get_environment_variable('SWAP_OPERATIONAL_FAILURE_TRACE',trace_value,status=trace_status)
  failure_trace=trace_status==0.and.trim(trace_value)=='1'
  if(present(information))information=info
  if(.not.r%caloric_mode.or..not.r%caloric_inputs_available)then
   call report_pre('caloric_inputs',1);return
  endif
  if(.not.allocated(r%root_donor_c))then
   call report_pre('root_donor_unallocated',1);return
  endif
  if(size(r%root_donor_c)<1.or.r%seconds<=0)then
   call report_pre('root_donor_shape_or_duration',1);return
  endif
  incoming=b2_phase_pool_forcing_t()
  if(present(input_forcing))then
   incoming=input_forcing
  else
   incoming%rain=r%rain_mm;incoming%rain_c=r%rain_temperature_c
  endif
  if(incoming%rain/=r%rain_mm)then
   call report_pre('incoming_rain_binding',1);return
  endif
  incoming%soil_donor_c=r%root_donor_c(1)
  caught=b2_phase_pool_forcing_t()
  caught%rain=r%cover*incoming%rain;caught%snow=r%cover*incoming%snow
  caught%rain_c=incoming%rain_c;caught%snow_c=incoming%snow_c
  request=r;request%canopy_phase_precip_mm=caught%rain+caught%snow
  request%air_phase_parameters=p;request%saturation_model=2;request%dew_model=1
  request%air_condensate_export=.true.;request%ground_phase_active=.true.
  if(allocated(request%operational_ground_context))deallocate(request%operational_ground_context)
  allocate(request%operational_ground_context)
  call prepare_operational_ground_context(p,ground_base,incoming,r%cover,r%seconds,r%hydraulic_capacity_mm, &
   r%root_donor_c(1),r%boesten_parameters,r%boesten_state,request%operational_ground_context,status, &
   r%hydraulic%ponding_depth)
  if(status/=0)then
   call report_pre('prepare_ground_context',status);return
  endif
  call seed_operational_ground_coordinate(request%operational_ground_context,coordinate,status)
  if(status/=0)then
   call report_pre('seed_ground_coordinate',status);return
  endif
  call decode_operational_ground_coordinate(request%operational_ground_context,coordinate,t,chi,hc,status)
  if(status/=0)then
   call report_pre('decode_ground_coordinate',status);return
  endif
  request%ground_temperature_c=t;request%ground_ice=t<0.or.chi>0
  request%ground_bare_soil=.false. ! CURRENT provider receipt determines this branch.
  if(allocated(request%operational_wet_context))deallocate(request%operational_wet_context)
  if(r%lai>0)then
   request%canopy_phase_active=.true.
   request%canopy_temperature_c=canopy_base%water%temperature
   request%canopy_water_temperature0_c=canopy_base%water%temperature
   request%canopy_ice=canopy_base%water%ice>0.or.canopy_base%water%temperature<0
   allocate(request%operational_wet_context)
   call prepare_operational_wet_context(p,canopy_base,r%canopy_capacity_mm,caught,request%operational_wet_context,status)
   if(status/=0)then
    call report_pre('prepare_wet_context',status);return
   endif
  else
   if(r%cover/=0.or.r%storage_mm/=0.or.r%canopy_capacity_mm/=0.or. &
    canopy_base%water%liquid+canopy_base%water%ice/=0)then
    call report_pre('absent_canopy_binding',1);return
   endif
   request%canopy_phase_active=.false.
  endif
  if(present(previous_surface))then
   ! Caller-owned numerical coordinates only. The public helper rebuilds all
   ! operators and retains the original complete native fallback on failure.
   if(trace_shared)then
    call trial_b2_shared_surface_from_previous(request,previous_surface,surface,diagnostics_unit=6)
   else
    call trial_b2_shared_surface_from_previous(request,previous_surface,surface)
   endif
  else
   call trial_b2_shared_surface(request,surface)
  endif
  if(.not.surface%produced)then
   call system_clock(scalar_started)
   scalar_search_calls=scalar_search_calls+1
   ! Bounded reference SEARCH in any material regime. No reference physical
   ! operator, stock, handback or flux is adopted: ONLY coordinates are used.
   ! Its physical objects
   ! NEVER become this trial's outputs. The current callback graph must solve
   ! afresh and pass its own complete phase/gross-channel certificate below.
   scalar_request=r
   scalar_request%operational_constitutive_probes=.false.
   if(allocated(scalar_request%operational_wet_context))deallocate(scalar_request%operational_wet_context)
   if(allocated(scalar_request%operational_ground_context))deallocate(scalar_request%operational_ground_context)
   call trial_operational_ground_closure(p,ground_base,canopy_base,scalar_request,scalar_seed,scalar_ground, &
    scalar_canopy,scalar_drain,ok,incoming,scalar_info)
   write(6,*)'OPERATIONAL_SCALAR_SEED available status evaluations physical_T node_q; CURRENT callback recertification required'
   write(6,*)ok,scalar_info%status,scalar_info%evaluations,scalar_seed%temperature,scalar_seed%node_q
   if(ok.and.scalar_seed%produced)then
    if(trace_shared)then
     call trial_b2_shared_surface_from_previous(request,scalar_seed,surface,diagnostics_unit=6)
    else
     call trial_b2_shared_surface_from_previous(request,scalar_seed,surface)
    endif
   endif
   call system_clock(scalar_finished,count_rate=scalar_rate)
   if(scalar_rate>0)write(6,*)'OPERATIONAL_SCALAR_RECOVERY_COST count seconds reference_available current_produced', &
    scalar_search_calls,real(scalar_finished-scalar_started,real64)/real(scalar_rate,real64),ok,surface%produced
  endif
  info%evaluations=1;info%status=surface%status
  if(.not.surface%produced)then
   if(failure_trace)then
    ! Observation-only replay of THIS immutable request. The result is NEVER
    ! selected or promoted, even if it happens to produce a root.
    if(present(previous_surface))then
     call trial_b2_shared_surface_from_previous(request,previous_surface,diagnostic_surface,diagnostics_unit=6)
    else
     call trial_b2_shared_surface(request,diagnostic_surface,diagnostics_unit=6)
    endif
    write(6,*)'OPERATIONAL_UNADMITTED_FAILURE_TRACE',diagnostic_surface%produced, &
     diagnostic_surface%status,diagnostic_surface%solver_reason
   endif
   write(6,*)'OPERATIONAL_FAILED_SURFACE_SUPPORT f dry_potential dryL dryI S0 C caught seconds', &
    surface%mean_wet_fraction,surface%dry_potential_vapor_mm,surface%dry_condensate_liquid_mm, &
    surface%dry_condensate_ice_mm,r%storage_mm,r%canopy_capacity_mm,request%canopy_phase_precip_mm,r%seconds
   ! Diagnostic projection only: no failed physical flux, state, forcing or
   ! phase receipt is published as an available operational result.
   y%status=surface%status
   y%solver_reason=surface%solver_reason;y%solver_iterations=surface%solver_iterations
   y%solver_attempt=surface%solver_attempt;y%solver_one_sided_columns=surface%solver_one_sided_columns
   y%solver_last_x=surface%solver_last_x;y%solver_last_residual=surface%solver_last_residual
   y%solver_last_temperature=surface%solver_last_temperature
   y%solver_last_step=surface%solver_last_step;y%solver_last_candidate=surface%solver_last_candidate
   y%previous_seed_attempted=surface%previous_seed_attempted
   y%previous_seed_accepted=surface%previous_seed_accepted
   y%previous_seed_fallback_reason=surface%previous_seed_fallback_reason
  endif
  if(.not.surface%produced.or..not.surface%operational_ground%available)then
   call report_post('shared_or_ground_unavailable');goto 980
  endif
  tolerance=1d-5*r%seconds
  if(r%lai>0)then
   if(.not.surface%operational_wet%available)then
    call report_post('wet_unavailable');goto 980
   endif
   wet_q=surface%operational_wet%heat_j_m2
   certificate=surface
   call certify_operational_canopy_receipt(p,canopy_base,r,request,caught,tolerance,wet_info, &
    certificate,surface%operational_wet%canopy,wet_q,ok)
   if(.not.ok)then
    call report_post('certify_canopy_receipt');goto 980
   endif
  else
   call certify_operational_shared_phase_point(request,surface,certificate)
   if(.not.certificate%produced)then
    call report_post('bare_full_point_certificate');goto 980
   endif
  endif
  info%evaluations=2
  call compare_operational_ground_receipts(surface%operational_ground,certificate%operational_ground, &
   mass_error,energy_error,ok)
  if(.not.ok.or.mass_error>1d-12.or.energy_error>tolerance)then
   call report_post('compare_ground_receipts');goto 980
  endif
  ! Full source quantities, rather than cancelling net residuals. The SAME
  ! underlying shared/native root operators were evaluated at actual PW31 T.
  mass_error=max(mass_error,maxval(abs([certificate%soil_mm-surface%soil_mm, &
   certificate%interception_mm-surface%interception_mm,certificate%dew_mm-surface%dew_mm, &
   certificate%transpiration_mm-surface%transpiration_mm, &
   certificate%potential_transpiration_mm-surface%potential_transpiration_mm, &
   certificate%storage_end_mm-surface%storage_end_mm, &
   certificate%reference_vapor_mm-surface%reference_vapor_mm, &
   certificate%condensate_air_mm-surface%condensate_air_mm, &
   certificate%condensate_air_liquid_mm-surface%condensate_air_liquid_mm, &
   certificate%condensate_air_ice_mm-surface%condensate_air_ice_mm, &
   certificate%dry_condensation_mm-surface%dry_condensation_mm, &
   certificate%dry_condensate_liquid_mm-surface%dry_condensate_liquid_mm, &
   certificate%dry_condensate_ice_mm-surface%dry_condensate_ice_mm])))
  if(.not.allocated(surface%root_sink_cm_day).or..not.allocated(certificate%root_sink_cm_day))then
   call report_post('root_sink_unallocated');goto 980
  endif
  if(size(surface%root_sink_cm_day)/=size(certificate%root_sink_cm_day))then
   call report_post('root_sink_shape');goto 980
  endif
  mass_error=max(mass_error,maxval(abs(surface%root_sink_cm_day-certificate%root_sink_cm_day))*r%seconds/8640d0)
  energy_error=max(energy_error,r%seconds*max( &
   maxval(abs(certificate%component_rn_w_m2-surface%component_rn_w_m2)), &
   maxval(abs(certificate%component_h_w_m2-surface%component_h_w_m2)), &
   maxval(abs(certificate%vapor_surface_w_m2-surface%vapor_surface_w_m2)), &
   abs(certificate%g-surface%g),abs(certificate%vapor_air_w_m2-surface%vapor_air_w_m2), &
   abs(certificate%root_liquid_w_m2-surface%root_liquid_w_m2), &
   abs(certificate%condensate_air_w_m2-surface%condensate_air_w_m2)))
  if(mass_error>1d-12.or.energy_error>tolerance)then
   call report_post('full_surface_gross_channels');goto 980
  endif
  ground_error=(certificate%ground_nonadvective_w_m2-certificate%g)*r%seconds &
   -surface%operational_ground%heat_j_m2
  if(surface%operational_ground%bare_soil)ground_error=ground_error &
   -certificate%vapor_surface_w_m2(3)*r%seconds+surface%operational_ground%soil_sensible_source_j_m2
  if(abs(ground_error)>tolerance)then
   call report_post('ground_energy_closure');goto 980
  endif
  if(r%lai>0)then
   if(abs(certificate%canopy_nonadvective_w_m2*r%seconds-wet_q)>tolerance)then
    call report_post('canopy_energy_closure');goto 980
   endif
   canopy=surface%operational_wet%canopy
  else
   ! True absent canopy: a real empty native ledger, no epsilon leaf/store.
   zero=b2_phase_pool_forcing_t()
   call trial_b2_surface_phase_pool(p,canopy_base,zero,canopy%phase)
   if(.not.canopy%phase%produced)then
    call report_post('absent_canopy_empty_ledger');goto 980
   endif
   canopy%produced=.true.;canopy%status=0;canopy%allocation%status=B2_CANOPY_OK
  endif
  ! Retain ALL ORIGINAL native physical operators/receipts/forcing/carry.
  ! The actual-phase point above is a certificate, never a repair/replacement.
  y=surface;ground=surface%operational_ground%phase
  drain_to_soil_mm=surface%operational_ground%drain_mm
  info%bare_soil=surface%operational_ground%bare_soil
  info%soil_vapor_mm=surface%operational_ground%soil_vapor_mm
  info%pool_vapor_mm=surface%operational_ground%pool_vapor_mm
  info%accepted_forcing=surface%operational_ground%forcing
  info%energy_residual_j_m2=ground_error
  info%observable_certificate=.true.;info%status=0;available=.true.
980 continue
  if(.not.available.and.info%status==0)info%status=1
  if(present(information))information=info
 contains
  subroutine report_post(stage)
   character(*),intent(in)::stage
   write(6,*)'OPERATIONAL_POST_SHARED_FAILURE stage',stage
   call report_inputs()
   write(6,*)'OPERATIONAL_POST_CURRENT produced status reason wetAvailable groundAvailable', &
    surface%produced,surface%status,surface%solver_reason,surface%operational_wet%available,surface%operational_ground%available
   write(6,*)'OPERATIONAL_POST_CERTIFICATE produced status reason wetAvailable groundAvailable', &
    certificate%produced,certificate%status,certificate%solver_reason,certificate%operational_wet%available,certificate%operational_ground%available
   write(6,*)'OPERATIONAL_POST_MARGINS comparisonOK massError_mm energyError_J tolerance_J groundError_J wetQ_J', &
    ok,mass_error,energy_error,tolerance,ground_error,wet_q
   write(6,*)'OPERATIONAL_POST_CURRENT Tphysical nodeQ residual',surface%temperature,surface%node_q,surface%residual
   write(6,*)'OPERATIONAL_POST_CERTIFICATE Tphysical nodeQ residual',certificate%temperature,certificate%node_q,certificate%residual
   write(6,*)'OPERATIONAL_POST_CURRENT RN H vaporSurface G rootLiquid vaporAir wetNonadv groundNonadv', &
    surface%component_rn_w_m2,surface%component_h_w_m2,surface%vapor_surface_w_m2,surface%g, &
    surface%root_liquid_w_m2,surface%vapor_air_w_m2,surface%canopy_nonadvective_w_m2,surface%ground_nonadvective_w_m2
   write(6,*)'OPERATIONAL_POST_CERTIFICATE RN H vaporSurface G rootLiquid vaporAir wetNonadv groundNonadv', &
    certificate%component_rn_w_m2,certificate%component_h_w_m2,certificate%vapor_surface_w_m2,certificate%g, &
    certificate%root_liquid_w_m2,certificate%vapor_air_w_m2,certificate%canopy_nonadvective_w_m2,certificate%ground_nonadvective_w_m2
   write(6,*)'OPERATIONAL_POST_CURRENT wetInfo status stage phaseStatus surfaceStatus evaluations observable energyResidual', &
    wet_info%status,wet_info%stage,wet_info%phase_status,wet_info%surface_status,wet_info%evaluations, &
    wet_info%observable_certificate,wet_info%energy_residual_j_m2
   call report_phase('CURRENT_WET',surface%operational_wet%canopy%phase)
   call report_phase('CURRENT_GROUND',surface%operational_ground%phase)
   call report_phase('CERTIFICATE_WET',certificate%operational_wet%canopy%phase)
   call report_phase('CERTIFICATE_GROUND',certificate%operational_ground%phase)
   call report_forcing('CURRENT_GROUND',surface%operational_ground%forcing)
   call report_forcing('CERTIFICATE_GROUND',certificate%operational_ground%forcing)
  end subroutine
  subroutine report_phase(name,phase)
   character(*),intent(in)::name
   type(b2_phase_pool_result_t),intent(in)::phase
   write(6,*)'OPERATIONAL_POST_PHASE ',name,' produced status nativeStatus empty ledgerStatus admissible', &
    phase%produced,phase%status,phase%native_status,phase%empty_endpoint,phase%ledger%status,phase%ledger%admissible
   write(6,*)'OPERATIONAL_POST_PHASE_STATE ',name,' L I T snowI runoff infiltration pond', &
    phase%candidate%water%liquid,phase%candidate%water%ice,phase%candidate%water%temperature,phase%candidate%snow_ice, &
    phase%runoff,phase%infiltration,phase%pond_liquid
   if(allocated(phase%caloric%m0))write(6,*)'OPERATIONAL_POST_PHASE_M0 ',name,phase%caloric%m0
   if(allocated(phase%caloric%m1))write(6,*)'OPERATIONAL_POST_PHASE_M1 ',name,phase%caloric%m1
   if(allocated(phase%caloric%source_in))write(6,*)'OPERATIONAL_POST_PHASE_SOURCE_IN ',name,phase%caloric%source_in
   if(allocated(phase%caloric%source_out))write(6,*)'OPERATIONAL_POST_PHASE_SOURCE_OUT ',name,phase%caloric%source_out
   if(allocated(phase%caloric%source_t))write(6,*)'OPERATIONAL_POST_PHASE_SOURCE_T ',name,phase%caloric%source_t
   if(allocated(phase%caloric%heat))write(6,*)'OPERATIONAL_POST_PHASE_HEAT ',name,phase%caloric%heat
   if(allocated(phase%caloric%t0))write(6,*)'OPERATIONAL_POST_PHASE_T0_T1 ',name,phase%caloric%t0,phase%caloric%t1
   if(allocated(phase%ledger%energy_residual))write(6,*)'OPERATIONAL_POST_PHASE_ENERGY_RESIDUAL ',name,phase%ledger%energy_residual
  end subroutine
  subroutine report_forcing(name,f)
   character(*),intent(in)::name
   type(b2_phase_pool_forcing_t),intent(in)::f
   write(6,*)'OPERATIONAL_POST_FORCING ',name,' rain snow rainC snowC materialL materialI materialLC materialIC infiltration exfiltration soilC vapor vaporC heat', &
    f%rain,f%snow,f%rain_c,f%snow_c,f%material_liquid_in,f%material_ice_in,f%material_liquid_c,f%material_ice_c, &
    f%infiltration,f%exfiltration,f%soil_donor_c,f%vapor_export,f%vapor_donor_c,f%heat_j_m2
  end subroutine
  subroutine report_pre(stage,native_status)
   character(*),intent(in)::stage
   integer,intent(in)::native_status
   ! Failure-only observation, never publish a phase candidate/physical flow.
   write(6,*)'OPERATIONAL_PRE_SHARED_FAILURE stage native_status',stage,native_status
   call report_inputs()
  end subroutine
  subroutine report_inputs()
   write(6,*)'OPERATIONAL_PRE_SHARED_CANOPY L I T snowI S0 capacity cover LAI seconds', &
    canopy_base%water%liquid,canopy_base%water%ice,canopy_base%water%temperature,canopy_base%snow_ice, &
    r%storage_mm,r%canopy_capacity_mm,r%cover,r%lai,r%seconds
   write(6,*)'OPERATIONAL_PRE_SHARED_GROUND L I T snowI hydraulic_capacity pond', &
    ground_base%water%liquid,ground_base%water%ice,ground_base%water%temperature,ground_base%snow_ice, &
    r%hydraulic_capacity_mm,r%hydraulic%ponding_depth
   write(6,*)'OPERATIONAL_PRE_SHARED_BOESTEN cofred SPEV SAEV', &
    r%boesten_parameters%cofred,r%boesten_state%spev,r%boesten_state%saev
   if(allocated(r%root_donor_c))then
    if(size(r%root_donor_c)>0)write(6,*)'OPERATIONAL_PRE_SHARED_SOIL_DONOR_C',r%root_donor_c(1)
   endif
   write(6,*)'OPERATIONAL_PRE_SHARED_FORCING rain snow rainC snowC caughtRain caughtSnow caughtRainC caughtSnowC', &
    incoming%rain,incoming%snow,incoming%rain_c,incoming%snow_c,caught%rain,caught%snow,caught%rain_c,caught%snow_c
   write(6,*)'OPERATIONAL_PRE_SHARED_MATERIAL iceCp Tmin Tmax retention pondcap rhoSnow rhoIce rhoWater kSnow kIce kWater', &
    p%phase%ice_cp,p%phase%tmin,p%phase%tmax,p%retention,p%pond_capacity,p%snow_density,p%ice_density, &
    p%water_density,p%snow_k,p%ice_k,p%water_k
   write(6,*)'OPERATIONAL_PRE_SHARED_PHASE available owner',p%phase%available,trim(p%phase%owner)
  end subroutine
 end subroutine
'''


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('shared', type=Path)
    parser.add_argument('canopy', type=Path)
    parser.add_argument('ground', type=Path)
    args = parser.parse_args()
    patch_shared(args.shared)
    patch_canopy(args.canopy)
    patch_ground(args.ground)
