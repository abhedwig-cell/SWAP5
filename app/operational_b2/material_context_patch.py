"""Reuse immutable native material preparation on OWNED frozen copies only.

Apply after caloric_observer_patch. Existing public signatures remain intact;
additive prepared entries and original entries share ONE private native body.
No phase candidate, variable stream or physical ledger is cached.
"""
from pathlib import Path
import argparse,re
def once(s,old,new):
 if s.count(old)!=1:raise ValueError(('material context anchor',old[:110],s.count(old)))
 return s.replace(old,new,1)
def common(s,name):
 """Keep old ABI, add prepared entry, retain one literal implementation body."""
 match=re.search(r'^ subroutine '+name+r'\((.*?)\)\n',s,re.M|re.S)
 if not match:raise ValueError(name)
 args=[v.strip() for v in match.group(1).replace('&','').replace('\n','').split(',')]
 end=s.index('\n end subroutine',match.end())+len('\n end subroutine')
 body=s[match.end():end]
 decl='\n'.join(line for line in body.split('\n contains\n',1)[0].splitlines() if 'intent(' in line.lower())+'\n'
 if '&' in decl:raise ValueError(('continued declaration',name))
 added='  type(b2_pool_material_context_t),intent(in)::material_context\n'
 wrappers=(' subroutine '+name+'('+','.join(args)+')\n'+decl+
  '  call '+name+'_impl('+','.join(args)+')\n end subroutine\n'+
  ' subroutine '+name+'_prepared('+','.join(args)+',material_context)\n'+decl+added+
  '  call '+name+'_impl('+','.join(args)+',material_context)\n end subroutine\n')
 implementation=' subroutine '+name+'_impl('+','.join(args)+',material_context)\n'+body
 first=implementation.index('\n')+1
 implementation=implementation[:first]+'  type(b2_pool_material_context_t),optional,intent(in)::material_context\n'+implementation[first:]
 return s[:match.start()]+wrappers+implementation+s[end:]
def patch_pool(path):
 p=Path(path);s=p.read_text()
 s=once(s,' use iso_fortran_env,only:real64,real128\n',' use iso_fortran_env,only:real64,real128,int64\n')
 s=once(s,' public::trial_b2_surface_phase_pool,initialize_b2_pool_caloric,remaining_b2_pool_mass\n',
  CONTEXT+' public::trial_b2_surface_phase_pool,trial_b2_surface_phase_pool_prepared,initialize_b2_pool_caloric,remaining_b2_pool_mass\n')
 s=common(s,'trial_b2_surface_phase_pool')
 s=once(s,'  call initialize_b2_pool_caloric(r,p)\n  call prepare_phase_energy13_material_observer(r,material_observer,st,o%ledger)\n',
 '''  if(present(material_context))then
   if(.not.valid_b2_pool_material_context(p,material_context))return
   r=material_context%caloric;o%ledger=material_context%initial_ledger
  else
   call initialize_b2_pool_caloric(r,p)
   call prepare_phase_energy13_material_observer(r,material_observer,st,o%ledger)
  endif
''')
 old='   call observe_prepared_specific_enthalpy_phase_energy13(material_observer,phase,temperature,.true.,value,status)\n'
 s=once(s,old,'''   if(present(material_context))then
    call observe_b2_pool_material(material_context,phase,temperature,.true.,value,status)
   else
'''+old+'   endif\n')
 s=once(s,'\ncontains\n','\ncontains\n'+CONTEXT_API)
 p.write_text(s,newline='\n')
def patch_bounds(path):
 p=Path(path);s=p.read_text()
 s=once(s,' public::bound_b2_phase_trial_heat\n',' public::bound_b2_phase_trial_heat,bound_b2_phase_trial_heat_prepared\n')
 s=common(s,'bound_b2_phase_trial_heat')
 s=once(s,'  call initialize_b2_pool_caloric(r,p)\n  call prepare_phase_energy13_material_observer(r,material_observer,status,ledger)\n  if(.not.ledger%admissible)return\n',
 '''  if(present(material_context))then
   if(.not.valid_b2_pool_material_context(p,material_context))return
  else
   call initialize_b2_pool_caloric(r,p)
   call prepare_phase_energy13_material_observer(r,material_observer,status,ledger)
   if(.not.ledger%admissible)return
  endif
''')
 old='   call observe_prepared_specific_enthalpy_phase_energy13(material_observer,phase,t,.true.,value,status)\n'
 s=once(s,old,'''   if(present(material_context))then
    call observe_b2_pool_material(material_context,phase,t,.true.,value,status)
   else
'''+old+'   endif\n')
 p.write_text(s,newline='\n')
