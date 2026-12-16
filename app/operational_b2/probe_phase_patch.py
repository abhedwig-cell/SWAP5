"""Distinct NUMERICAL constitutive probes on owned frozen native copies only.

Apply after caloric/material-context patches. Original FULL public APIs retain
their ABI and full PW31/E13 gates. Probe objects cannot be physical produced
objects. All equilibrium/material/drainage arithmetic has ONE native owner.
Shared/Newton integration must obtain a fresh FULL bundle before admission.
"""
from pathlib import Path
import argparse
def once(s,old,new):
 if s.count(old)!=1:raise ValueError(('phase probe anchor',old[:110],s.count(old)))
 return s.replace(old,new,1)
def patch_water(path):
 p=Path(path);s=p.read_text()
 s=once(s,' public::trial_pure_water31\n',WATER_TYPE+' public::trial_pure_water31,probe_pure_water31\n')
 start=s.index(' subroutine trial_pure_water31(');end=s.index('\n end subroutine',start)+len('\n end subroutine')
 old=s[start:end];body=old[old.index('\n')+1:]
 split=body.index('  ! Actual retained production caloric component checks the rounded candidate.\n')
 declarations=body[:body.index('  out=pure_water31_result_t()\n')]
 prefix=body[len(declarations):split]
 suffix=body[split:]
 wrapper=old[:old.index('\n')+1]+declarations+'''  call calculate_native_water31_candidate(properties,prior,heat,heat_known,out,candidate)
  if(out%status/=PW31_CALORIC)return
'''+suffix
 common_decl=once(declarations,'  type(pure_water31_state_t)::candidate\n','  type(pure_water31_state_t),intent(out)::candidate\n')
 common=' subroutine calculate_native_water31_candidate(properties,prior,heat,heat_known,out,candidate)\n'+common_decl+prefix+' end subroutine\n'
 s=s[:start]+wrapper+'\n'+common+WATER_API+s[end:]
 p.write_text(s,newline='\n')
def patch_pool(path):
 p=Path(path);s=p.read_text()
 s=once(s,' type,public::b2_pool_material_context_t\n',POOL_TYPE+' type,public::b2_pool_material_context_t\n')
 s=once(s,' public::prepare_b2_pool_material_context,valid_b2_pool_material_context,observe_b2_pool_material\n',
  ' public::prepare_b2_pool_material_context,valid_b2_pool_material_context,observe_b2_pool_material,probe_b2_surface_phase_pool\n')
 name=' subroutine trial_b2_surface_phase_pool_impl(p,s,f,o,material_context)\n'
 s=once(s,name,' subroutine trial_b2_surface_phase_pool_impl(p,s,f,o,material_context,numerical_probe)\n'
  '  type(b2_phase_pool_probe_t),optional,intent(out)::numerical_probe\n')
 start=s.index(' subroutine trial_b2_surface_phase_pool_impl(');end=s.index('\n end subroutine',start)+len('\n end subroutine')
 body=s[start:end]
 body=once(body,'  type(pure_water31_result_t)::native\n',
  '  type(pure_water31_result_t)::native\n  type(pure_water31_probe_t)::water_probe\n')
 body=once(body,'  o=b2_phase_pool_result_t()\n','  o=b2_phase_pool_result_t()\n  if(present(numerical_probe))numerical_probe=b2_phase_pool_probe_t()\n')
 old='''  if(present(material_context))then
   if(.not.valid_b2_pool_material_context(p,material_context))return
   r=material_context%caloric;o%ledger=material_context%initial_ledger
  else
   call initialize_b2_pool_caloric(r,p)
   call prepare_phase_energy13_material_observer(r,material_observer,st,o%ledger)
  endif
  if(.not.o%ledger%admissible)return
'''
 body=once(body,old,'''  if(present(numerical_probe))then
   if(.not.present(material_context))return
   if(.not.valid_b2_pool_material_context(p,material_context))return
  else
'''+old+'  endif\n')
 old='''   call trial_pure_water31(p%phase,reference,real(energy,real64),.true.,native)
   o%native_status=native%status
   if(.not.native%candidate_available)return
'''
 body=once(body,old,'''   if(present(numerical_probe))then
    call probe_pure_water31(p%phase,reference,real(energy,real64),.true.,water_probe)
    o%native_status=water_probe%status
    if(.not.water_probe%numerical_available)return
    native%candidate=water_probe%candidate
   else
'''+old+'   endif\n')
 body=once(body,'  r%t0=[s%water%temperature];r%t1=[t]\n',
 '''  if(present(numerical_probe))then
   call pack_numerical_pool_candidate(o,numerical_probe)
   return
  endif
  r%t0=[s%water%temperature];r%t1=[t]
''')
 s=s[:start]+body+s[end:]
 s=once(s,'\ncontains\n','\ncontains\n'+POOL_API)
 p.write_text(s,newline='\n')
