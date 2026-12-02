"""One combined native boundary-root/preparation budget; no host publication."""
import json
import sys
from pathlib import Path
from run_science03 import command,sha
import run_science03_arrival_preparation as previous
from run_science03_saturated_material import build as component_build

RAW=previous.RAW.parent/'arrival-location';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_arrival_location_probe.f90')
DECL='''
  type(arrival_preparation_t)::located,located_rejected,located_retry,located_fresh
  type(arrival_location_report_t)::location,location_failure,location_retry,location_fresh
'''
MAIN='''
  big=request;big%step_duration=2d0**(-15)
  call locate(big,20000,located,location)
  write(*,*)'ARRIVAL_LOCATION_STATUS ',location%valid,location%stage,location%work_used
  if(.not.location%valid.or..not.located%ready())error stop 'native location preparation'
  if(.not.location%unique_boundary_root.or.location%trajectory_ordering_proven)error stop 'location claim scope'
  if(location%end_day/=event%day.or.location%previous_day/=nearest(event%day,-1d0)) &
    error stop 'diagnostic versus native boundary-root endpoint'
  call located%snapshot(active,decoded,left_matrix,small_matrix,rates_out,rows_out,right_rows_out,macro_out,inventory_out,ok)
  if(.not.ok.or..not.decoded%same_values(right_macro).or.any(small_matrix%pressure_head/=right_matrix%pressure_head)) &
    error stop 'native location versus typed prepared state'
  write(*,'(A,3I8,5ES27.17)')'ARRIVAL_LOCATION_ROOT ',location%root_work,location%work_used,location%iterations, &
    location%previous_day,location%end_day,location%previous_residual,location%residual,location%water_margin
  cap=location%work_used-1
  call locate(big,cap,located_rejected,location_failure)
  if(location_failure%valid.or.located_rejected%ready().or.location_failure%status/=2.or. &
    location_failure%work_used/=cap+1)error stop 'combined native late refusal'
  if(.not.accepted%same_values(snapshot))error stop 'native location rollback'
  small=big;small%step_duration=2d0**(-16)
  call locate(small,20000,located_retry,location_retry)
  call locate(small,20000,located_fresh,location_fresh)
  if(.not.location_retry%valid.or..not.location_fresh%valid)error stop 'native smaller horizon retry'
  call located_retry%snapshot(active,small_right,left_matrix,small_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  call located_fresh%snapshot(active,fresh_right,left_matrix,fresh_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  if(.not.small_right%same_values(fresh_right).or.any(small_matrix%pressure_head/=fresh_matrix%pressure_head).or. &
    location_retry%work_used/=location_fresh%work_used.or.location_retry%end_day/=location_fresh%end_day) &
    error stop 'native fresh direct retry'
  write(*,'(A,3I8)')'ARRIVAL_LOCATION_REFUSAL_RETRY ',cap,location_failure%work_used,location_retry%work_used
  small=big;small%step_duration=2d0**(-20)
  call locate(small,20000,located_rejected,location_failure)
  if(location_failure%valid.or.located_rejected%ready().or.trim(location_failure%stage)/='boundary-root-not-bracketed') &
    error stop 'invented out-of-horizon arrival'
  if(.not.accepted%same_values(snapshot))error stop 'native location controls changed owner'
  write(*,'(A)')'ARRIVAL_LOCATION_BOUNDARY_ROOT_AND_PREPARATION_PASS_NO_TRAJECTORY_OR_HOST_ADMISSION'
'''
SUB='''
  subroutine locate(req,limit,out,rep)
    type(soil_water_solve_request_t),intent(in)::req
    integer,intent(in)::limit
    type(arrival_preparation_t),intent(out)::out
    type(arrival_location_report_t),intent(out)::rep
    call locate_static_prefix_arrival(req,accepted,geometry,config,1d0,[1.5d0,1.5d0], &
      [.33d0,.33d0],xn,wn,sat,out,rep,limit)
  end subroutine
'''


def generated_probe():
    s=previous.generated_probe().replace('program arrival_preparation_probe','program arrival_location_probe')
    s=s.replace('  use mod_macropore_arrival_preparation','  use mod_macropore_arrival_location\n  use mod_macropore_arrival_preparation',1)
    s=s.replace('  type(arrival_preparation_t)::prepared',DECL+'\n  type(arrival_preparation_t)::prepared',1)
    s=s.replace("  write(*,'(A)')'ARRIVAL_PREPARATION_NATIVE_RIGHT_AND_REFUSAL_CONTROLS_PASS_NO_HOST_ADMISSION'",MAIN)
    s=s.replace('  subroutine prepare(req,cfg',SUB+'\n  subroutine prepare(req,cfg',1)
    assert '  subroutine locate(req,limit' in s
    return s


def run(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert b['complete'] and sha(b['executable'])==b['executable_sha256']
    p=RAW/(opt+'-input.txt');p.write_text((previous.source.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 -.5 .5\n')
    r=command([b['executable'],p,RAW],RAW)
    result=dict(native=r,input_sha256=sha(p),executable_sha256=b['executable_sha256'],host_event_admitted=False,
        trajectory_ordering_proven=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(r['stdout'],r['stderr'],flush=True);assert r['returncode']==0,r
    lines={l.split()[0]:l.split()[1:] for l in r['stdout'].splitlines() if l.strip()}
    work,total,it=map(int,lines['ARRIVAL_LOCATION_ROOT'][:3])
    assert work<total<=20000 and it<=64
    assert list(map(int,lines['ARRIVAL_LOCATION_REFUSAL_RETRY']))[:2]==[total-1,total]
    result['status']='NATIVE_SELECTED_BOUNDARY_ROOT_AND_TYPED_PREPARATION_PASS_HOST_AND_TRAJECTORY_PENDING'
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:
        assert PROBE.read_text()==generated_probe()
        component_build(sys.argv[1],PROBE.name,'worker-science03-arrival-location',RAW)
    else:run(sys.argv[1])
