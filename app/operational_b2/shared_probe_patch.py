"""Private numerical phase evaluation, followed by FULL native admission.

OWNED frozen Shared only, after root/wet/ground and numerical-map generators.
No numerical phase object is assigned to physical output. Reference is default.
"""
from pathlib import Path
def once(s,old,new):
 if s.count(old)!=1:raise ValueError(('shared probe anchor',old[:110],s.count(old)))
 return s.replace(old,new,1)
def patch_shared(path):
 p=Path(path);s=p.read_text()
 if s.count('  logical::operational_constitutive_probes=.false.\n')!=1:
  raise ValueError('common ground callback numerical flag declaration required')
 s=once(s,' type::surface_scalar_bracket_t\n',PACKET+' type::surface_scalar_bracket_t\n')
 header=' subroutine evaluate(r,coordinate,y,root_environment,topology,dry_branch,air_branch,transfer_geometry)\n'
 start=s.index(header);end=s.index('\n end subroutine',start)+len('\n end subroutine')
 body=s[start+len(header):end]
 decl='\n'.join(l for l in body.splitlines() if 'intent(' in l.lower())+'\n'
 body='  type(operational_surface_probe_t),optional,intent(out)::numerical_probe\n'+body
 body=once(body,'  real(real64)::saturation_check\n',
  '  real(real64)::saturation_check,wet_heat,wet_hc,ground_heat,ground_sensible\n'
  '  logical::wet_empty,ground_bare\n  type(b2_condensate_coordinate_probe_t)::coordinate_probe\n')
 body=once(body,'  y=b2_surface_result_t();y%status=B2_ENERGY_DOMAIN\n',
  '  y=b2_surface_result_t();y%status=B2_ENERGY_DOMAIN\n'
  '  wet_heat=0;wet_hc=0;ground_heat=0;ground_sensible=0;wet_empty=.false.;ground_bare=.false.\n'
  '  if(present(numerical_probe))numerical_probe=operational_surface_probe_t()\n')
 # Material-coordinate queries use the SAME native candidate owner, no unit
 # trajectory ledger during a ghost evaluation. Full path remains literal.
 for coord,tail in [(4,'x(4),air_chi,air_hc'),(2,'x(2),chi,hc')]:
  old=f'   call decode_b2_condensate_coordinate(r%air_phase_parameters,coordinate({coord}),{tail},root_status)\n'
  new='''   if(present(numerical_probe))then
    call probe_operational_ground_air_coordinate(r%operational_ground_context,r%air_phase_parameters, &
     coordinate(COORD),coordinate_probe)
    root_status=1
    if(coordinate_probe%numerical_available)then
     TARGET=coordinate_probe%temperature_c;CHI=coordinate_probe%ice_fraction;HC=coordinate_probe%specific_j_kg
     root_status=0
    endif
   else
'''.replace('COORD',str(coord)).replace('TARGET',f'x({coord})').replace('CHI','air_chi' if coord==4 else 'chi').replace('HC','air_hc' if coord==4 else 'hc')+old+'   endif\n'
  body=once(body,old,new)
 for scope,coord in [('wet',1),('ground',3)]:
  old=f'   call decode_operational_{scope}_coordinate(r%operational_{scope}_context,coordinate({coord}),x({coord}), &\n'+\
   f'    y%operational_{scope}%target_ice_fraction,y%operational_{scope}%condensed_specific_j_kg,root_status)\n'
  new='   if(present(numerical_probe))then\n'+old.replace(f'decode_operational_{scope}_coordinate',f'decode_operational_{scope}_probe_coordinate')+\
   '   else\n'+old+'   endif\n'
  body=once(body,old,new)
 a=body.index('   call trial_operational_wet_callback(');b=body.index('  y%net_rain_mm=',a)
 old=body[a:b]
 # The block's closing endif belongs to the existing allocated-context test.
 full=old[:old.rfind('  endif\n')]
 numerical=full.replace('call trial_operational_wet_callback(', 'call probe_operational_wet_callback(').replace('y%operational_wet','numerical_probe%wet').replace('%available','%numerical_available')
 new='''   ! NUMERICAL_WET_STAGE_BEGIN
   if(present(numerical_probe))then
'''+numerical+'''    wet_heat=numerical_probe%wet%heat_j_m2;wet_hc=numerical_probe%wet%condensed_specific_j_kg
    wet_empty=numerical_probe%wet%empty_gauge
   else
'''+full+'''    wet_heat=y%operational_wet%heat_j_m2;wet_hc=y%operational_wet%condensed_specific_j_kg
    wet_empty=y%operational_wet%empty_gauge
   endif
   ! NUMERICAL_WET_STAGE_END
  endif
'''
 body=body[:a]+new+body[b:]
 a=body.index('   call trial_operational_ground_callback(');b=body.index('   br%status=BOESTEN_EVAP_AVAILABLE\n',a)
 full=body[a:b]
 numerical=full.replace('call trial_operational_ground_callback(', 'call probe_operational_ground_callback(').replace('y%operational_wet%canopy','numerical_probe%wet%canopy').replace('y%operational_ground','numerical_probe%ground').replace('%available','%numerical_available')
 new='''   ! NUMERICAL_GROUND_STAGE_BEGIN
   if(present(numerical_probe))then
'''+numerical+'''    ground_heat=numerical_probe%ground%heat_j_m2;ground_sensible=numerical_probe%ground%soil_sensible_source_j_m2
    ground_bare=numerical_probe%ground%bare_soil
   else
'''+full+'''    ground_heat=y%operational_ground%heat_j_m2;ground_sensible=y%operational_ground%soil_sensible_source_j_m2
    ground_bare=y%operational_ground%bare_soil
   endif
   ! NUMERICAL_GROUND_STAGE_END
'''
 body=body[:a]+new+body[b:]
 # Replace late callback FIELD reads only; the true physical formula is shared.
 a=body.index('    ! Reuse the EARLY immutable-probe receipt below.\n')
 late=body[a:]
 late=late.replace('    if(.not.y%operational_wet%available)', '    if(.not.present(numerical_probe).and..not.y%operational_wet%available)')
 # Early block already checks exact same analytic allocation for both types.
 begin=late.index('    if(y%operational_wet%canopy%allocation%mean_wet_fraction')
 finish=late.index('    if(y%operational_wet%empty_gauge.or.f==0)then',begin)
 late=late[:begin]+late[finish:]
 late=late.replace('y%operational_wet%empty_gauge','wet_empty').replace('y%operational_wet%heat_j_m2','wet_heat').replace('y%operational_wet%condensed_specific_j_kg','wet_hc')
 late=late.replace('y%operational_ground%heat_j_m2','ground_heat').replace('y%operational_ground%soil_sensible_source_j_m2','ground_sensible').replace('y%operational_ground%bare_soil','ground_bare')
 body=body[:a]+late
 body=once(body,'  y%status=B2_ENERGY_OK\n','  y%status=B2_ENERGY_OK\n  if(present(numerical_probe))then\n   numerical_probe%status=OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE\n   numerical_probe%numerical_available=.true.\n  endif\n')
 impl=header.replace('evaluate(','evaluate_native_impl(')[:-2]+',numerical_probe)\n'+body
 wrapper=header+decl+'  call evaluate_native_impl(r,coordinate,y,root_environment,topology,dry_branch,air_branch,transfer_geometry)\n end subroutine\n'
 s=s[:start]+wrapper+EVALUATE_SOLVER+impl+s[end:]
 s=patch_trial(s)
 s=once(s,'\nend module\n','\n'+HELPERS.replace('  ok=.true.\n end function\n',gross_checks()+'  ok=.true.\n end function\n')+'\nend module\n')
 p.write_text(s,newline='\n')

