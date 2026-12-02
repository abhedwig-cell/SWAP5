"""Literal own four-grown-frame prefix: uncached/planned chronological queries and guards."""
import json
import sys
from pathlib import Path
import run_science03_cold_material as cold
from run_science03 import command,sha

RAW=cold.PREVIOUS.parent/'birth-plan';RAW.mkdir(exist_ok=True)
PARENT=cold.PREVIOUS.parent/'retry-continue'
PROBE=Path(__file__).with_name('science03_birth_plan_probe.f90')
DECL='''  type(grown_arrival_context_t)::birth_plan,failed_plan,source_plan
  type(material_age_cache_build_t)::plan_report,failed_report,source_report
  type(macropore_history_reference_result_t)::literal,planned,late,again
  type(arrival_source_result_t)::literal_source,planned_source,bad_source
  type(macropore_history_reference_config_t)::wrong_ref
  real(real64)::times(4),query,point_day,point_wet
  integer::used,queries,limit_query,frame_number,point_number,plan_work
'''
MAIN='''
  call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'literal four-grown-frame own checkpoint')
  call get_state(cold_owner,after)
  time=after%macropore%material_history%accepted_day
  call require(time==1d0+3*2d0**(-19),'literal retry checkpoint time')
  call prepare_grown_arrival_context(after%macropore,ref,1,time+2d0**(-19),birth_plan,plan_report,20000)
  call require(plan_report%valid,'immutable chronological preparation')
  used=plan_report%work_used;plan_work=used;queries=0
  do frame_number=1,size(after%macropore%material_history%frames)
    associate(f=>after%macropore%material_history%frames(frame_number))
      if(f%node/=1.or.f%activation_epoch/=1)cycle
      times=[f%begin_day,f%begin_day+(f%end_day-f%begin_day)/2,nearest(f%end_day,-1d0),f%end_day]
      do point_number=1,4
        query=times(point_number)
        call evaluate_history_reference(after%macropore%material_history,ref,1,query,2d-15,literal,20000)
        call birth_plan%birth_reference(query,planned,20000-used)
        call require(literal%valid.and.planned%valid,'literal/planned chronological query valid')
        if(query>0)call require(literal%source_queries==planned%source_queries,'literal/planned source contribution count')
        call require(transfer(literal%reference,0_int64)==transfer(planned%reference,0_int64), &
          'literal/planned reference exact bits')
        call require(transfer(literal%error_allowance,0_int64)==transfer(planned%error_allowance,0_int64), &
          'literal/planned positive pair-sum error exact bits')
        used=used+planned%work_used;queries=queries+1
        write(*,'(A,2I8,3ES27.17,2I8)')'BIRTH_PLAN_QUERY ',frame_number,point_number,query, &
          planned%reference,planned%error_allowance,literal%work_used,planned%work_used
      enddo
    end associate
  enddo
  limit_query=planned%work_used-1
  call birth_plan%birth_reference(time,late,limit_query)
  call require(.not.late%valid.and.late%status==2.and.late%work_used==limit_query+1,'late query budget refusal')
  call birth_plan%birth_reference(time,again,20000)
  call require(again%valid.and.transfer(again%reference,0_int64)==transfer(planned%reference,0_int64), &
    'late query has no plan mutation; direct retry exact')
  call birth_plan%birth_reference(nearest(time,1d0),late,20000)
  call require(.not.late%valid,'past query future horizon refusal')
  point_day=1.0000072503568342d0;point_wet=.80012996680271820d0
  call prepare_grown_arrival_context(after%macropore,ref,1,point_day,source_plan,source_report,20000)
  call require(source_report%valid,'identical uncached/planned prefix horizon')
  call evaluate_grown_arrival_front_source(after%macropore,ref,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    literal_source,20000)
  call evaluate_grown_arrival_front_source(after%macropore,ref,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    planned_source,20000-source_report%work_used,source_plan)
  call require(literal_source%valid.and.planned_source%valid,'literal/planned grown source valid')
  write(*,'(A,6ES27.17)')'BIRTH_PLAN_SOURCE_COMPARE ',literal_source%rate,planned_source%rate, &
    literal_source%reference,planned_source%reference,literal_source%rate_error,planned_source%rate_error
  call require(transfer(literal_source%rate,0_int64)==transfer(planned_source%rate,0_int64).and. &
    transfer(literal_source%reference,0_int64)==transfer(planned_source%reference,0_int64), &
    'literal/planned grown source exact bits')
  call require(planned_source%rate_error>=0.and. &
    abs(planned_source%rate_error-literal_source%rate_error)<=1d-10*literal_source%rate_error.and. &
    (point_day-time)*planned_source%rate_error<=2d-15,'same propagated source uncertainty gate')
  write(*,'(A,3I8,3ES27.17)')'BIRTH_PLAN_SOURCE ',source_report%work_used,literal_source%work_used,planned_source%work_used, &
    planned_source%rate,planned_source%reference,planned_source%rate_error
  wrong_ref=ref;wrong_ref%theta_s(1)=nearest(ref%theta_s(1),1d0)
  call evaluate_grown_arrival_front_source(after%macropore,wrong_ref,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    bad_source,20000,birth_plan)
  call require(.not.bad_source%valid,'wrong exact config refuses plan')
  continued=after;continued%macropore%water_domain_cp(1,1)=nearest(after%macropore%water_domain_cp(1,1),1d0)
  call evaluate_grown_arrival_front_source(continued%macropore,ref,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    bad_source,20000,birth_plan)
  call require(.not.bad_source%valid,'wrong exact owner refuses plan')
  call evaluate_grown_arrival_front_source(after%macropore,ref,1,time+2d0**(-18),point_wet,1d0,1.5d0,xn,wn, &
    bad_source,20000,birth_plan)
  call require(.not.bad_source%valid,'wrong source horizon refuses plan')
  failed_plan=birth_plan
  call prepare_grown_arrival_context(after%macropore,ref,1,time+2d0**(-19),failed_plan,failed_report,plan_work-1)
  call require(.not.failed_report%valid,'genuine preparation late budget refusal')
  call failed_plan%birth_reference(time,late,20000)
  call require(.not.late%valid,'failed preparation invalidates prior plan')
  continued=after
  continued%macropore%volume_domain_cp(1,1)=nearest(after%macropore%volume_domain_cp(1,1),1d0)
  call prepare_grown_arrival_context(continued%macropore,ref,1,time+2d0**(-19),failed_plan,failed_report,20000)
  call require(.not.failed_report%valid,'inconsistent geometry refuses plan')
  write(*,*)'BIRTH_PLAN_LITERAL_QUERIES_AND_GUARDS_PASS ',queries,used
'''