def patch_coordinate(path):
 p=Path(path);s=p.read_text()
 s=once(s,' public::seed_b2_phase_coordinate,materialize_b2_phase_coordinate,advance_b2_phase_coordinate\n',
  ' public::seed_b2_phase_coordinate,materialize_b2_phase_coordinate,materialize_b2_phase_coordinate_prepared,advance_b2_phase_coordinate\n')
 s=common(s,'materialize_b2_phase_coordinate')
 s=once(s,'  heat=0\n','  heat=0;available=.false.\n  if(present(material_context))then\n   if(.not.valid_b2_pool_material_context(p,material_context))return\n  endif\n')
 for args in ['p,s,f,lo,hi,available,c%temperature,heat','p,s,f,lo,hi,available,0d0,heat,c%ice_fraction']:
  line='   call bound_b2_phase_trial_heat('+args+')\n'
  s=once(s,line,'   if(present(material_context))then\n    call bound_b2_phase_trial_heat_prepared('+args+',material_context=material_context)\n   else\n'+line+'   endif\n')
 p.write_text(s,newline='\n')
def patch_canopy(path):
 p=Path(path);s=p.read_text()
 s=once(s,' public::trial_b2_phase_canopy\n',' public::trial_b2_phase_canopy,trial_b2_phase_canopy_prepared\n')
 s=common(s,'trial_b2_phase_canopy')
 s=once(s,'  out=b2_phase_canopy_result_t()\n','  out=b2_phase_canopy_result_t()\n  if(present(material_context))then\n   if(.not.valid_b2_pool_material_context(parameters,material_context))return\n  endif\n')
 old='   call trial_b2_surface_phase_pool(p,base,f,out%phase)\n'
 s=once(s,old,'''   if(present(material_context))then
    call trial_b2_surface_phase_pool_prepared(p,base,f,out%phase,material_context)
   else
'''+old+'   endif\n')
 p.write_text(s,newline='\n')
def patch_condensate(path):
 """Add explicit prepared coordinate/property APIs; old full APIs unchanged."""
 p=Path(path);s=p.read_text()
 line=' public::trial_b2_air_condensate_export,observe_b2_condensate_enthalpy,decode_b2_condensate_coordinate\n'
 s=once(s,line,line+' public::observe_b2_condensate_enthalpy_prepared,decode_b2_condensate_coordinate_prepared\n')
 s=common(s,'observe_b2_condensate_enthalpy')
 s=common(s,'decode_b2_condensate_coordinate')
 old='  call initialize_b2_pool_caloric(q,p)\n  call prepare_phase_energy13_material_observer(q,material_observer,st,ledger)\n  if(.not.ledger%admissible)return\n'
 s=once(s,old,'''  if(present(material_context))then
   if(.not.valid_b2_pool_material_context(p,material_context))return
  else
'''+old+'  endif\n')
 for phase,result in [(1,'hl128'),(3,'hi128'),(2,'hv128')]:
  line=f'  call observe_prepared_specific_enthalpy_phase_energy13(material_observer,{phase},t,.true.,{result},st)\n'
  s=once(s,line,'  if(present(material_context))then\n'+
   f'   call observe_b2_pool_material(material_context,{phase},t,.true.,{result},st)\n  else\n'+line+'  endif\n')
 old='  call observe_b2_condensate_enthalpy(p,t,chi,hc,hv,status)\n'
 s=once(s,old,'''  if(present(material_context))then
   call observe_b2_condensate_enthalpy_prepared(p,t,chi,hc,hv,status,material_context)
  else
'''+old+'  endif\n')
 p.write_text(s,newline='\n')
def patch_wet(path):
 p=Path(path);s=p.read_text()
 s=once(s,'  type(b2_phase_pool_parameters_t)::p\n','  type(b2_phase_pool_parameters_t)::p\n  type(b2_pool_material_context_t)::material\n')
 s=once(s,'  context%p=p;context%base=base;context%capacity=capacity;context%caught=caught\n',
  '  context%p=p;context%base=base;context%capacity=capacity;context%caught=caught\n  call prepare_b2_pool_material_context(p,context%material,status)\n  if(status/=0)return\n')
 s=once(s,'  call materialize_b2_phase_coordinate(context%p,context%base,forcing,phase_coordinate,out%heat_j_m2,available)\n',
  '  call materialize_b2_phase_coordinate_prepared(context%p,context%base,forcing,phase_coordinate,out%heat_j_m2,available,context%material)\n')
 s=once(s,'  call trial_b2_phase_canopy(context%p,context%base,context%capacity,forcing%rain,forcing%snow, &\n',
  '  call trial_b2_phase_canopy_prepared(context%p,context%base,context%capacity,forcing%rain,forcing%snow, &\n')
 s=once(s,'   dry_liquid,dry_ice,dry_c)\n','   dry_liquid,dry_ice,dry_c,material_context=context%material)\n')
 p.write_text(s,newline='\n')