def gross_checks():
 """Explicit public channels; never compare derived-type padding bytes."""
 def same(left,right,fields):
  a=','.join(left+'%'+f for f in fields);b=','.join(right+'%'+f for f in fields)
  return f'  if(any([{a}]/=[{b}]))return\n'
 result=''
 pool=['candidate%water%liquid','candidate%water%ice','candidate%water%temperature','candidate%snow_ice',
  'runoff','infiltration','pond_liquid','swe','resistance_m2_k_w','liquid_specific_j_kg','vapor_specific_j_kg','ice_vapor_export']
 allocation=['mean_wet_fraction','storage_end_mm','evaporation_mm','dew_mm','overflow_mm','wet_vapor_mm','dry_condensation_mm']
 result+='  if(allocated(r%operational_wet_context))then\n'
 result+=same('full%operational_wet%canopy%allocation','probe%wet%canopy%allocation',allocation)
 result+=same('full%operational_wet%canopy%phase','probe%wet%canopy%phase',pool)
 result+='  endif\n'
 result+=same('full%operational_ground%phase','probe%ground%phase',pool)
 result+=same('full%operational_ground','probe%ground',['target_c','target_ice_fraction','condensed_specific_j_kg',
  'potential_vapor_mm','soil_vapor_mm','surface_liquid_vapor_mm','pool_vapor_mm'])
 result+=same('full%operational_ground%forcing','probe%ground%forcing',['rain','snow','rain_c','snow_c',
  'material_liquid_in','material_ice_in','material_liquid_c','material_ice_c','infiltration','exfiltration',
  'soil_donor_c','vapor_export','vapor_donor_c','heat_j_m2'])
 result+=same('full%operational_ground%boesten_candidate','probe%ground%boesten_candidate',['spev','saev'])
 result+='  if(full%operational_ground%phase%empty_endpoint.neqv.probe%ground%phase%empty_endpoint)return\n'
 return result
