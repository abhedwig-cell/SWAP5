"""Frozen-copy warm surface/soil vapor composition; native FULL final authority.

Apply after prepared/probe and ground_pond provider generation. Shared hook is
applied after shared_probe and ground_pond. No canonical provider is modified.
"""
from pathlib import Path


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(('warm unponded anchor', old[:110], text.count(old)))
    return text.replace(old, new, 1)


def owned(path):
    path = Path(path)
    if path.is_symlink() or path.is_junction() or path.stat().st_nlink != 1:
        raise ValueError('ordinary owned source copy required')
    if any((parent/'.git').exists() for parent in path.resolve().parents):
        raise ValueError('native Git source must not be patched')
    return path


def patch_pool(path):
    """Expose the EXISTING native phase-transfer channels to numerical probes."""
    path = owned(path)
    text = path.read_text()
    for kind in ['b2_phase_pool_result_t', 'b2_phase_pool_probe_t']:
        marker = ' type,public::'+kind+'\n'
        text = once(text, marker, marker +
                    '  real(real64)::net_liquid_vapor_mm=0,net_ice_vapor_mm=0\n')
    marker = '  v_liq=ev-v_ice;o%ice_vapor_export=v_ice\n'
    text = once(text, marker, marker +
                '  o%net_liquid_vapor_mm=v_liq-merge(dep,0d0,t>0)\n'
                '  o%net_ice_vapor_mm=v_ice-merge(dep,0d0,t<=0)\n')
    marker = '  probe%ice_vapor_export=stage%ice_vapor_export\n'
    text = once(text, marker, marker +
                '  probe%net_liquid_vapor_mm=stage%net_liquid_vapor_mm\n'
                '  probe%net_ice_vapor_mm=stage%net_ice_vapor_mm\n')
    path.write_text(text, newline='\n')


def patch_callback(path):
    path = owned(path)
    text = path.read_text()
    text = once(text, '  logical::ready=.false.,combined_pond=.false.\n',
                '  logical::ready=.false.,combined_pond=.false.,actual_water_ports=.false.\n')
    for kind in ['operational_ground_receipt_t', 'operational_ground_probe_t']:
        marker = ' type,public::'+kind+'\n'
        text = once(text, marker, marker +
                    '  real(real64)::surface_liquid_vapor_mm=0\n'
                    '  logical::canonical_vapor_heat=.false.\n')
    # The origin flag is part of the immutable context, never inferred from
    # nonzero values: a genuine actual qtop=0 is still an actual observation.
    text = once(text, 'context,status,pond_cm,combined_pond,native_runoff_mm,origin)\n',
                'context,status,pond_cm,combined_pond,native_runoff_mm,origin,actual_water_ports)\n')
    text = once(text, 'boesten_state,pond_cm,combined_pond,native_runoff_mm,origin)result(valid)',
                'boesten_state,pond_cm,combined_pond,native_runoff_mm,origin,actual_water_ports)result(valid)')
    marker = '  logical,optional,intent(in)::combined_pond\n'
    if text.count(marker) != 2:
        raise ValueError('two context flag declarations required')
    text = text.replace(marker, '  logical,optional,intent(in)::combined_pond,actual_water_ports\n')
    text = once(text, '  if(present(combined_pond))context%combined_pond=combined_pond\n',
                '  if(present(combined_pond))context%combined_pond=combined_pond\n'
                '  if(present(actual_water_ports))context%actual_water_ports=actual_water_ports\n'
                '  if(context%actual_water_ports.and..not.context%combined_pond)return\n')
    begin = text.index(' logical function valid_operational_ground_context(')
    end = text.index('\n end function', begin)
    text = text[:end] + '''
  if(present(actual_water_ports))then
   valid=valid.and.(actual_water_ports.eqv.context%actual_water_ports)
  else
   valid=valid.and..not.context%actual_water_ports
  endif
''' + text[end:]
    marker = '  total=gf%rain+gf%snow+gf%material_liquid_in+gf%material_ice_in\n'
    text = once(text, marker, marker + '''  if(context%combined_pond.and.context%pond_cm==0.and.potential_vapor_mm>=0.and. &
   context%base%water%ice==0.and.context%base%snow_ice==0.and.gf%snow==0.and.gf%material_ice_in==0)then
   if(temperature>0.or.(context%mode/=2.and.cold_liquid_fully_evaporates(context,gf,potential_vapor_mm)))then
    call trial_warm_unponded_interface(context,gf,temperature,chi,hc,potential_vapor_mm,out,numerical_probe)
    return
   endif
  endif
''')
    # Signed finite-pool vapor comes from its actual native phase, not its target
    # chart. Only the new warm helper publishes an explicit soil-origin Es.
    begin = text.index('  if(context%combined_pond.and..not.out%bare_soil)then')
    end = text.index('  if(present(numerical_probe))then\n   numerical_probe%coordinate_mode=', begin)
    text = text[:begin] + '''  if(context%combined_pond.and..not.out%bare_soil)then
   out%soil_vapor_mm=0
   if(present(numerical_probe))then
    ice_vapor=numerical_probe%phase%net_ice_vapor_mm
    out%surface_liquid_vapor_mm=numerical_probe%phase%net_liquid_vapor_mm
   else
    ice_vapor=out%phase%caloric%transfer(3,2,1)-out%phase%caloric%transfer(2,3,1)
    out%surface_liquid_vapor_mm=out%phase%caloric%transfer(1,2,1)-out%phase%caloric%transfer(2,1,1)
   endif
   out%pool_vapor_mm=ice_vapor
  endif
''' + text[end:]
    text = once(text, '   numerical_probe%soil_vapor_mm=out%soil_vapor_mm;numerical_probe%pool_vapor_mm=out%pool_vapor_mm\n',
                '   numerical_probe%soil_vapor_mm=out%soil_vapor_mm;numerical_probe%pool_vapor_mm=out%pool_vapor_mm\n'
                '   numerical_probe%surface_liquid_vapor_mm=out%surface_liquid_vapor_mm\n'
                '   numerical_probe%canonical_vapor_heat=out%canonical_vapor_heat\n')
    text = once(text, '  if(previous%bare_soil.neqv.current%bare_soil)return\n',
                '  if(previous%bare_soil.neqv.current%bare_soil)return\n'
                '  if(previous%canonical_vapor_heat.neqv.current%canonical_vapor_heat)return\n')
    text = once(text, '   real(real64)::v(24)\n', '   real(real64)::v(25)\n')
    text = once(text, '   v=[o%soil_vapor_mm,o%pool_vapor_mm,o%vapor_mm,',
                '   v=[o%soil_vapor_mm,o%surface_liquid_vapor_mm,o%pool_vapor_mm,o%vapor_mm,')
    text = once(text, '\nend module\n', '\n'+WARM_INTERFACE+'\nend module\n')
    path.write_text(text, newline='\n')


