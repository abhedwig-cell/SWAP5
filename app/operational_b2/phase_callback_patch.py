"""Opt-in single-Newton wet phase boundary on caller-owned frozen copies.

Apply AFTER the operational root-query patch. Modern src/ and the scalar
reference implementation remain unchanged. No thermal/hydraulic model copy.
"""
from pathlib import Path
import argparse


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(('callback patch anchor count', old[:90], text.count(old)))
    return text.replace(old, new, 1)


def patch_shared(path):
    path = Path(path)
    text = path.read_text()
    text = once(text, ' use mod_b2_canopy_interval\n',
        ' use mod_b2_canopy_interval\n use mod_operational_b2_wet_callback\n')
    text = once(text, ' type,public::b2_surface_request_t\n',
        ' type,public::b2_surface_request_t\n  type(operational_wet_context_t),allocatable::operational_wet_context\n')
    text = once(text, ' type,public::b2_surface_result_t\n',
        ' type,public::b2_surface_result_t\n  type(operational_wet_receipt_t)::operational_wet\n')
    text = once(text, '  x=coordinate;ec0=0;ec=0;hc=0;chi=0;dry_gradient=0;air_hc=0;air_chi=0;c_air=0\n',
        '''  x=coordinate;ec0=0;ec=0;hc=0;chi=0;dry_gradient=0;air_hc=0;air_chi=0;c_air=0
  if(allocated(r%operational_wet_context))then
   call decode_operational_wet_coordinate(r%operational_wet_context,coordinate(1),x(1), &
    y%operational_wet%target_ice_fraction,y%operational_wet%condensed_specific_j_kg,root_status)
   if(root_status/=0)return
  endif
''')
    text = once(text, 'if(r%canopy_phase_active.and.r%canopy_ice.and.x(1)<0)',
        'if(r%canopy_phase_active.and.(r%canopy_ice.or.allocated(r%operational_wet_context)).and.x(1)<0)')
    text = once(text, '   y%residual(1)=x(1)-r%canopy_temperature_c\n',
        '''   if(allocated(r%operational_wet_context))then
    call trial_operational_wet_callback(r%operational_wet_context,coordinate(1), &
     y%canopy_potential_vapor_mm,y%dry_potential_vapor_mm,y%dry_condensate_liquid_mm, &
     y%dry_condensate_ice_mm,x(2),x(4),y%operational_wet)
    if(.not.y%operational_wet%available)then
     y%status=B2_ENERGY_DOMAIN;return
    endif
    if(y%operational_wet%canopy%allocation%mean_wet_fraction/=f.or. &
       y%operational_wet%canopy%allocation%storage_end_mm/=y%storage_end_mm)then
     y%status=B2_ENERGY_DOMAIN;return
    endif
    if(y%operational_wet%empty_gauge.or.f==0)then
     ! Exact absent material or exactly zero represented wet area: the
     ! massless wet probe fixes its unrepresented coordinate. Actual native
     ! subnormal stock/vapor/heat channels remain in PW31 and the FINAL F gate.
     y%residual(1)=rw-hw-vapor_transfer(ew,x(1),x(4))+ew*y%operational_wet%condensed_specific_j_kg
    else
     y%residual(1)=y%canopy_nonadvective_w_m2-y%operational_wet%heat_j_m2/r%seconds
    endif
   else
    y%residual(1)=x(1)-r%canopy_temperature_c
   endif
''')
    text = once(text, '   if(r%canopy_ice.and.x(1)<0)then',
        '   if((r%canopy_ice.or.allocated(r%operational_wet_context)).and.x(1)<0)then')
    text = once(text, '  type(b2_surface_request_t)::linearized_request\n',
        '  type(b2_surface_request_t)::linearized_request,wet_request\n  integer::wet_mode,wet_status\n')
    trial_start = text.index(' recursive subroutine trial_b2_shared_surface(')
    at = text.index('  y=b2_surface_result_t()\n', trial_start)
    args = ('wet_request,y,reference_prescribed_newton,diagnostics_unit,frozen_transfer_jacobian,initial_guess, &\n'
            '    diagnostic_canopy_topology,dry_condensation_branch,air_condensation_branch,reduced_search_enabled, &\n'
            '    clear_regime_retry,dry_complementarity_retry,opposite_dry_branch_retry,saturated_regime_retry')
    auto = '''  y=b2_surface_result_t()
  if(allocated(r%operational_wet_context))then
   if(.not.r%caloric_mode.or..not.r%canopy_phase_active.or.r%dew_model/=1.or.r%saturation_model/=2)return
   if(.not.valid_operational_wet_context(r%operational_wet_context,r%storage_mm, &
      r%canopy_capacity_mm,r%canopy_phase_precip_mm))return
   if(operational_wet_mode(r%operational_wet_context)==0)then
    wet_request=r
    wet_mode=preferred_operational_wet_mode(r%operational_wet_context)
    call select_operational_wet_mode(wet_request%operational_wet_context,wet_mode)
    call trial_b2_shared_surface(''' + args + ''')
    if(y%produced)return
    if(wet_mode==1.and..not.operational_wet_has_material(r%operational_wet_context))then
     if(.not.y%operational_wet%available.or.y%operational_wet%empty_gauge)return
    endif
    call select_operational_wet_mode(wet_request%operational_wet_context,3-wet_mode)
    call trial_b2_shared_surface(''' + args + ''')
    return
   endif
  endif
'''
    text = text[:at] + auto + text[at + len('  y=b2_surface_result_t()\n'):]
    text = once(text, '  if(present(reduced_search_enabled))allow_reduced=reduced_search_enabled\n',
        '''  if(present(reduced_search_enabled))allow_reduced=reduced_search_enabled
  ! Existing reduced searches assume a prescribed wet temperature; they must
  ! not certify a newly free wet energy coordinate without its full row.
  if(allocated(r%operational_wet_context))allow_reduced=.false.
''')
    text = once(text, '  if(r%canopy_phase_active)x(1)=r%canopy_temperature_c\n',
        '''  if(allocated(r%operational_wet_context))then
   if(.not.present(initial_guess).or.operational_wet_mode(r%operational_wet_context)==2)then
    call seed_operational_wet_coordinate(r%operational_wet_context,x(1),wet_status)
    if(wet_status/=0)return
   endif
  elseif(r%canopy_phase_active)then
   x(1)=r%canopy_temperature_c
  endif
''')
    text = once(text, '   fixed(1)=r%canopy_phase_active;fixed(3)=r%ground_phase_active\n',
        '   fixed(1)=r%canopy_phase_active.and..not.allocated(r%operational_wet_context);fixed(3)=r%ground_phase_active\n')
    text = once(text, '    if(.not.plus_same.and..not.minus_same)then\n',
        """    if(j==1.and.allocated(r%operational_wet_context))then
     if(plus%status==0)plus_same=plus_same.and. &
      operational_wet_phase_class(plus%operational_wet)==operational_wet_phase_class(base%operational_wet)
     if(minus%status==0)minus_same=minus_same.and. &
      operational_wet_phase_class(minus%operational_wet)==operational_wet_phase_class(base%operational_wet)
    endif
    if(.not.plus_same.and..not.minus_same)then
""")
    text = once(text, '   y%solver_reason=reason;y%solver_iterations=it\n',
        '   if(allocated(r%operational_wet_context))y%operational_wet=base%operational_wet\n'
        '   y%solver_reason=reason;y%solver_iterations=it\n')
    text = once(text, '   do k=1,5\n    m=k-1+maxloc',
        '''   if(allocated(r%operational_wet_context))then
    if(.not.base%operational_wet%empty_gauge.and.base%mean_wet_fraction>0)then
     ! Invertible linear-system conditioning only: physical residual, merit
     ! and original convergence checks above remain UNCHANGED.
     a(1,:)=a(1,:)/base%mean_wet_fraction
    endif
   endif
   do k=1,5
    m=k-1+maxloc''')
    text = once(text, '     if(j==2.and.r%dew_model==1.and.dry_branch==2)cycle\n',
        '''     if(j==1.and.allocated(r%operational_wet_context))then
      if(operational_wet_mode(r%operational_wet_context)==2)cycle
     endif
     if(j==2.and.r%dew_model==1.and.dry_branch==2)cycle
''')
    text = once(text, '   if(fixed(1))value(1)=r%canopy_temperature_c\n',
        '   if(fixed(1))value(1)=r%canopy_temperature_c\n')
    # Keep numerical hints in physical Tw for the automatic pure-T first branch.
    text = once(text, '   if(r%canopy_phase_active)seed(1)=r%canopy_temperature_c\n',
        '   if(r%canopy_phase_active.and..not.allocated(r%operational_wet_context))seed(1)=r%canopy_temperature_c\n')
    path.write_text(text, newline='\n')