def patch_trial(s):
 start=s.index(' recursive subroutine trial_b2_shared_surface(');end=s.index('\n end subroutine',start)+len('\n end subroutine')
 trial=s[start:end]
 trial=once(trial,'  type(b2_surface_result_t)::base,plus,minus,candidate,retry\n',
  '  type(b2_surface_result_t)::base,plus,minus,candidate,retry,full_phase_check\n'
  '  type(operational_surface_probe_t)::base_probe,plus_probe,minus_probe,candidate_probe\n'
  '  type(b2_surface_request_t)::full_phase_request\n')
 # Every Newton work slot gets its own numerical packet, never an output y.
 for view,point in [('base','x'),('plus','xp'),('minus','xm'),('candidate','xp')]:
  pattern=f'call evaluate(r,{point},{view},root_environment,topology,dry_branch,air_branch,transfer_geometry)'
  replacement=f'call evaluate_solver(r,{point},{view},{view}_probe,root_environment,topology,dry_branch,air_branch,transfer_geometry)'
  if pattern not in trial:raise ValueError(pattern)
  trial=trial.replace(pattern,replacement)
 for view,point in [('plus','xp'),('minus','xm')]:
  old=f'call evaluate(linearized_request,{point},{view},root_environment,topology,dry_branch,air_branch,transfer_geometry)'
  trial=once(trial,old,f'call evaluate_solver(linearized_request,{point},{view},{view}_probe,root_environment,topology,dry_branch,air_branch,transfer_geometry)')
 base='   call evaluate_solver(r,x,base,base_probe,root_environment,topology,dry_branch,air_branch,transfer_geometry)\n'
 trial=once(trial,base,'''   if(point_only)then
    base_probe=operational_surface_probe_t()
    call evaluate(r,x,base,root_environment,topology,dry_branch,air_branch,transfer_geometry)
   else
'''+base+'   endif\n')
 # Full receipt flags are deliberately absent in a private numerical view.
 # Label that diagnostic instead of reporting them as failed physical maps.
 first=trial.index("    if(allocated(r%operational_wet_context))write(diagnostics_unit,*)")
 last=trial.index('   endif\n   if(base%status==B2_ENERGY_OK)then',first)
 trial=trial[:first]+'''    if(base_probe%numerical_available)then
     write(diagnostics_unit,*)'OPERATIONAL_FIRST_NUMERICAL_PROBE_NOT_PHYSICAL', &
      base_probe%status,base_probe%wet%numerical_available,base_probe%ground%numerical_available
    else
'''+trial[first:last]+'    endif\n'+trial[last:]
 old='   norm=maxval(abs(base%residual))\n'
 trial=once(trial,old,old+'''   if(base_probe%numerical_available.and.norm<1d-5)then
    call evaluate(r,x,full_phase_check,root_environment,topology,dry_branch,air_branch,transfer_geometry)
    if(.not.full_matches_numerical(r,full_phase_check,base,base_probe))then
     y=b2_surface_result_t();y%status=B2_ENERGY_SOLVE;call failed(31);return
    endif
    base=full_phase_check;base_probe=operational_surface_probe_t()
    norm=maxval(abs(base%residual))
   endif
''')
 for view in ['base','plus','minus']:
  for scope in ['wet','ground']:
   trial=trial.replace(f'operational_{scope}_phase_class({view}%operational_{scope})',f'{scope}_solver_class({view},{view}_probe)')
  trial=trial.replace(f'{view}%operational_ground%bare_soil',f'ground_solver_bare({view},{view}_probe)')
  trial=trial.replace(f'{view}%operational_wet%empty_gauge',f'wet_solver_empty({view},{view}_probe)')
 # On any failed numerical branch enter the original FULL reference, bounded
 # by a false flag. Point certificate never becomes a search/fallback.
 old='   if(topology/=0)return\n'
 trial=once(trial,old,old+'''   if(r%operational_constitutive_probes.and.allocated(r%operational_ground_context))then
    full_phase_request=r;full_phase_request%operational_constitutive_probes=.false.
    call trial_b2_shared_surface(full_phase_request,retry,reference_prescribed_newton,diagnostics_unit, &
     frozen_transfer_jacobian,initial_guess,diagnostic_canopy_topology,dry_condensation_branch, &
     air_condensation_branch,reduced_search_enabled,clear_regime_retry,dry_complementarity_retry, &
     opposite_dry_branch_retry,saturated_regime_retry)
    y=retry;return
   endif
''')
 return s[:start]+trial+s[end:]
