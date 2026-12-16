"""One ORIGINAL full-E13 admission per immutable ledger observer.

Frozen-copy only; follows caloric_observer_patch. The material-only factory
and public observer validation/gate order are not changed.
"""
from pathlib import Path
import argparse

def once(s,old,new):
 if s.count(old)!=1:raise ValueError(('full ledger observer anchor',old[:110],s.count(old)))
 return s.replace(old,new,1)

def owned(path):
 p=Path(path)
 if p.is_symlink() or p.is_junction() or p.stat().st_nlink!=1:raise ValueError('ordinary owned source copy required')
 if any((a/'.git').exists() for a in p.resolve().parents):raise ValueError('Git native source must not be patched')
 return p

def patch_energy(path):
 p=owned(path);s=p.read_text()
 s=once(s,'  public :: evaluate_phase_energy13\n',TYPE+'  public :: evaluate_phase_energy13\n')
 # Factor exactly the native IEEE128 expression, including conversion order.
 old='''    value=real(href,real128)+real(cp,real128)*(real(temperature,real128)-real(tref,real128))
'''
 s=once(s,old,'''    value=native_caloric_enthalpy(href,cp,real(temperature,real128),tref)
''')
 old='''      value=real(r%href(phase),real128)+real(r%cp(phase),real128)* &
        (real(temp,real128)-real(r%tref,real128))
'''
 s=once(s,old,'''      value=native_caloric_enthalpy(r%href(phase),r%cp(phase),real(temp,real128),r%tref)
''')
 # Preserve the public FULL evaluation and readiness gate verbatim. Move only
 # its existing exterior arithmetic into a shared private native assembly.
 start=s.index('  subroutine observe_exterior_phase_energy13(')
 finish=s.index('\n  end subroutine',start)+len('\n  end subroutine')
 block=s[start:finish];at=block.index('    n=size(r%t0)\n')
 assembly=block[at:block.index('\n  end subroutine')]
 old='''      value=real(r%href(i),real128)+real(r%cp(i),real128)*(t-real(r%tref,real128))
'''
 assembly=once(assembly,old,'''      value=native_caloric_enthalpy(r%href(i),r%cp(i),t,r%tref)
''')
 public=block[:at]+'''    call native_exterior_energy(r,exterior,status)
  end subroutine'''
 helper='''
  subroutine native_exterior_energy(r,exterior,status)
    type(phase_energy13_request_t),intent(in)::r
    real(real128),intent(out)::exterior
    integer,intent(out)::status
    real(real128)::value,t
    integer::i,j,n
    exterior=0
'''+assembly+'''
  end subroutine
'''
 s=s[:start]+public+helper+s[finish:]
 s=once(s,'  subroutine observe_specific_enthalpy_phase_energy13(',API+'  subroutine observe_specific_enthalpy_phase_energy13(')
 p.write_text(s,newline='\n')

def patch_comparator(path):
 p=owned(path);s=p.read_text()
 s=once(s,'  type(b2_phase_canopy_result_t)::v\n','  type(b2_phase_canopy_result_t)::v\n  type(phase_energy13_full_observer_t)::observer\n')
 s=once(s,'   if(.not.v%produced)return\n','''   if(.not.v%produced)return
   ! Actual variable ledger, fully admitted once; never a material-only handle.
   call prepare_phase_energy13_full_observer(v%phase%caloric,observer,st)
   if(st/=PE_OK)return
''')
 old='call observe_specific_enthalpy_phase_energy13(v%phase%caloric,'
 if s.count(old)!=3:raise ValueError('three original enthalpy observer sites required')
 s=s.replace(old,'call observe_full_specific_enthalpy_phase_energy13(observer,')
 s=once(s,'call observe_exterior_phase_energy13(v%phase%caloric,out%energy_j_m2(9,j),st)',
  'call observe_full_exterior_phase_energy13(observer,out%energy_j_m2(9,j),st)')
 p.write_text(s,newline='\n')

TYPE='''  type,public::phase_energy13_full_observer_t
    private
    logical::ready=.false.
    type(phase_energy13_request_t)::snapshot
  end type
  public::prepare_phase_energy13_full_observer,observe_full_specific_enthalpy_phase_energy13
  public::observe_full_exterior_phase_energy13
'''
API='''  subroutine prepare_phase_energy13_full_observer(r,observer,status,ledger)
    type(phase_energy13_request_t),intent(in)::r
    type(phase_energy13_full_observer_t),intent(out)::observer
    integer,intent(out)::status
    type(phase_energy13_result_t),optional,intent(out)::ledger
    type(phase_energy13_result_t)::actual
    observer=phase_energy13_full_observer_t()
    call evaluate_phase_energy13(r,actual)
    status=actual%status
    if(present(ledger))ledger=actual
    if(.not.actual%admissible)return
    ! Intrinsic assignment DEEP COPIES every allocatable actual ledger field.
    observer%snapshot=r;observer%ready=.true.;status=PE_OK
  end subroutine
  subroutine observe_full_specific_enthalpy_phase_energy13(observer,index,temperature,temperature_known,enthalpy,status)
    type(phase_energy13_full_observer_t),intent(in)::observer
    integer,intent(in)::index
    real(real64),intent(in)::temperature
    logical,intent(in)::temperature_known
    real(real128),intent(out)::enthalpy
    integer,intent(out)::status
    real(real128)::value
    enthalpy=0;status=PE_INPUT
    if(.not.observer%ready)return
    if(index<1.or.index>size(observer%snapshot%phase).or..not.temperature_known)return
    if(.not.ieee_is_finite(temperature))return
    if(temperature<observer%snapshot%tmin.or.temperature>observer%snapshot%tmax)return
    value=native_material_enthalpy(observer%snapshot%href(index),observer%snapshot%cp(index), &
      temperature,observer%snapshot%tref)
    status=PE_NUMERIC
    if(.not.ieee_is_finite(value))return
    enthalpy=value;status=PE_OK
  end subroutine
  subroutine observe_full_exterior_phase_energy13(observer,exterior,status)
    type(phase_energy13_full_observer_t),intent(in)::observer
    real(real128),intent(out)::exterior
    integer,intent(out)::status
    exterior=0;status=PE_INPUT
    if(.not.observer%ready)return
    call native_exterior_energy(observer%snapshot,exterior,status)
  end subroutine
  real(real128) function native_caloric_enthalpy(href,cp,temperature,tref)result(value)
    real(real64),intent(in)::href,cp,tref
    real(real128),intent(in)::temperature
    value=real(href,real128)+real(cp,real128)*(temperature-real(tref,real128))
  end function
'''

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('energy',type=Path);p.add_argument('comparator',type=Path);a=p.parse_args()
 patch_energy(a.energy);patch_comparator(a.comparator)