ONE_NEWTON = '''
 subroutine trial_operational_canopy_one_newton(p,canopy_base,r,y,canopy,available, &
  captured_forcing,energy_tolerance_j_m2,information)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::canopy_base
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(out)::y
  type(b2_phase_canopy_result_t),intent(out)::canopy
  logical,intent(out)::available
  type(b2_phase_pool_forcing_t),optional,intent(in)::captured_forcing
  real(real64),optional,intent(in)::energy_tolerance_j_m2
  type(operational_canopy_closure_info_t),optional,intent(out)::information
  type(b2_surface_request_t)::request
  type(b2_surface_result_t)::surface
  type(b2_phase_pool_forcing_t)::input
  type(operational_canopy_closure_info_t)::info
  type(operational_wet_receipt_t)::receipt
  real(real64)::tolerance,q
  integer::status
  y=b2_surface_result_t();canopy=b2_phase_canopy_result_t();available=.false.
  info=operational_canopy_closure_info_t()
  if(present(information))information=info
  if(r%lai==0)then
   call trial_operational_canopy_closure(p,canopy_base,r,y,canopy,available, &
    captured_forcing,energy_tolerance_j_m2,information)
   return
  endif
  tolerance=1d-5*r%seconds
  if(present(energy_tolerance_j_m2))tolerance=energy_tolerance_j_m2
  if(.not.ieee_is_finite(tolerance).or.tolerance<=0)return
  input=b2_phase_pool_forcing_t()
  if(present(captured_forcing))then
   input=captured_forcing
  else
   input%rain=r%cover*r%rain_mm;input%rain_c=r%rain_temperature_c
  endif
  request=r
  request%air_phase_parameters=p;request%saturation_model=2;request%dew_model=1
  request%air_condensate_export=.true.;request%canopy_phase_active=.true.
  request%canopy_temperature_c=canopy_base%water%temperature
  request%canopy_water_temperature0_c=canopy_base%water%temperature
  request%canopy_ice=canopy_base%water%ice>0.or.canopy_base%water%temperature<0
  if(allocated(request%operational_wet_context))deallocate(request%operational_wet_context)
  allocate(request%operational_wet_context)
  call prepare_operational_wet_context(p,canopy_base,r%canopy_capacity_mm,input, &
   request%operational_wet_context,status)
  if(status/=0)return
  call trial_b2_shared_surface(request,surface)
  info%evaluations=1;info%iterations=surface%iterations;info%surface_iterations=surface%iterations;info%surface_status=surface%status
  if(surface%produced.and.surface%operational_wet%available)then
   receipt=surface%operational_wet;q=receipt%heat_j_m2
   info%energy_residual_j_m2=r%seconds*surface%canopy_nonadvective_w_m2-q
   if(abs(info%energy_residual_j_m2)<=tolerance)then
    call certify_operational_canopy_receipt(p,canopy_base,r,request,input,tolerance,info, &
     surface,receipt%canopy,q,available)
    if(available)then
     y=surface;y%operational_wet=receipt;canopy=receipt%canopy;info%status=0
     y%residual(1)=info%energy_residual_j_m2/r%seconds
    endif
   endif
  endif
  if(present(information))information=info
 end subroutine
'''