PACKET=''' integer,parameter::OPERATIONAL_SURFACE_NUMERICAL_CANDIDATE=590
 type::operational_surface_probe_t
  integer::status=1
  logical::numerical_available=.false.
  type(operational_wet_probe_t)::wet
  type(operational_ground_probe_t)::ground
 end type
'''
EVALUATE_SOLVER=''' subroutine evaluate_solver(r,coordinate,view,probe,root_environment,topology,dry_branch,air_branch,transfer_geometry)
  type(b2_surface_request_t),intent(in)::r
  real(real64),intent(in)::coordinate(5)
  type(b2_surface_result_t),intent(out)::view
  type(operational_surface_probe_t),intent(out)::probe
  type(b2_root_environment_t),intent(in)::root_environment
  integer,intent(in)::topology,dry_branch,air_branch
  type(b2_transfer_geometry_t),optional,intent(in)::transfer_geometry
  probe=operational_surface_probe_t()
  if(r%operational_constitutive_probes.and.allocated(r%operational_ground_context))then
   call evaluate_native_impl(r,coordinate,view,root_environment,topology,dry_branch,air_branch,transfer_geometry,probe)
   if(probe%numerical_available.and.view%status==B2_ENERGY_OK)return
  endif
  probe=operational_surface_probe_t()
  call evaluate_native_impl(r,coordinate,view,root_environment,topology,dry_branch,air_branch,transfer_geometry)
 end subroutine
'''
HELPERS=''' logical function wet_solver_empty(view,probe)result(empty)
  type(b2_surface_result_t),intent(in)::view
  type(operational_surface_probe_t),intent(in)::probe
  empty=view%operational_wet%empty_gauge
  if(probe%numerical_available)empty=probe%wet%empty_gauge
 end function
 logical function ground_solver_bare(view,probe)result(bare)
  type(b2_surface_result_t),intent(in)::view
  type(operational_surface_probe_t),intent(in)::probe
  bare=view%operational_ground%bare_soil
  if(probe%numerical_available)bare=probe%ground%bare_soil
 end function
 integer function wet_solver_class(view,probe)result(kind)
  type(b2_surface_result_t),intent(in)::view
  type(operational_surface_probe_t),intent(in)::probe
  kind=operational_wet_phase_class(view%operational_wet)
  if(probe%numerical_available)kind=numerical_phase_class(probe%wet%target_ice_fraction)
 end function
 integer function ground_solver_class(view,probe)result(kind)
  type(b2_surface_result_t),intent(in)::view
  type(operational_surface_probe_t),intent(in)::probe
  kind=operational_ground_phase_class(view%operational_ground)
  if(probe%numerical_available)kind=numerical_phase_class(probe%ground%target_ice_fraction)
 end function
 integer function numerical_phase_class(chi)result(kind)
  real(real64),intent(in)::chi
  kind=0
  if(chi==1)kind=1
  if(chi>0.and.chi<1)kind=2
 end function
 logical function full_matches_numerical(r,full,view,probe)result(ok)
  type(b2_surface_request_t),intent(in)::r
  type(b2_surface_result_t),intent(in)::full,view
  type(operational_surface_probe_t),intent(in)::probe
  ok=.false.
  if(full%status/=B2_ENERGY_OK)return
  ! Computational identity check, NOT a relaxed physical budget. Mismatch
  ! falls back to original full solver; only FULL objects can be admitted.
  if(any(full%temperature/=view%temperature).or.full%node_q/=view%node_q)return
  if(any(full%residual/=view%residual))return
  if(any(full%component_rn_w_m2/=view%component_rn_w_m2).or.any(full%component_h_w_m2/=view%component_h_w_m2))return
  if(any(full%vapor_surface_w_m2/=view%vapor_surface_w_m2))return
  if(any([full%soil_mm,full%interception_mm,full%dew_mm,full%transpiration_mm,full%potential_transpiration_mm, &
   full%reference_vapor_mm,full%condensate_air_mm,full%condensate_air_w_m2,full%storage_end_mm, &
   full%g,full%root_liquid_w_m2,full%vapor_air_w_m2]/= &
   [view%soil_mm,view%interception_mm,view%dew_mm,view%transpiration_mm,view%potential_transpiration_mm, &
   view%reference_vapor_mm,view%condensate_air_mm,view%condensate_air_w_m2,view%storage_end_mm, &
   view%g,view%root_liquid_w_m2,view%vapor_air_w_m2]))return
  if(.not.allocated(full%root_sink_cm_day).or..not.allocated(view%root_sink_cm_day))return
  if(size(full%root_sink_cm_day)/=size(view%root_sink_cm_day))return
  if(any(full%root_sink_cm_day/=view%root_sink_cm_day))return
  if(allocated(r%operational_wet_context))then
   if(.not.full%operational_wet%available.or..not.probe%wet%numerical_available)return
   if(full%operational_wet%heat_j_m2/=probe%wet%heat_j_m2)return
   if(any([full%operational_wet%canopy%liquid_throughfall,full%operational_wet%canopy%ice_throughfall, &
    full%operational_wet%canopy%snow_ice_throughfall]/=[probe%wet%canopy%liquid_throughfall, &
    probe%wet%canopy%ice_throughfall,probe%wet%canopy%snow_ice_throughfall]))return
   if(any([full%operational_wet%canopy%phase%candidate%water%liquid,full%operational_wet%canopy%phase%candidate%water%ice, &
    full%operational_wet%canopy%phase%candidate%water%temperature,full%operational_wet%canopy%phase%candidate%snow_ice]/= &
    [probe%wet%canopy%phase%candidate%water%liquid,probe%wet%canopy%phase%candidate%water%ice, &
     probe%wet%canopy%phase%candidate%water%temperature,probe%wet%canopy%phase%candidate%snow_ice]))return
  endif
  if(.not.full%operational_ground%available.or..not.probe%ground%numerical_available)return
  if(any([full%operational_ground%heat_j_m2,full%operational_ground%soil_sensible_source_j_m2, &
   full%operational_ground%drain_mm,full%operational_ground%vapor_mm]/= &
   [probe%ground%heat_j_m2,probe%ground%soil_sensible_source_j_m2,probe%ground%drain_mm,probe%ground%vapor_mm]))return
  if(full%operational_ground%bare_soil.neqv.probe%ground%bare_soil)return
  ok=.true.
 end function
'''
