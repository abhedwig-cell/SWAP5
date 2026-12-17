"""Frozen-copy connected ground/Pond seams; original OFF routes preserved."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(('ground Pond anchor',a[:100],s.count(a)))
 return s.replace(a,b,1)
def owned(path):
 p=Path(path)
 if p.is_symlink() or p.is_junction() or p.stat().st_nlink!=1:raise ValueError('ordinary owned source copy required')
 if any((a/'.git').exists() for a in p.resolve().parents):raise ValueError('Git native source must not be patched')
 return p

def small_runoff(s):
 # SAME native law; remove only ON's nonconservative numerical shortcut.
 s=once(s,'      if (dabs(runots) < 1.0d-6) then',
  '''      if (dabs(runots) < 1.0d-6 .and. .not.(operational_b2_enabled().and.runots/=0d0.and. &
           swdra/=2.and.dabs(rsroexp-1d0)<1d-6)) then''')
 return once(s,'      else if (dabs(runots) >= 1.0d-6 .AND. swdra /= 2 .AND. dabs(rsroexp-1.0d0) < 1.0d-6) then',
  '      else if ((dabs(runots) >= 1.0d-6.or.operational_b2_enabled()).AND.swdra/=2.AND.dabs(rsroexp-1d0)<1d-6) then')

def three_way_vapor(s):
 # ON's independently funded Es/Ep ports are not the original mutually
 # exclusive old-Pond classification. Only SOIL Es uses native Emax;
 # canonical PW31 FULL receipts own surface-liquid Ep supply/admission.
 # The complete original OFF block remains literal beneath this branch.
 start=s.index('      if (pondm1 > 1.0d-10) then')
 end=s.index('\n      end if',start)+len('\n      end if')
 original=s[start:end]
 s=s[:start]+'''      if (operational_b2_enabled()) then
       if (swredu == 0) then
         reva = min(peva,max(0.0d0,Emax))
       else
         reva = min(empreva,max(0.0d0,Emax))
       end if
       epd = epond
    else
'''+original+'\n      end if'+s[end:]
 return s

def patch_native(folder):
 folder=Path(folder)
 for name in ('boundtop.f90','headcalc.f90'):
  p=owned(folder/name);s=p.read_text()
  if name=='boundtop.f90':
   marker='module MOD_top\n\n'
   s=once(s,marker,marker+'   use mod_operational_b2_boundary,only:operational_phase_source_rate,operational_view_source_rate,operational_b2_enabled\n')
  else:
   marker='   use MOD_meteo,          only: nraidt\n'
   s=once(s,marker,marker+'   use mod_operational_b2_boundary,only:operational_phase_source_rate,operational_view_source_rate,operational_b2_enabled\n')
  q='q0 = (nraidt+nird+melt)*(1.0d0-ArMpSs) + runon - reva - epd'
  s=once(s,q,q+'\n      if(operational_b2_enabled())then\n       q0=q0+operational_phase_source_rate\n       q0=q0+operational_view_source_rate\n      endif')
  if name=='headcalc.f90':
   # Both matrix and macro native pond-balance expressions; source is already
   # a liquid-Pond transfer, not subject to raw-rain macropore partition.
   marker='deviat = pond - pondm1 + epd*dt + reva*dt - (nraidt+nird+Melt)*dt - runon*dt + runots - qtop * dt'
   if s.count(marker)!=2:raise ValueError('two native pond balances required')
   lines=[]
   for line in s.splitlines():
    lines.append(line)
    if marker in line:
     lines.extend(['         if(operational_b2_enabled())then',
      '          deviat=deviat-operational_phase_source_rate*dt',
      '          deviat=deviat-operational_view_source_rate*dt','         endif'])
   s='\n'.join(lines)+'\n'
  else:
   s=three_way_vapor(s)
   # Original shortcut retains a small nonzero runoff but omits its Pond
   # withdrawal. ON uses the SAME existing analytic RSRO1 branch instead.
   # The OFF shortcut/body and other runoff-law routes remain unchanged.
   s=small_runoff(s)
  p.write_text(s,newline='\n')

def patch_shared(path):
 p=owned(path);s=p.read_text()
 s=once(s,' use mod_b2_surface_phase_pool,only:b2_phase_pool_parameters_t\n',
  ' use mod_b2_surface_phase_pool,only:b2_phase_pool_parameters_t\n use mod_operational_b2_ground_pond,only:ground_pond_snapshot_t\n')
 s=once(s,'  logical::operational_constitutive_probes=.false.\n',
  '  logical::operational_constitutive_probes=.false.\n  logical::operational_combined_pond=.false.\n  logical::operational_actual_ground_ports=.false.\n  real(real64)::operational_native_runoff_mm=0\n  type(ground_pond_snapshot_t),allocatable::operational_pond_origin\n')
 s=once(s,'    r%boesten_parameters,r%boesten_state,r%hydraulic%ponding_depth))return',
  '    r%boesten_parameters,r%boesten_state,r%hydraulic%ponding_depth, &\n    r%operational_combined_pond,r%operational_native_runoff_mm,r%operational_pond_origin, &\n    r%operational_actual_ground_ports))return')
 p.write_text(s,newline='\n')

def patch_ground_wrapper(path):
 p=owned(path);s=p.read_text()
 old='   r%hydraulic%ponding_depth)\n'
 s=once(s,old,'   r%hydraulic%ponding_depth,r%operational_combined_pond,r%operational_native_runoff_mm,r%operational_pond_origin, &\n   r%operational_actual_ground_ports)\n')
 p.write_text(s,newline='\n')

def patch_callback(path):
 p=owned(path);s=p.read_text()
 s=once(s,' use mod_b2_surface_phase_pool\n',' use mod_b2_surface_phase_pool\n use mod_operational_b2_ground_pond,only:bound_ground_pond_phase_parameters,GP_OK, &\n  ground_pond_snapshot_t,valid_ground_pond_snapshot\n')
 s=once(s,'  logical::ready=.false.\n','  logical::ready=.false.,combined_pond=.false.\n  real(real64)::native_runoff_mm=0\n')
 begin=s.index(' subroutine prepare_operational_ground_context(');end=s.index('\n end subroutine',begin)
 constructor=s[begin:end]
 constructor=once(constructor,'  soil_donor_c,boesten_parameters,boesten_state,context,status,pond_cm)\n',
  '  soil_donor_c,boesten_parameters,boesten_state,context,status,pond_cm,combined_pond,native_runoff_mm,origin)\n')
 constructor=once(constructor,'  real(real64),optional,intent(in)::pond_cm\n',
  '  real(real64),optional,intent(in)::pond_cm,native_runoff_mm\n  logical,optional,intent(in)::combined_pond\n  type(ground_pond_snapshot_t),optional,intent(in)::origin\n')
 constructor=once(constructor,'  context=operational_ground_context_t();status=1\n',
  '''  context=operational_ground_context_t();status=1
  if(present(combined_pond))context%combined_pond=combined_pond
  if(present(native_runoff_mm))context%native_runoff_mm=native_runoff_mm
  if(.not.ieee_is_finite(context%native_runoff_mm))return
  if(context%combined_pond)then
   if(.not.present(origin))return
   if(.not.valid_ground_pond_snapshot(origin,p,base))return
  endif
''')
 constructor=once(constructor,'  type(b2_phase_pool_forcing_t)::zero\n',
  '  type(b2_phase_pool_forcing_t)::zero\n  type(b2_phase_pool_parameters_t)::initial_p\n')
 constructor=once(constructor,'  call trial_b2_surface_phase_pool(p,base,zero,probe)\n',
 '''  initial_p=p
  if(context%combined_pond)then
   call bound_ground_pond_phase_parameters(p,base,zero,initial_p,status)
   if(status/=GP_OK)return
  endif
  call trial_b2_surface_phase_pool(initial_p,base,zero,probe)
''')
 constructor=once(constructor,'  context%p=p;context%p%pond_capacity=0;context%base=base;context%incoming=incoming\n',
  '  context%p=p;context%base=base;context%incoming=incoming\n  if(.not.context%combined_pond)context%p%pond_capacity=0\n')
 constructor=once(constructor,'  if(any([incoming%infiltration,incoming%exfiltration,incoming%heat_j_m2,incoming%vapor_export]/=0))return\n',
 '''  if(any([incoming%heat_j_m2,incoming%vapor_export]/=0))return
  if(context%combined_pond)then
   if(.not.all(ieee_is_finite([incoming%infiltration,incoming%exfiltration,context%native_runoff_mm])))return
   if(min(incoming%infiltration,incoming%exfiltration,context%native_runoff_mm)<0)return
   if(context%native_runoff_mm>incoming%infiltration)return
  else
   if(any([incoming%infiltration,incoming%exfiltration,context%native_runoff_mm]/=0))return
  endif
''')
 # An exact-empty template is reusable only with zero hydraulic material ports.
 constructor=once(constructor,'   incoming%rain==0.and.incoming%snow==0.and.incoming%material_liquid_in==0.and.incoming%material_ice_in==0)then',
  '   incoming%rain==0.and.incoming%snow==0.and.incoming%material_liquid_in==0.and.incoming%material_ice_in==0.and. &\n   incoming%infiltration==0.and.incoming%exfiltration==0)then')
 s=s[:begin]+constructor+s[end:]
 begin=s.index(' logical function valid_operational_ground_context(');end=s.index('\n end function',begin)
 valid=s[begin:end]
 valid=once(valid,'  hydraulic_capacity_mm,soil_donor_c,boesten_parameters,boesten_state,pond_cm)result(valid)',
  '  hydraulic_capacity_mm,soil_donor_c,boesten_parameters,boesten_state,pond_cm,combined_pond,native_runoff_mm,origin)result(valid)')
 valid=once(valid,'  real(real64),optional,intent(in)::pond_cm\n',
  '  real(real64),optional,intent(in)::pond_cm,native_runoff_mm\n  logical,optional,intent(in)::combined_pond\n  type(ground_pond_snapshot_t),optional,intent(in)::origin\n')
 valid+='''
  if(present(combined_pond))then
   valid=valid.and.(combined_pond.eqv.context%combined_pond)
  else
   valid=valid.and..not.context%combined_pond
  endif
  if(present(native_runoff_mm))then
   if(.not.ieee_is_finite(native_runoff_mm))then
    valid=.false.;return
   endif
   valid=valid.and.native_runoff_mm==context%native_runoff_mm
  else
   valid=valid.and.context%native_runoff_mm==0
  endif
  if(context%combined_pond)then
   if(.not.present(origin))then
    valid=.false.;return
   endif
   valid=valid.and.valid_ground_pond_snapshot(origin,context%p,context%base)
  endif
'''
 s=s[:begin]+valid+s[end:]
 begin=s.index(' subroutine operational_ground_callback_impl(');end=s.index('\n end subroutine',begin)
 body=s[begin:end]
 body=once(body,'  type(b2_phase_pool_forcing_t)::gf\n','  type(b2_phase_pool_forcing_t)::gf,bound_forcing\n  type(b2_phase_pool_parameters_t)::effective_p\n  real(real64)::ice_vapor\n  real(real128)::available_mass\n')
 body=once(body,'  if(temperature>=0.and.chi==0)out%bare_soil=.true.\n',
 '''  if(temperature>=0.and.chi==0.and..not.context%combined_pond)out%bare_soil=.true.
  if(context%combined_pond)then
   if(context%base%water%liquid+context%base%water%ice+total>0.or. &
    context%pond_cm>0.or.potential_vapor_mm<0)out%bare_soil=.false.
   ! An actual upward soil flux through an empty interface is NOT a finite
   ! surface inventory or the next evaporation capacity. HeadCalc remains
   ! the independent hydraulic supply authority for this exact-empty case.
   if(out%bare_soil)then
    gf%infiltration=0;gf%exfiltration=0
   endif
  endif
  effective_p=context%p
  if(context%combined_pond)then
   bound_forcing=gf;bound_forcing%vapor_export=min(0d0,potential_vapor_mm)
   call bound_ground_pond_phase_parameters(context%p,context%base,bound_forcing,effective_p,status)
   if(status/=GP_OK)return
  endif
''')
 body=once(body,'   if(context%pond_cm>BOESTEN_EVAP_PONDING_CLASSIFICATION_CM.and.temperature<0)then',
  '   if(context%pond_cm>BOESTEN_EVAP_PONDING_CLASSIFICATION_CM.and.temperature<0.and..not.context%combined_pond)then')
 body=once(body,'   capacity=context%base%water%liquid+context%base%water%ice+total\n',
 '''   capacity=context%base%water%liquid+context%base%water%ice+total
   if(context%combined_pond.and.potential_vapor_mm>=0)then
    available_mass=remaining_b2_pool_mass(real(context%base%water%liquid,real128)+context%base%water%ice+ &
     real(total,real128)+gf%exfiltration+real(max(0d0,-potential_vapor_mm),real128),gf%infiltration)
    if(available_mass<0)return
    capacity=real(available_mass,real64)
   endif
''')
 # Same native phase/material owner and original material-context validation.
 for name in ('materialize_b2_phase_coordinate_prepared','trial_b2_surface_phase_pool_prepared','probe_b2_surface_phase_pool'):
  body=body.replace(name+'(context%p,',name+'(effective_p,')
 old='   bf%wetting_rate=out%drain_mm*8640d0/context%seconds\n'
 if body.count(old)!=2:raise ValueError('two native Boesten wetting sites required')
 body=body.replace(old,old+'   if(context%combined_pond)bf%wetting_rate=(gf%infiltration-context%native_runoff_mm)*8640d0/context%seconds\n')
 # Phase-authoritative vapor partition. Never count warm Pond evaporation as
 # snow sublimation, nor duplicate its mass in EPD and SSNOW.
 finish='  if(present(numerical_probe))then\n   numerical_probe%coordinate_mode='
 body=once(body,finish,'''  if(context%combined_pond.and..not.out%bare_soil)then
   if(out%vapor_mm>=0)then
    if(present(numerical_probe))then
     ice_vapor=numerical_probe%phase%ice_vapor_export
    else
     ice_vapor=out%phase%ice_vapor_export
    endif
    out%pool_vapor_mm=ice_vapor;out%soil_vapor_mm=out%vapor_mm-ice_vapor
   elseif(out%target_c<=0)then
    out%pool_vapor_mm=out%vapor_mm;out%soil_vapor_mm=0
   else
    out%pool_vapor_mm=0;out%soil_vapor_mm=out%vapor_mm
   endif
  endif
'''+finish)
 s=s[:begin]+body+s[end:];p.write_text(s,newline='\n')