def patch_canopy(path):
    path = Path(path)
    text = path.read_text()
    text = once(text, ' use mod_b2_phase_canopy\n',
        ' use mod_b2_phase_canopy\n use mod_operational_b2_wet_callback\n')
    text = once(text, ' public::trial_operational_canopy_closure\n',
        ' public::trial_operational_canopy_closure,trial_operational_canopy_one_newton\n')
    start = text.index('  subroutine certify(surface,pool,q,valid)\n')
    end = text.index('\n  end subroutine', start) + len('\n  end subroutine')
    certificate = text[start:end]
    certificate = once(certificate, '  subroutine certify(surface,pool,q,valid)\n',
        ''' subroutine certify_operational_canopy_receipt(p,canopy_base,r,request,input,tolerance,info,surface,pool,q,valid)
   type(b2_phase_pool_parameters_t),intent(in)::p
   type(b2_phase_pool_state_t),intent(in)::canopy_base
   type(b2_surface_request_t),intent(in)::r,request
   type(b2_phase_pool_forcing_t),intent(in)::input
   real(real64),intent(in)::tolerance
   type(operational_canopy_closure_info_t),intent(inout)::info
''')
    certificate = once(certificate, '   local=request;local%canopy_temperature_c=pool%phase%candidate%water%temperature\n',
        '''   local=request;local%canopy_temperature_c=pool%phase%candidate%water%temperature
   if(allocated(local%operational_wet_context))deallocate(local%operational_wet_context)
''')
    text = text[:start] + text[end:]
    text = once(text, '    call certify(current,current_pool,heat,ok)\n',
        '    call certify_operational_canopy_receipt(p,canopy_base,r,request,input,tolerance,info,current,current_pool,heat,ok)\n')
    text = once(text, '\nend module\n', '\n' + certificate + '\n' + ONE_NEWTON + '\nend module\n')
    path.write_text(text, newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('shared', type=Path)
    parser.add_argument('canopy', type=Path)
    args = parser.parse_args()
    patch_shared(args.shared)
    patch_canopy(args.canopy)