def patch_canopy(path):
 p=Path(path);s=p.read_text()
 s=once(s,' public::trial_b2_phase_canopy,trial_b2_phase_canopy_prepared\n',
  CANOPY_TYPE+' public::trial_b2_phase_canopy,trial_b2_phase_canopy_prepared,probe_b2_phase_canopy\n')
 header=' subroutine trial_b2_phase_canopy_impl(parameters,base,capacity,rain,snow,rain_c,snow_c,vapor_donor_c,demand,heat,out,dry_demand,dry_liquid,dry_ice,dry_c,material_context)\n'
 s=once(s,header,header[:-2]+',numerical_probe)\n  type(b2_phase_canopy_probe_t),optional,intent(out)::numerical_probe\n')
 s=once(s,'  out=b2_phase_canopy_result_t()\n','  out=b2_phase_canopy_result_t()\n  if(present(numerical_probe))numerical_probe=b2_phase_canopy_probe_t()\n')
 start=s.index('  if(m==0.and.heat==0)then\n');end=s.index('  overflow=out%allocation%overflow_mm\n',start)
 old=s[start:end]
 replacement='''  if(present(numerical_probe))then
   if(.not.present(material_context))return
   if(m==0.and.heat==0)then
    ! SAME native empty shortcut; no fictitious inventory/trajectory ledger.
    numerical_probe%phase%numerical_available=.true.
    numerical_probe%phase%status=B2_POOL_NUMERICAL_CANDIDATE
   else
    call probe_b2_surface_phase_pool(p,base,f,material_context,numerical_probe%phase)
   endif
   if(.not.numerical_probe%phase%numerical_available)then
    out%status=numerical_probe%phase%status;return
   endif
   out%phase%candidate=numerical_probe%phase%candidate
  else
'''+old+'  endif\n'
 s=s[:start]+replacement+s[end:]
 s=once(s,'  out%phase%caloric%m1(1,1)=out%phase%candidate%water%liquid\n',
 '''  if(present(numerical_probe))then
   numerical_probe%allocation=out%allocation
   numerical_probe%phase%candidate=out%phase%candidate
   numerical_probe%liquid_throughfall=out%liquid_throughfall
   numerical_probe%ice_throughfall=out%ice_throughfall
   numerical_probe%snow_ice_throughfall=out%snow_ice_throughfall
   numerical_probe%status=B2_CANOPY_NUMERICAL_CANDIDATE
   numerical_probe%numerical_available=.true.;return
  endif
  out%phase%caloric%m1(1,1)=out%phase%candidate%water%liquid
''')
 s=once(s,'\ncontains\n','\ncontains\n'+CANOPY_API)
 p.write_text(s,newline='\n')
