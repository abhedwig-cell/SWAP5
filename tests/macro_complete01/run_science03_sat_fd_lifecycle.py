"""Adversarial constitutive increment and actual public reconfiguration reset."""
import json,sys
from pathlib import Path
import run_science03_sat_fd_private as base
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'sat-fd-lifecycle';RAW.mkdir(exist_ok=True)
original=base.provider_source

def source():
    x=original()
    a=x.index('  subroutine pooled_coupling(');z=x.index('  end subroutine',a);head,body,tail=x[:a],x[a:z],x[z:]
    body=body.replace('    use mod_b110_root_sink_provider', '    use science03_sat_fd_increment_adversary,only:increment_adversary_t\n    use mod_b110_root_sink_provider',1)
    marker='    type(pooled_material_provider_t)::probe'
    body=body.replace(marker,marker+'''\n    type(increment_adversary_t),target::wrong_increment
    type(pooled_material_workspace_t),target::reset_work
    type(macropore_continuation_state_t)::lifecycle_origin
    real(real64),allocatable::test_left(:,:),test_right(:,:),test_diagonal(:)
    real(real64)::test_derivative(2)
    logical::configured,reset_active,reset_available''')
    marker="        case('negative-history');probe%accepted%material_history%revision=probe%accepted%material_history%revision+1"
    body=body.replace(marker,marker+'''
        case('negative-increment')
          wrong_increment%base=>self%request%evaluation%constitutive
          wrong_increment%anchor=self%work%last_head(2)
          probe%request%evaluation%constitutive=>wrong_increment
        case('negative-reconfigure');probe%saturated_nodes(2)=.false.
''')
    x=head+body+tail
    marker='    if(ok)then\n      trial=request;trial%physical%macropore_active=.true.;trial%evaluation%macropore=>provider'
    assert x.count(marker)==1
    x=x.replace(marker,'    if(ok)then\n      call actual_lifecycle_control(provider)\n      trial=request;trial%physical%macropore_active=.true.;trial%evaluation%macropore=>provider')
    helper="""
  subroutine actual_lifecycle_control(self)
    class(pooled_material_provider_t),intent(in)::self
    type(pooled_material_provider_t)::probe
    type(pooled_material_workspace_t),target::scratch
    type(macropore_continuation_state_t)::origin
    real(real64)::flux(2),derivative(2)
    real(real64),allocatable::left(:,:),right(:,:),restore(:)
    logical::active,available,configured,had_candidate
    character(32)::mode
    call get_environment_variable('SWAP5_SAT_FD_MODE',mode)
    if(trim(mode)/='negative-reconfigure')return
    call self%evaluate_rate(self%request%base_state%pressure_head,self%request%base_state%water_content,flux,active)
    had_candidate=self%work%has_candidate
    if(.not.active.or..not.had_candidate)then
      call fail(self,3,'lifecycle-prior-source');return
    endif
    origin=self%work%candidate;probe=self
    call probe%configure(self%accepted,self%geometry,self%config,self%request,self%inflow,self%shape, &
      self%parallel,self%flux_nodes,self%flux_weights,scratch,configured, &
      self%work%limit-self%work%work_used,self%saturated)
    call probe%evaluate_storage_coupling(self%request%base_state%pressure_head,self%request%base_state%water_content, &
      self%request%base_state%capacity,derivative,active,left,right,restore,available)
    write(0,*)'SAT_FD_ACTUAL_RECONFIGURE ',had_candidate,configured,active,available,scratch%has_candidate, &
      scratch%failed,origin%same_values(self%work%candidate),scratch%work_used
    if(.not.charge(self,scratch%work_used+1))return
    if(.not.configured.or.active.or.available.or.scratch%has_candidate.or..not.scratch%failed.or. &
       .not.origin%same_values(self%work%candidate))call fail(self,3,'actual-reconfigure-control')
  end subroutine
"""
    # The physical state stores theta/head; capacity is a disposable call argument
    # and is never read after the missing-fresh-candidate guard.
    helper=helper.replace('self%request%base_state%capacity','0*self%request%base_state%water_content')
    x=x.replace('end module mod_macropore_pooled_material_provider',helper+'\nend module mod_macropore_pooled_material_provider')

    marker='    if(any(base_increment/=perturbed_increment))return'
    assert x.count(marker)==1
    x=x.replace(marker,"    if(any(base_increment/=perturbed_increment))then\n      write(0,*)'SAT_FD_STORAGE_INCREMENT_REJECT ',base_increment,perturbed_increment\n      return\n    endif")
    return x

def prepare(worker,entries):
    e=entries[-1];flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    src=REPO/'tests/macro_complete01/science03_sat_fd_increment_adversary.f90';obj=worker/'increment_adversary.o'
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    return [dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr)]

if __name__=='__main__':
    base.RAW=RAW;base.provider_source=source
    base.run(sys.argv[1],modes=('negative-increment','negative-reconfigure'),prepare=prepare)