WARM_INTERFACE = ''' logical function cold_liquid_fully_evaporates(context,forcing,potential)result(eligible)
  type(operational_ground_context_t),intent(in)::context
  type(b2_phase_pool_forcing_t),intent(in)::forcing
  real(real64),intent(in)::potential
  real(real128)::available_mass
  available_mass=real(context%base%water%liquid,real128)+forcing%rain+forcing%material_liquid_in
  if(context%actual_water_ports)available_mass=remaining_b2_pool_mass(available_mass,forcing%infiltration)
  eligible=available_mass>=0.and.available_mass<=real(potential,real128)
 end function
 subroutine trial_warm_unponded_interface(context,incoming,temperature,chi,hc,potential,out,numerical_probe)
  type(operational_ground_context_t),intent(in)::context
  type(b2_phase_pool_forcing_t),intent(in)::incoming
  real(real64),intent(in)::temperature,chi,hc,potential
  type(operational_ground_receipt_t),intent(out)::out
  type(operational_ground_probe_t),optional,intent(out)::numerical_probe
  type(b2_phase_pool_forcing_t)::gf
  type(b2_phase_pool_parameters_t)::effective
  type(boesten_evaporation_forcing_t)::bf
  type(boesten_evaporation_result_t)::br
  type(b2_phase_coordinate_t)::c
  real(real128)::surface_mass,available_mass,downward_mass
  real(real64)::ep,es,seconds
  integer::status
  logical::ok
  out=operational_ground_receipt_t()
  if(present(numerical_probe))numerical_probe=operational_ground_probe_t()
  gf=incoming;seconds=context%seconds
  surface_mass=real(context%base%water%liquid,real128)+gf%rain+gf%material_liquid_in
  available_mass=surface_mass
  if(context%actual_water_ports)available_mass=remaining_b2_pool_mass(surface_mass,gf%infiltration)
  if(available_mass<0)return
  ep=min(potential,real(available_mass,real64))
  if(.not.context%actual_water_ports)then
   ! An UNADMITTED material-port proposal. HeadCalc replaces these values;
   ! no proposed source is ever added to its actual upward qtop.
   downward_mass=remaining_b2_pool_mass(surface_mass,ep)
   if(downward_mass<0)return
   gf%infiltration=real(downward_mass,real64);gf%exfiltration=0
  endif
  bf%wetting_rate=(gf%infiltration-context%native_runoff_mm)*8640d0/seconds
  if(bf%wetting_rate<0)return
  bf%potential_bare_soil_evaporation=max(0d0,potential-ep)*8640d0/seconds
  call evaluate_boesten_evaporation_reduction(context%boesten_parameters,context%boesten_state,bf,seconds/86400d0,br)
  if(br%status/=BOESTEN_EVAP_AVAILABLE)return
  es=min(max(0d0,potential-ep),context%hydraulic_capacity_mm, &
   br%empirical_bare_soil_evaporation_demand*seconds/8640d0)
  if(.not.context%actual_water_ports)gf%exfiltration=es
  out%vapor_mm=ep+es;gf%vapor_export=out%vapor_mm
  call bound_ground_pond_phase_parameters(context%p,context%base,gf,effective,status)
  if(status/=GP_OK)return
  c%temperature=temperature;c%ice_fraction=chi;c%temperature_mode=.true.
  call materialize_b2_phase_coordinate_prepared(effective,context%base,gf,c,out%heat_j_m2,ok,context%material)
  if(.not.ok)return
  gf%heat_j_m2=out%heat_j_m2
  if(present(numerical_probe))then
   call probe_b2_surface_phase_pool(effective,context%base,gf,context%material,numerical_probe%phase)
   if(.not.numerical_probe%phase%numerical_available)return
   out%phase%candidate=numerical_probe%phase%candidate
   out%phase%infiltration=numerical_probe%phase%infiltration;out%phase%runoff=numerical_probe%phase%runoff
   out%phase%pond_liquid=numerical_probe%phase%pond_liquid
   out%pool_vapor_mm=numerical_probe%phase%net_ice_vapor_mm
  else
   call trial_b2_surface_phase_pool_prepared(effective,context%base,gf,out%phase,context%material)
   if(.not.out%phase%produced)return
   out%pool_vapor_mm=out%phase%caloric%transfer(3,2,1)-out%phase%caloric%transfer(2,3,1)
  endif
  if(abs(out%phase%candidate%water%temperature-temperature)>1d-8)return
  ! The cold extension owns a zero-condensed endpoint only. Genuine retained
  ! liquid/ice must use the existing native finite-pool phase charts.
  if(temperature<=0.and.any([out%phase%candidate%water%liquid,out%phase%candidate%water%ice]/=0))return
  out%soil_vapor_mm=es
  ! This independently allocated gross channel may be subnormal beside Es.
  ! Do not reconstruct it by subtracting large rounded aggregate fluxes.
  out%surface_liquid_vapor_mm=ep
  out%target_c=temperature;out%target_ice_fraction=chi;out%condensed_specific_j_kg=hc
  out%coordinate_mode=context%mode;out%potential_vapor_mm=potential
  out%bare_soil=.true.;out%canonical_vapor_heat=.true.
  out%empty_gauge=surface_mass==0.and.gf%exfiltration==0.and.out%vapor_mm==0.and.gf%infiltration==0
  out%drain_mm=out%phase%infiltration+out%phase%runoff
  out%forcing=gf;out%boesten_candidate=br%candidate_state
  if(present(numerical_probe))then
   numerical_probe%coordinate_mode=out%coordinate_mode;numerical_probe%bare_soil=out%bare_soil
   numerical_probe%empty_gauge=out%empty_gauge;numerical_probe%target_c=out%target_c
   numerical_probe%target_ice_fraction=out%target_ice_fraction
   numerical_probe%condensed_specific_j_kg=out%condensed_specific_j_kg
   numerical_probe%potential_vapor_mm=out%potential_vapor_mm;numerical_probe%vapor_mm=out%vapor_mm
   numerical_probe%soil_vapor_mm=out%soil_vapor_mm;numerical_probe%pool_vapor_mm=out%pool_vapor_mm
   numerical_probe%surface_liquid_vapor_mm=out%surface_liquid_vapor_mm
   numerical_probe%canonical_vapor_heat=out%canonical_vapor_heat
   numerical_probe%drain_mm=out%drain_mm;numerical_probe%heat_j_m2=out%heat_j_m2
   numerical_probe%forcing=gf;numerical_probe%boesten_candidate=br%candidate_state
   numerical_probe%status=OPERATIONAL_GROUND_NUMERICAL_CANDIDATE
   numerical_probe%numerical_available=.true.;return
  endif
  out%status=0;out%available=.true.
 end subroutine
'''


def patch_shared(path):
    path = owned(path)
    text = path.read_text()
    text = once(text, '  logical::wet_empty,ground_bare\n',
                '  logical::wet_empty,ground_bare,ground_canonical_heat\n')
    text = once(text, 'wet_empty=.false.;ground_bare=.false.\n',
                'wet_empty=.false.;ground_bare=.false.;ground_canonical_heat=.false.\n')
    for lhs, rhs in [('numerical_probe%ground', 'numerical_probe%ground'),
                     ('y%operational_ground', 'y%operational_ground')]:
        marker = '    ground_bare='+rhs+'%bare_soil\n'
        text = once(text, marker, marker+'    ground_canonical_heat='+lhs+'%canonical_vapor_heat\n')
    text = once(text, '    if(ground_bare)y%residual(3)=',
                '    if(ground_bare.and..not.ground_canonical_heat)y%residual(3)=')
    marker = '  if(full%operational_ground%bare_soil.neqv.probe%ground%bare_soil)return\n'
    text = once(text, marker, marker +
                '  if(full%operational_ground%canonical_vapor_heat.neqv.probe%ground%canonical_vapor_heat)return\n')
    path.write_text(text, newline='\n')