def patch_condensate(path):
 p=Path(path);s=p.read_text()
 line=' public::observe_b2_condensate_enthalpy_prepared,decode_b2_condensate_coordinate_prepared\n'
 s=once(s,line,COORDINATE_TYPE+line+' public::probe_b2_condensate_coordinate\n')
 header=' subroutine decode_b2_condensate_coordinate_impl(p,coordinate,t,chi,hc,status,material_context)\n'
 s=once(s,header,header[:-2]+',numerical_probe)\n  type(b2_condensate_coordinate_probe_t),optional,intent(out)::numerical_probe\n')
 start=s.index(' subroutine decode_b2_condensate_coordinate_impl(');end=s.index('\n end subroutine',start)
 part=s[start:end]
 part=once(part,'  type(pure_water31_result_t)::native\n',
  '  type(pure_water31_result_t)::native\n  type(pure_water31_probe_t)::water_probe\n')
 part=once(part,'  t=0;chi=0;hc=0;status=1\n',
  '  t=0;chi=0;hc=0;status=1\n  if(present(numerical_probe))numerical_probe=b2_condensate_coordinate_probe_t()\n')
 old='''  call trial_pure_water31(p%phase,reference,coordinate*PW31_LIQUID_CP,.true.,native)
  if(.not.native%candidate_available)return
'''
 part=once(part,old,'''  if(present(numerical_probe))then
   if(.not.present(material_context))return
   if(.not.valid_b2_pool_material_context(p,material_context))return
   call probe_pure_water31(p%phase,reference,coordinate*PW31_LIQUID_CP,.true.,water_probe)
   if(.not.water_probe%numerical_available)return
   native%candidate=water_probe%candidate
  else
'''+old+'  endif\n')
 part+='''
  if(present(numerical_probe).and.status==0)then
   numerical_probe%temperature_c=t;numerical_probe%ice_fraction=chi;numerical_probe%specific_j_kg=hc
   numerical_probe%status=B2_COORDINATE_NUMERICAL_CANDIDATE;numerical_probe%numerical_available=.true.
  endif'''
 s=s[:start]+part+s[end:]
 s=once(s,'\ncontains\n','\ncontains\n'+COORDINATE_API)
 p.write_text(s,newline='\n')
