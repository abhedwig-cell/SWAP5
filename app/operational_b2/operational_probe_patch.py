"""Distinct numerical wet/ground maps; frozen-copy component, no admission.

Requires material_context_patch and probe_phase_patch including condensate.
Physical public APIs remain intact and call the SAME private native body.
These probe entries are not yet a physical Shared solver or transaction.
"""
from pathlib import Path
import re
def once(s,old,new):
 if s.count(old)!=1:raise ValueError(('operational probe anchor',old[:110],s.count(old)))
 return s.replace(old,new,1)
def block(s,name):
 m=re.search(r'^ subroutine '+name+r'\((.*?)\)\n',s,re.M|re.S)
 if not m:raise ValueError(name)
 end=s.index('\n end subroutine',m.end())+len('\n end subroutine')
 args=[v.strip() for v in m.group(1).replace('&','').replace('\n','').split(',')]
 body=s[m.end():end]
 decl='\n'.join(l for l in body.splitlines() if 'intent(' in l.lower())+'\n'
 return m.start(),end,args,body,decl
def patch_wet(path):
 p=Path(path);s=p.read_text()
 s=once(s,' implicit none\n',' use mod_b2_air_condensate_export,only:probe_b2_condensate_coordinate,b2_condensate_coordinate_probe_t,observe_b2_condensate_enthalpy_prepared\n implicit none\n')
 s=once(s,' public::prepare_operational_wet_context,valid_operational_wet_context\n',
  WET_TYPE+' public::prepare_operational_wet_context,valid_operational_wet_context,probe_operational_wet_callback,decode_operational_wet_probe_coordinate\n')
 a,b,args,body,decl=block(s,'trial_operational_wet_callback')
 signature=','.join(args)
 wrapper=' subroutine trial_operational_wet_callback('+signature+')\n'+decl+\
  '  call operational_wet_callback_impl('+signature+')\n end subroutine\n'
 probe_decl=decl.replace('type(operational_wet_receipt_t),intent(out)::out','type(operational_wet_probe_t),intent(out)::out')
 probe=' subroutine probe_operational_wet_callback('+signature+')\n'+probe_decl+\
  '  type(operational_wet_receipt_t)::stage\n  call operational_wet_callback_impl('+','.join(args[:-1])+',stage,out)\n'+\
  '  if(.not.out%numerical_available)out%status=stage%status\n end subroutine\n'
 body='  type(operational_wet_probe_t),optional,intent(out)::numerical_probe\n'+body
 body=once(body,'  out=operational_wet_receipt_t()\n','  out=operational_wet_receipt_t()\n  if(present(numerical_probe))numerical_probe=operational_wet_probe_t()\n')
 old='''  call decode_operational_wet_coordinate(context,coordinate,out%target_c,out%target_ice_fraction, &
   out%condensed_specific_j_kg,status)
'''
 body=once(body,old,'''  if(present(numerical_probe))then
   call decode_operational_wet_probe_coordinate(context,coordinate,out%target_c,out%target_ice_fraction, &
    out%condensed_specific_j_kg,status)
  else
'''+old+'  endif\n')
 begin=body.index('  call trial_b2_phase_canopy_prepared(');end=body.index('  out%empty_gauge=',begin)
 old=body[begin:end]
 numerical=old[:old.index('  out%status=')].replace('call trial_b2_phase_canopy_prepared(', 'call probe_b2_phase_canopy(')
 # Prepared full has out before optional dry streams; probe has context before
 # out. Preserve all SAME inputs and their exact grouping.
 numerical=once(numerical,'wet_demand,out%heat_j_m2,out%canopy,min(0d0,dry_demand), &\n',
  'wet_demand,out%heat_j_m2,context%material,numerical_probe%canopy,min(0d0,dry_demand), &\n')
 numerical=once(numerical,'   dry_liquid,dry_ice,dry_c,material_context=context%material)\n','   dry_liquid,dry_ice,dry_c)\n')
 body=body[:begin]+'''  if(present(numerical_probe))then
'''+numerical+'''   out%status=numerical_probe%canopy%status
   if(.not.numerical_probe%canopy%numerical_available)return
  else
'''+old+'  endif\n'+body[end:]
 old='''  if(out%canopy%phase%candidate%water%liquid+out%canopy%phase%candidate%water%ice==0) &
   out%canopy%phase%candidate%water%temperature=out%target_c
'''
 body=once(body,old,'''  if(present(numerical_probe))then
   if(numerical_probe%canopy%phase%candidate%water%liquid+numerical_probe%canopy%phase%candidate%water%ice==0) &
    numerical_probe%canopy%phase%candidate%water%temperature=out%target_c
   numerical_probe%coordinate_mode=context%mode;numerical_probe%empty_gauge=out%empty_gauge
   numerical_probe%target_c=out%target_c;numerical_probe%target_ice_fraction=out%target_ice_fraction
   numerical_probe%condensed_specific_j_kg=out%condensed_specific_j_kg;numerical_probe%heat_j_m2=out%heat_j_m2
   numerical_probe%status=OPERATIONAL_WET_NUMERICAL_CANDIDATE;numerical_probe%numerical_available=.true.;return
  endif
'''+old)
 implementation=' subroutine operational_wet_callback_impl('+signature+',numerical_probe)\n'+body
 s=s[:a]+wrapper+probe+implementation+s[b:]
 decoder=WET_DECODER.replace('SCOPE','wet')
 s=once(s,'\nend module\n','\n'+decoder+'\nend module\n')
 p.write_text(s,newline='\n')
