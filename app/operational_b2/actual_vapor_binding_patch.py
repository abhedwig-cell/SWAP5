"""Bind admitted CURRENT native vapor ports, never infer them from net qtop.

Frozen-copy additions after warm_unponded_interface; no native law changes.
Only the warm helper uses the optional observed [REVA, EPD] pair. Missing pair
leaves the old operator literal. Independent PE agreement precedes binding.
"""
from pathlib import Path


def owned(path):
    p = Path(path)
    if p.is_symlink() or p.is_junction() or p.stat().st_nlink != 1:
        raise ValueError('ordinary owned source copy required')
    if any((a/'.git').exists() for a in p.resolve().parents):
        raise ValueError('Git native source must not be patched')
    return p


def once(s, a, b):
    if s.count(a) != 1:
        raise ValueError(('actual vapor anchor', a[:100], s.count(a)))
    return s.replace(a, b, 1)


def patch_callback(path):
    p = owned(path); s = p.read_text()
    s = once(s, ' use mod_phase_energy13,only:',
             ' use mod_phase_energy13,only:PE_MASS_LIMIT,')
    s = once(s, '  logical::ready=.false.,combined_pond=.false.,actual_water_ports=.false.\n',
             '  logical::ready=.false.,combined_pond=.false.,actual_water_ports=.false.\n'
             '  logical::observed_vapor_available=.false.\n'
             '  real(real64)::observed_vapor_mm(2)=0\n')
    for kind in ['operational_ground_receipt_t', 'operational_ground_probe_t']:
        a = ' type,public::'+kind+'\n'
        s = once(s, a, a+'  logical::actual_vapor_bound=.false.\n'
                 '  real(real64)::requested_soil_vapor_mm=0,requested_surface_liquid_vapor_mm=0\n')
    s = once(s, 'context,status,pond_cm,combined_pond,native_runoff_mm,origin,actual_water_ports)\n',
             'context,status,pond_cm,combined_pond,native_runoff_mm,origin,actual_water_ports,observed_vapor_mm)\n')
    s = once(s, 'boesten_state,pond_cm,combined_pond,native_runoff_mm,origin,actual_water_ports)result(valid)',
             'boesten_state,pond_cm,combined_pond,native_runoff_mm,origin,actual_water_ports,observed_vapor_mm)result(valid)')
    a = '  logical,optional,intent(in)::combined_pond,actual_water_ports\n'
    if s.count(a) != 2:
        raise ValueError('two context declarations required')
    s = s.replace(a, a+'  real(real64),optional,intent(in)::observed_vapor_mm(:)\n')
    a = '  if(context%actual_water_ports.and..not.context%combined_pond)return\n'
    s = once(s, a, a+'''  if(present(observed_vapor_mm))then
   if(.not.context%actual_water_ports)return
   if(size(observed_vapor_mm)/=2)return
   if(any(.not.ieee_is_finite(observed_vapor_mm)))return
   if(observed_vapor_mm(1)<0)return
   context%observed_vapor_available=.true.;context%observed_vapor_mm=observed_vapor_mm
  endif
''')
    start = s.index(' logical function valid_operational_ground_context(')
    end = s.index('\n end function', start)
    s = s[:end]+'''\n  if(present(observed_vapor_mm))then
   if(size(observed_vapor_mm)/=2)then
    valid=.false.;return
   endif
   valid=valid.and.context%observed_vapor_available
   valid=valid.and.all(transfer(observed_vapor_mm,[0_int64],2)== &
    transfer(context%observed_vapor_mm,[0_int64],2))
  else
   valid=valid.and..not.context%observed_vapor_available
  endif
'''+s[end:]
    start = s.index(' subroutine trial_warm_unponded_interface(')
    end = s.index('\n end subroutine', start)
    part = s[start:end]
    a = '  if(.not.context%actual_water_ports)gf%exfiltration=es\n'
    part = once(part, a, a+'''  out%requested_soil_vapor_mm=es;out%requested_surface_liquid_vapor_mm=ep
  if(context%observed_vapor_available)then
   ! Independent CURRENT port agreement, before physical materialization.
   ! qtop is NET and remains the sole source in gf; it is not REVA.
   if(abs(es-context%observed_vapor_mm(1))>PE_MASS_LIMIT.or. &
    abs(ep-context%observed_vapor_mm(2))>PE_MASS_LIMIT)return
   es=context%observed_vapor_mm(1);ep=context%observed_vapor_mm(2)
   out%actual_vapor_bound=.true.
  endif
''')
    a = '   numerical_probe%coordinate_mode=out%coordinate_mode;'
    part = once(part, a, '''   numerical_probe%actual_vapor_bound=out%actual_vapor_bound
   numerical_probe%requested_soil_vapor_mm=out%requested_soil_vapor_mm
   numerical_probe%requested_surface_liquid_vapor_mm=out%requested_surface_liquid_vapor_mm
'''+a)
    s = s[:start]+part+s[end:]
    p.write_text(s, newline='\n')


def patch_shared(path):
    p = owned(path); s = p.read_text()
    a = '  logical::operational_actual_ground_ports=.false.\n'
    s = once(s, a, a+'  real(real64)::operational_observed_vapor_mm(2)=0\n')
    # Optional absence must stay absence in the old path. A request-provided
    # allocatable pair supports exact constructor/validator lineage unchanged.
    a = '  real(real64)::operational_observed_vapor_mm(2)=0\n'
    s = once(s, a, '  real(real64),allocatable::operational_observed_vapor_mm(:)\n')
    a = '    r%operational_actual_ground_ports))return'
    s = once(s, a, '    r%operational_actual_ground_ports,r%operational_observed_vapor_mm))return')
    p.write_text(s, newline='\n')


def patch_wrapper(path):
    p = owned(path); s = p.read_text()
    a = '   r%operational_actual_ground_ports)\n'
    s = once(s, a, '   r%operational_actual_ground_ports,r%operational_observed_vapor_mm)\n')
    p.write_text(s, newline='\n')


def patch_boundary(path):
    p = owned(path); s = p.read_text()
    a = '  current%operational_actual_ground_ports=actual_context.and.operational_actual_ports_ready\n'
    s = once(s, a, a+'''  if(allocated(current%operational_observed_vapor_mm))deallocate(current%operational_observed_vapor_mm)
  if(current%operational_actual_ground_ports)then
   if(.not.operational_actual_ports%observed.or..not.operational_actual_ports%native_water_admitted)return
   allocate(current%operational_observed_vapor_mm(2))
   current%operational_observed_vapor_mm=[operational_actual_ports%reva_mm,operational_actual_ports%epd_mm]
  endif
''')
    p.write_text(s, newline='\n')