WATER_TYPE=''' integer,parameter,public::PW31_NUMERICAL_CANDIDATE=3190
 type,public::pure_water31_probe_t
  integer::status=PW31_PROPERTIES
  logical::numerical_available=.false.
  type(pure_water31_state_t)::candidate
 end type
'''
WATER_API=''' subroutine probe_pure_water31(properties,prior,heat,heat_known,probe)
  type(pure_water31_properties_t),intent(in)::properties
  type(pure_water31_state_t),intent(in)::prior
  real(real64),intent(in)::heat
  logical,intent(in)::heat_known
  type(pure_water31_probe_t),intent(out)::probe
  type(pure_water31_result_t)::stage
  probe=pure_water31_probe_t()
  call calculate_native_water31_candidate(properties,prior,heat,heat_known,stage,probe%candidate)
  probe%status=stage%status
  if(stage%status/=PW31_CALORIC)return
  probe%status=PW31_NUMERICAL_CANDIDATE;probe%numerical_available=.true.
 end subroutine
'''
POOL_TYPE=''' integer,parameter,public::B2_POOL_NUMERICAL_CANDIDATE=90
 type,public::b2_phase_pool_probe_t
  integer::status=B2_POOL_INPUT,native_status=0
  logical::numerical_available=.false.,empty_endpoint=.false.
  type(b2_phase_pool_state_t)::candidate
  real(real64)::runoff=0,infiltration=0,pond_liquid=0,swe=0,resistance_m2_k_w=0
  real(real64)::liquid_specific_j_kg=0,vapor_specific_j_kg=0,ice_vapor_export=0
 end type
'''
POOL_API=''' subroutine probe_b2_surface_phase_pool(p,s,f,material_context,probe)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_phase_pool_state_t),intent(in)::s
  type(b2_phase_pool_forcing_t),intent(in)::f
  type(b2_pool_material_context_t),intent(in)::material_context
  type(b2_phase_pool_probe_t),intent(out)::probe
  type(b2_phase_pool_result_t)::stage
  call trial_b2_surface_phase_pool_impl(p,s,f,stage,material_context,probe)
  if(.not.probe%numerical_available)then
   probe%status=stage%status;probe%native_status=stage%native_status
  endif
 end subroutine
 subroutine pack_numerical_pool_candidate(stage,probe)
  type(b2_phase_pool_result_t),intent(in)::stage
  type(b2_phase_pool_probe_t),intent(out)::probe
  probe=b2_phase_pool_probe_t()
  probe%candidate=stage%candidate;probe%native_status=stage%native_status
  probe%empty_endpoint=stage%empty_endpoint
  probe%runoff=stage%runoff;probe%infiltration=stage%infiltration
  probe%pond_liquid=stage%pond_liquid;probe%swe=stage%swe
  probe%resistance_m2_k_w=stage%resistance_m2_k_w
  probe%liquid_specific_j_kg=stage%liquid_specific_j_kg
  probe%vapor_specific_j_kg=stage%vapor_specific_j_kg
  probe%ice_vapor_export=stage%ice_vapor_export
  probe%status=B2_POOL_NUMERICAL_CANDIDATE;probe%numerical_available=.true.
 end subroutine
'''
CANOPY_TYPE=''' integer,parameter,public::B2_CANOPY_NUMERICAL_CANDIDATE=190
 type,public::b2_phase_canopy_probe_t
  integer::status=1
  logical::numerical_available=.false.
  type(b2_canopy_interval_result_t)::allocation
  type(b2_phase_pool_probe_t)::phase
  real(real64)::liquid_throughfall=0,ice_throughfall=0,snow_ice_throughfall=0
 end type
'''
CANOPY_API=''' subroutine probe_b2_phase_canopy(parameters,base,capacity,rain,snow,rain_c,snow_c,vapor_donor_c,demand,heat, &
  material_context,probe,dry_demand,dry_liquid,dry_ice,dry_c)
  type(b2_phase_pool_parameters_t),intent(in)::parameters
  type(b2_phase_pool_state_t),intent(in)::base
  real(real64),intent(in)::capacity,rain,snow,rain_c,snow_c,vapor_donor_c,demand,heat
  type(b2_pool_material_context_t),intent(in)::material_context
  type(b2_phase_canopy_probe_t),intent(out)::probe
  real(real64),optional,intent(in)::dry_demand,dry_liquid,dry_ice,dry_c
  type(b2_phase_canopy_result_t)::stage
  call trial_b2_phase_canopy_impl(parameters,base,capacity,rain,snow,rain_c,snow_c,vapor_donor_c,demand,heat, &
   stage,dry_demand,dry_liquid,dry_ice,dry_c,material_context,probe)
  if(.not.probe%numerical_available)probe%status=stage%status
 end subroutine
'''
COORDINATE_TYPE=''' integer,parameter,public::B2_COORDINATE_NUMERICAL_CANDIDATE=290
 type,public::b2_condensate_coordinate_probe_t
  integer::status=1
  logical::numerical_available=.false.
  real(real64)::temperature_c=0,ice_fraction=0,specific_j_kg=0
 end type
'''
COORDINATE_API=''' subroutine probe_b2_condensate_coordinate(p,material_context,coordinate,probe)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_pool_material_context_t),intent(in)::material_context
  real(real64),intent(in)::coordinate
  type(b2_condensate_coordinate_probe_t),intent(out)::probe
  real(real64)::t,chi,hc
  integer::status
  call decode_b2_condensate_coordinate_impl(p,coordinate,t,chi,hc,status,material_context,probe)
  if(.not.probe%numerical_available)probe%status=status
 end subroutine
'''
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('water',type=Path);p.add_argument('pool',type=Path);p.add_argument('--canopy',type=Path);a=p.parse_args();patch_water(a.water);patch_pool(a.pool)
 if a.canopy:patch_canopy(a.canopy)