def patch_ground(path):
 p=Path(path);s=p.read_text()
 s=once(s,'  type(b2_phase_pool_parameters_t)::p\n','  type(b2_phase_pool_parameters_t)::p\n  type(b2_pool_material_context_t)::material\n')
 s=once(s,'  context%soil_donor_c=soil_donor_c;context%boesten_parameters=boesten_parameters;context%boesten_state=boesten_state\n',
  '  context%soil_donor_c=soil_donor_c;context%boesten_parameters=boesten_parameters;context%boesten_state=boesten_state\n  call prepare_b2_pool_material_context(context%p,context%material,status)\n  if(status/=0)return\n')
 for target in ['out%phase','phase']:
  old='call trial_b2_surface_phase_pool(context%p,context%base,'+('gf' if target=='out%phase' else 'forcing')+','+target+')'
  new=old.replace('trial_b2_surface_phase_pool(','trial_b2_surface_phase_pool_prepared(')[:-1]+',context%material)'
  if old not in s:raise ValueError(old)
  s=s.replace(old,new)
 old='call materialize_b2_phase_coordinate(context%p,context%base,gf,c,out%heat_j_m2,ok)'
 if s.count(old)!=2:raise ValueError(('ground materialize',s.count(old)))
 s=s.replace(old,'call materialize_b2_phase_coordinate_prepared(context%p,context%base,gf,c,out%heat_j_m2,ok,context%material)')
 p.write_text(s,newline='\n')
CONTEXT=''' type,public::b2_pool_material_context_t
  private
  logical::ready=.false.
  type(pure_water31_properties_t)::key
  type(phase_energy13_request_t)::caloric
  type(phase_energy13_result_t)::initial_ledger
  type(phase_energy13_material_observer_t)::observer
 end type
 public::prepare_b2_pool_material_context,valid_b2_pool_material_context,observe_b2_pool_material
'''
CONTEXT_API=''' subroutine prepare_b2_pool_material_context(p,context,status)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_pool_material_context_t),intent(out)::context
  integer,intent(out)::status
  context=b2_pool_material_context_t()
  call initialize_b2_pool_caloric(context%caloric,p)
  call prepare_phase_energy13_material_observer(context%caloric,context%observer,status,context%initial_ledger)
  if(status/=PE_OK)return
  context%key=p%phase;context%ready=.true.
 end subroutine
 logical function valid_b2_pool_material_context(p,context)result(valid)
  type(b2_phase_pool_parameters_t),intent(in)::p
  type(b2_pool_material_context_t),intent(in)::context
  valid=.false.
  if(.not.context%ready)return
  valid=(p%phase%available.eqv.context%key%available).and.p%phase%owner==context%key%owner.and. &
   all(transfer([p%phase%ice_cp,p%phase%tmin,p%phase%tmax],[0_int64],3)== &
       transfer([context%key%ice_cp,context%key%tmin,context%key%tmax],[0_int64],3))
 end function
 subroutine observe_b2_pool_material(context,index,temperature,known,value,status)
  type(b2_pool_material_context_t),intent(in)::context
  integer,intent(in)::index
  real(real64),intent(in)::temperature
  logical,intent(in)::known
  real(real128),intent(out)::value
  integer,intent(out)::status
  value=0;status=PE_INPUT
  if(.not.context%ready)return
  call observe_prepared_specific_enthalpy_phase_energy13(context%observer,index,temperature,known,value,status)
 end subroutine
'''
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('frozen',type=Path);a=p.parse_args()
 for function,name in [(patch_pool,'mod_b2_surface_phase_pool.f90'),(patch_bounds,'mod_b2_phase_trial_bounds.f90'),
   (patch_coordinate,'mod_b2_phase_coordinate.f90'),(patch_canopy,'mod_b2_phase_canopy.f90'),
   (patch_wet,'mod_operational_b2_wet_callback.f90'),(patch_ground,'mod_operational_b2_ground_callback.f90')]:function(a.frozen/name)