def patch_ground(path):
 p=Path(path);s=p.read_text()
 s=once(s,' implicit none\n',' use mod_b2_air_condensate_export,only:probe_b2_condensate_coordinate,b2_condensate_coordinate_probe_t,observe_b2_condensate_enthalpy_prepared\n implicit none\n')
 s=once(s,' public::prepare_operational_ground_context,valid_operational_ground_context\n',
  GROUND_TYPE+' public::prepare_operational_ground_context,valid_operational_ground_context,probe_operational_ground_callback, &\n'
  '  decode_operational_ground_probe_coordinate,probe_operational_ground_air_coordinate\n')
 a,b,args,body,decl=block(s,'trial_operational_ground_callback')
 signature=','.join(args)
 wrapper=' subroutine trial_operational_ground_callback('+signature+')\n'+decl+\
  '  call operational_ground_callback_impl(context,coordinate,canopy%produced,canopy%liquid_throughfall, &\n'+\
  '   canopy%ice_throughfall,canopy%snow_ice_throughfall,canopy%phase%candidate%water%temperature,potential_vapor_mm,node_c,out)\n end subroutine\n'
 probe_decl=decl.replace('type(b2_phase_canopy_result_t),intent(in)::canopy','type(b2_phase_canopy_probe_t),intent(in)::canopy').replace('type(operational_ground_receipt_t),intent(out)::out','type(operational_ground_probe_t),intent(out)::out')
 probe=' subroutine probe_operational_ground_callback('+signature+')\n'+probe_decl+\
  '  type(operational_ground_receipt_t)::stage\n'+\
  '  call operational_ground_callback_impl(context,coordinate,canopy%numerical_available,canopy%liquid_throughfall, &\n'+\
  '   canopy%ice_throughfall,canopy%snow_ice_throughfall,canopy%phase%candidate%water%temperature,potential_vapor_mm,node_c,stage,out)\n'+\
  '  if(.not.out%numerical_available)out%status=stage%status\n end subroutine\n'
 body=once(body,'  type(b2_phase_canopy_result_t),intent(in)::canopy\n',
  '  logical,intent(in)::canopy_ready\n  real(real64),intent(in)::canopy_liquid,canopy_ice,canopy_snow_ice,canopy_c\n')
 for old,new in [('canopy%phase%candidate%water%temperature','canopy_c'),('canopy%liquid_throughfall','canopy_liquid'),
   ('canopy%ice_throughfall','canopy_ice'),('canopy%snow_ice_throughfall','canopy_snow_ice'),('canopy%produced','canopy_ready')]:body=body.replace(old,new)
 body='  type(operational_ground_probe_t),optional,intent(out)::numerical_probe\n'+body
 body=once(body,'  out=operational_ground_receipt_t()\n','  out=operational_ground_receipt_t()\n  if(present(numerical_probe))numerical_probe=operational_ground_probe_t()\n')
 old='  call decode_operational_ground_coordinate(context,coordinate,temperature,chi,hc,status)\n'
 body=once(body,old,'''  if(present(numerical_probe))then
   call decode_operational_ground_probe_coordinate(context,coordinate,temperature,chi,hc,status)
  else
'''+old+'  endif\n')
 call='    call trial_b2_surface_phase_pool_prepared(context%p,context%base,gf,out%phase,context%material)\n'
 if body.count(call)!=1:raise ValueError(('bare phase call',body.count(call)))
 # Same scalar candidate fields feed original supply/zero-end guards. The
 # private full scratch has produced=.false.; it is NEVER returned by probe.
 guard='    if(.not.out%phase%produced)return\n'
 body=once(body,call+guard,GROUND_POOL_CALL.replace('INDENT','    ')+call+guard+'    endif\n')
 old='    call trial_empty_ground_phase(context,gf,out%phase)\n    if(.not.out%phase%produced)return\n'
 body=once(body,old,GROUND_EMPTY_CALL)
 old='\n   call trial_b2_surface_phase_pool_prepared(context%p,context%base,gf,out%phase,context%material)\n   if(.not.out%phase%produced)return\n'
 body=once(body,old,'\n'+GROUND_POOL_CALL.replace('INDENT','   ')+old[1:]+'   endif\n')
 old='  out%forcing=gf;out%boesten_candidate=br%candidate_state;out%available=.true.;out%status=0\n'
 body=once(body,old,GROUND_FINISH+old)
 implementation=' subroutine operational_ground_callback_impl(context,coordinate,canopy_ready,canopy_liquid,canopy_ice, &\n'+\
  '  canopy_snow_ice,canopy_c,potential_vapor_mm,node_c,out,numerical_probe)\n'+body
 s=s[:a]+wrapper+probe+implementation+s[b:]
 s=once(s,'\nend module\n','\n'+WET_DECODER.replace('SCOPE','ground')+GROUND_AIR_PROXY+'\nend module\n')
 p.write_text(s,newline='\n')
