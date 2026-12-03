"""Read-only cost decomposition of the same private young-box refusal."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_arrival15_young_box as driver
base_source=driver.source

def source():
    x=base_source()
    for call,label in (
        ('    call complete_material_age_cache(local%prefix,report,limit)','CACHE_COMPLETE'),
        ('    call prepare_birth_reference_plan(local,report,limit)','BIRTH_REFERENCE_PLAN'),
        ('    call prepare_birth_derivative_plan(local,report,limit)','BIRTH_DERIVATIVE_PLAN')):
        assert x.count(call) in (1,2)
        x=x.replace(call,"    write(*,*)'ARRIVAL15_WORK_"+label+"_BEFORE ',report%work_used\n"+call+"\n    write(*,*)'ARRIVAL15_WORK_"+label+"_AFTER ',report%valid,report%work_used")
    marker='    if(.not.report%valid)return\n    local%origin=accepted;';assert x.count(marker)==1
    x=x.replace(marker,"    write(*,*)'ARRIVAL15_WORK_PREFIX_BUILT ',report%valid,report%work_used\n"+marker)
    marker="      result%stage='grown-prefix-clock'";assert x.count(marker)==1
    x=x.replace(marker,marker+"\n      write(*,*)'ARRIVAL15_WORK_SOURCE ',end_day,dt,new_wet,policy_kind,limit")
    marker="      initial_phi=A*Tnow**alpha/(2*sqrt(age))";assert x.count(marker)==1
    x=x.replace(marker,"      write(*,*)'ARRIVAL15_WORK_CLOCK ',end_day,dt,new_wet,oldwet,A,alpha,Dcoef,speed,mean_lower,pending_clock_upper,uniform_mean_error\n"+marker)
    marker='              call strict_past_darcy_bound(idx,dominated,domination_ratio)';assert x.count(marker)==1
    x=x.replace(marker,marker+"\n              write(*,*)'ARRIVAL15_WORK_PAST ',idx,dominated,domination_ratio,result%work_used")
    return x

if __name__=='__main__':
    driver.RAW=PREVIOUS.parent/'arrival15-work-diagnostic';driver.RAW.mkdir(exist_ok=True)
    driver.source=source;driver.run(sys.argv[1])