def generated_probe():
    s=Path(__file__).with_name('science03_time_refine18_probe.f90').read_text()
    s=s.replace('science03_time_refine_probe','science03_birth_plan_probe')
    s=s.replace('  implicit none','  use mod_macropore_arrival_source\n  use mod_macropore_material_age_cache,only:material_age_cache_build_t\n  implicit none',1)
    s=s.replace('  call get_command_argument(1,path)',DECL+'  call get_command_argument(1,path)',1)
    a=s.index('  select case(trim(mode))');b=s.index('\ncontains\n',a)
    return s[:a]+MAIN+s[b:]


def build(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-birth-plan')


def route(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(b['executable'])==b['executable_sha256']
    prior=json.loads((PARENT/(opt+'-result.json')).read_text());capsule=Path(prior['folder'])/'write/retry.bin'
    index=1
    while (RAW/f'{opt}-run{index:03d}').exists():index+=1
    dest=RAW/f'{opt}-run{index:03d}';dest.mkdir()
    r=command([b['executable'],prior['runs'][0]['argv'][1],'query',capsule,dest],dest)
    result=dict(native=r,executable_sha256=sha(b['executable']),checkpoint_sha256=sha(capsule),
        full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,r['stdout'],r['stderr']);assert r['returncode']==0,r


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1])