WET_TYPE=''' integer,parameter,public::OPERATIONAL_WET_NUMERICAL_CANDIDATE=390
 type,public::operational_wet_probe_t
  integer::status=1,coordinate_mode=0
  logical::numerical_available=.false.,empty_gauge=.false.
  real(real64)::heat_j_m2=0,target_c=0,target_ice_fraction=0,condensed_specific_j_kg=0
  type(b2_phase_canopy_probe_t)::canopy
 end type
'''
WET_DECODER=''' subroutine decode_operational_SCOPE_probe_coordinate(context,coordinate,t,chi,hc,status)
  type(operational_SCOPE_context_t),intent(in)::context
  real(real64),intent(in)::coordinate
  real(real64),intent(out)::t,chi,hc
  integer,intent(out)::status
  type(b2_condensate_coordinate_probe_t)::point
  real(real64)::hv
  t=0;chi=0;hc=0;status=1
  if(.not.context%ready.or..not.ieee_is_finite(coordinate))return
  if(context%mode==2)then
   call probe_b2_condensate_coordinate(context%p,context%material,coordinate,point)
   if(.not.point%numerical_available)return
   t=point%temperature_c;chi=point%ice_fraction;hc=point%specific_j_kg;status=0
  else
   t=coordinate;chi=merge(1d0,0d0,t<0)
   if(t<context%p%phase%tmin.or.t>context%p%phase%tmax)return
   call observe_b2_condensate_enthalpy_prepared(context%p,t,chi,hc,hv,status,context%material)
  endif
 end subroutine
'''
GROUND_TYPE=''' integer,parameter,public::OPERATIONAL_GROUND_NUMERICAL_CANDIDATE=490
 type,public::operational_ground_probe_t
  integer::status=1,coordinate_mode=0
  logical::numerical_available=.false.,bare_soil=.false.,empty_gauge=.false.
  real(real64)::heat_j_m2=0,target_c=0,target_ice_fraction=0,condensed_specific_j_kg=0
  real(real64)::vapor_mm=0,potential_vapor_mm=0,soil_vapor_mm=0,pool_vapor_mm=0,drain_mm=0,soil_sensible_source_j_m2=0
  type(b2_phase_pool_probe_t)::phase
  type(b2_phase_pool_forcing_t)::forcing
  type(boesten_evaporation_state_t)::boesten_candidate
 end type
'''
GROUND_POOL_CALL='''INDENTif(present(numerical_probe))then
INDENT call probe_b2_surface_phase_pool(context%p,context%base,gf,context%material,numerical_probe%phase)
INDENT if(.not.numerical_probe%phase%numerical_available)return
INDENT out%phase%candidate=numerical_probe%phase%candidate
INDENT out%phase%pond_liquid=numerical_probe%phase%pond_liquid
INDENT out%phase%runoff=numerical_probe%phase%runoff;out%phase%infiltration=numerical_probe%phase%infiltration
INDENTelse
'''
GROUND_EMPTY_CALL='''    if(present(numerical_probe))then
     call probe_b2_surface_phase_pool(context%p,context%base,gf,context%material,numerical_probe%phase)
     if(.not.numerical_probe%phase%numerical_available)return
     out%phase%candidate=numerical_probe%phase%candidate
     out%phase%pond_liquid=numerical_probe%phase%pond_liquid
     out%phase%runoff=numerical_probe%phase%runoff;out%phase%infiltration=numerical_probe%phase%infiltration
    else
     call trial_empty_ground_phase(context,gf,out%phase)
     if(.not.out%phase%produced)return
    endif
'''
GROUND_FINISH='''  if(present(numerical_probe))then
   numerical_probe%coordinate_mode=out%coordinate_mode;numerical_probe%bare_soil=out%bare_soil
   numerical_probe%empty_gauge=out%empty_gauge;numerical_probe%target_c=out%target_c
   numerical_probe%target_ice_fraction=out%target_ice_fraction
   numerical_probe%condensed_specific_j_kg=out%condensed_specific_j_kg
   numerical_probe%potential_vapor_mm=out%potential_vapor_mm;numerical_probe%vapor_mm=out%vapor_mm
   numerical_probe%soil_vapor_mm=out%soil_vapor_mm;numerical_probe%pool_vapor_mm=out%pool_vapor_mm
   numerical_probe%drain_mm=out%drain_mm;numerical_probe%heat_j_m2=out%heat_j_m2
   numerical_probe%soil_sensible_source_j_m2=out%soil_sensible_source_j_m2
   numerical_probe%forcing=gf;numerical_probe%boesten_candidate=br%candidate_state
   numerical_probe%status=OPERATIONAL_GROUND_NUMERICAL_CANDIDATE;numerical_probe%numerical_available=.true.;return
  endif
'''
GROUND_AIR_PROXY=''' subroutine probe_operational_ground_air_coordinate(context,parameters,coordinate,probe)
  type(operational_ground_context_t),intent(in)::context
  type(b2_phase_pool_parameters_t),intent(in)::parameters
  real(real64),intent(in)::coordinate
  type(b2_condensate_coordinate_probe_t),intent(out)::probe
  probe=b2_condensate_coordinate_probe_t()
  if(.not.context%ready)return
  call probe_b2_condensate_coordinate(parameters,context%material,coordinate,probe)
 end subroutine
'''
