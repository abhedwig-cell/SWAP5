"""Prepared native MATERIAL observer on owned frozen sources, not trajectory admission.

Factory performs the original full E13 evaluation once. Only immutable material
properties are retained. Native pool/bounds use the handle while their initialized
request remains untouched; final variable E13 and PW31 evaluations are unchanged.
"""
from pathlib import Path
import argparse
def once(s,old,new):
 if s.count(old)!=1:raise ValueError(('caloric observer anchor',old[:100],s.count(old)))
 return s.replace(old,new,1)
def patch_energy(path):
 p=Path(path);s=p.read_text()
 s=once(s,'  public :: evaluate_phase_energy13\n',TYPE+'  public :: evaluate_phase_energy13\n')
 s=once(s,'  subroutine observe_specific_enthalpy_phase_energy13(r,index,temperature,temperature_known,enthalpy,status)\n',
  API+'  subroutine observe_specific_enthalpy_phase_energy13(r,index,temperature,temperature_known,enthalpy,status)\n')
 old='    value=real(r%href(index),real128)+real(r%cp(index),real128)*(real(temperature,real128)-real(r%tref,real128))\n'
 s=once(s,old,'    value=native_material_enthalpy(r%href(index),r%cp(index),temperature,r%tref)\n')
 p.write_text(s,newline='\n')
def patch_pool(path):
 p=Path(path);s=p.read_text()
 s=once(s,'  type(phase_energy13_request_t)::r\n',
  '  type(phase_energy13_request_t)::r\n  type(phase_energy13_material_observer_t)::material_observer\n')
 s=once(s,'  call initialize_b2_pool_caloric(r,p)\n  call evaluate_phase_energy13(r,o%ledger)\n',
  '  call initialize_b2_pool_caloric(r,p)\n  call prepare_phase_energy13_material_observer(r,material_observer,st,o%ledger)\n')
 s=once(s,'   call observe_specific_enthalpy_phase_energy13(r,phase,temperature,.true.,value,status)\n',
  '   call observe_prepared_specific_enthalpy_phase_energy13(material_observer,phase,temperature,.true.,value,status)\n')
 p.write_text(s,newline='\n')
def patch_bounds(path):
 p=Path(path);s=p.read_text()
 s=once(s,'  type(phase_energy13_request_t)::r\n',
  '  type(phase_energy13_request_t)::r\n  type(phase_energy13_material_observer_t)::material_observer\n')
 s=once(s,'  call evaluate_phase_energy13(r,ledger)\n',
  '  call prepare_phase_energy13_material_observer(r,material_observer,status,ledger)\n')
 s=once(s,'   call observe_specific_enthalpy_phase_energy13(r,phase,t,.true.,value,status)\n',
  '   call observe_prepared_specific_enthalpy_phase_energy13(material_observer,phase,t,.true.,value,status)\n')
 p.write_text(s,newline='\n')
def patch_condensate(path):
 p=Path(path);s=p.read_text()
 start=s.index(' subroutine observe_b2_condensate_enthalpy(');end=s.index('\n end subroutine',start)
 part=s[start:end]
 part=once(part,'  type(phase_energy13_result_t)::ledger\n',
  '  type(phase_energy13_result_t)::ledger\n  type(phase_energy13_material_observer_t)::material_observer\n')
 part=once(part,'  call evaluate_phase_energy13(q,ledger)\n',
  '  call prepare_phase_energy13_material_observer(q,material_observer,st,ledger)\n')
 for phase,result in [(1,'hl128'),(3,'hi128'),(2,'hv128')]:
  part=once(part,f'  call observe_specific_enthalpy_phase_energy13(q,{phase},t,.true.,{result},st)\n',
   f'  call observe_prepared_specific_enthalpy_phase_energy13(material_observer,{phase},t,.true.,{result},st)\n')
 s=s[:start]+part+s[end:];p.write_text(s,newline='\n')
TYPE='''  type,public::phase_energy13_material_observer_t
    private
    logical::ready=.false.
    integer,allocatable::phase(:)
    real(real64),allocatable::cp(:),href(:)
    real(real64)::tref=0,tmin=0,tmax=0
  end type
  public::prepare_phase_energy13_material_observer,observe_prepared_specific_enthalpy_phase_energy13
'''
API='''  subroutine prepare_phase_energy13_material_observer(r,observer,status,ledger)
    type(phase_energy13_request_t),intent(in)::r
    type(phase_energy13_material_observer_t),intent(out)::observer
    integer,intent(out)::status
    type(phase_energy13_result_t),optional,intent(out)::ledger
    type(phase_energy13_result_t)::actual
    observer=phase_energy13_material_observer_t()
    call evaluate_phase_energy13(r,actual)
    status=actual%status
    if(present(ledger))ledger=actual
    if(.not.actual%admissible)return
    observer%phase=r%phase;observer%cp=r%cp;observer%href=r%href
    observer%tref=r%tref;observer%tmin=r%tmin;observer%tmax=r%tmax
    observer%ready=.true.;status=PE_OK
  end subroutine
  subroutine observe_prepared_specific_enthalpy_phase_energy13(observer,index,temperature,temperature_known,enthalpy,status)
    type(phase_energy13_material_observer_t),intent(in)::observer
    integer,intent(in)::index
    real(real64),intent(in)::temperature
    logical,intent(in)::temperature_known
    real(real128),intent(out)::enthalpy
    integer,intent(out)::status
    real(real128)::value
    enthalpy=0;status=PE_INPUT
    if(.not.observer%ready)return
    if(index<1.or.index>size(observer%phase).or..not.temperature_known)return
    if(.not.ieee_is_finite(temperature))return
    if(temperature<observer%tmin.or.temperature>observer%tmax)return
    value=native_material_enthalpy(observer%href(index),observer%cp(index),temperature,observer%tref)
    status=PE_NUMERIC
    if(.not.ieee_is_finite(value))return
    enthalpy=value;status=PE_OK
  end subroutine
  real(real128) function native_material_enthalpy(href,cp,temperature,tref)result(value)
    real(real64),intent(in)::href,cp,temperature,tref
    value=real(href,real128)+real(cp,real128)*(real(temperature,real128)-real(tref,real128))
  end function
'''
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('energy',type=Path);p.add_argument('pool',type=Path);p.add_argument('bounds',type=Path);p.add_argument('--condensate',type=Path);a=p.parse_args()
 patch_energy(a.energy);patch_pool(a.pool);patch_bounds(a.bounds)
 if a.condensate:patch_condensate(a.condensate)
