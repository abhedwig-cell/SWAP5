"""Typed trial preparation and genuine auxiliary native pressure solve."""
import json
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,command,sha
import run_science03_arrival_source as source
from run_science03_saturated_material import build as component_build

RAW=source.RAW.parent/'arrival-preparation';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_arrival_preparation_probe.f90')

DECL='''
  type(arrival_preparation_t)::prepared,failed_preparation,retry_preparation,fresh_preparation
  type(arrival_preparation_report_t)::preport,failed_report,retry_report,fresh_report
  type(macropore_continuation_state_t)::left_macro,right_macro,small_right,fresh_right
  type(soil_water_physical_state_t)::left_matrix,right_matrix,small_matrix,fresh_matrix
  type(macropore_history_reference_config_t)::wrong_config
  real(real64)::rates_out(2),rows_out(2),right_rows_out(2),macro_out,inventory_out
  integer::total_limit
'''

MAIN='''
  request%boundary%top_flux=0;request%boundary%bottom_flux=0;request%step_duration=event%duration
  call prepare(request,config,event%work,20000,prepared,preport)
  write(*,*)'ARRIVAL_PREPARATION_STATUS ',preport%valid,preport%work_used,preport%stage,preport%right_work
  if(.not.prepared%ready().or..not.preport%valid)error stop 'typed arrival preparation'
  if(.not.accepted%same_values(snapshot))error stop 'preparation mutated accepted owner'
  call prepared%snapshot(left_macro,right_macro,left_matrix,right_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  if(.not.ok)error stop 'preparation snapshot'
  if(any(left_matrix%pressure_head/=[0d0,event%lower_head]))error stop 'terminal left head identity'
  if(any(right_macro%water_domain_cp/=left_macro%water_domain_cp))error stop 'zero time closure stocks'
  if(right_macro%material_history%accepted_day/=event%day)error stop 'auxiliary scratch clock leaked'
  if(any(right_macro%material_history%activation_epoch/=0))error stop 'closed right epochs'
  if(any(left_macro%material_history%activation_epoch/=[1,0]))error stop 'left epoch preservation'
  write(*,'(A,3I8)')'ARRIVAL_PREPARATION_WORK ',event%work,preport%work_used,preport%right_work
  write(*,'(A,2ES27.17)')'ARRIVAL_PREPARATION_RIGHT ',right_matrix%pressure_head
  write(*,'(A,8ES27.17)')'ARRIVAL_PREPARATION_BALANCES ',rows_out,right_rows_out,rates_out,macro_out,inventory_out
  write(*,'(A,6I8)')'ARRIVAL_PREPARATION_RIGHT_DIAGNOSTICS ',preport%right_diagnostics%headcalc_calls, &
    preport%right_diagnostics%nonlinear_iterations,preport%right_diagnostics%linear_solves, &
    preport%right_diagnostics%jacobian_builds,preport%right_diagnostics%backtracking_attempts, &
    preport%right_diagnostics%alternative_solver_calls
  ! Independent actual native zero-storage solve, outside the prepared
  ! physical proposal. Its scratch time/history is never copied back.
  big=request;big%base_state=left_matrix
  call execute_pooled_material_step(solver,fresh,big,right_macro,geometry,config,0d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,continued,saturated=sat)
  if(.not.continued%valid.or.any(continued%macro%water_domain_cp/=right_macro%water_domain_cp)) &
    error stop 'independent native zero-storage constraint'
  if(maxval(abs(continued%matrix%candidate_state%pressure_head-right_matrix%pressure_head))>2d-15) &
    error stop 'actual native right pressure disagrees'
  write(*,'(A,I8,2ES27.17)')'ARRIVAL_PREPARATION_NATIVE_RIGHT_CHECK ',continued%work_used, &
    continued%matrix%candidate_state%pressure_head
  big%step_duration=2*request%step_duration
  call execute_pooled_material_step(solver,fresh,big,right_macro,geometry,config,0d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,continued,saturated=sat)
  if(.not.continued%valid.or.any(continued%macro%water_domain_cp/=right_macro%water_domain_cp)) &
    error stop 'independent doubled scratch duration'
  if(maxval(abs(continued%matrix%candidate_state%pressure_head-right_matrix%pressure_head))>2d-15) &
    error stop 'auxiliary clock changed right pressure'
  write(*,'(A,I8,2ES27.17)')'ARRIVAL_PREPARATION_NATIVE_DOUBLE_CLOCK_CHECK ',continued%work_used, &
    continued%matrix%candidate_state%pressure_head
  total_limit=preport%work_used-1
  call solve_event(2d0**(-15),total_limit,failed_event)
  if(.not.failed_event%valid)error stop 'root prefix before genuine preparation refusal'
  call prepare(request,config,failed_event%work,total_limit,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready().or.failed_report%status/=2.or. &
    failed_report%work_used/=total_limit+1)error stop 'late preparation budget refusal'
  call failed_preparation%snapshot(active,decoded,small_matrix,fresh_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  if(ok.or.active%ready().or.decoded%ready())error stop 'refused preparation leaked snapshot'
  call solve_event(2d0**(-16),20000,retry_event)
  small=request;small%step_duration=retry_event%duration
  call prepare(small,config,retry_event%work,20000,retry_preparation,retry_report)
  call solve_event(2d0**(-16),20000,fresh_event)
  call prepare(small,config,fresh_event%work,20000,fresh_preparation,fresh_report)
  if(.not.retry_preparation%ready().or..not.fresh_preparation%ready())error stop 'smaller preparation retry'
  call retry_preparation%snapshot(active,small_right,left_matrix,small_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  call fresh_preparation%snapshot(active,fresh_right,left_matrix,fresh_matrix,rates_out,rows_out,right_rows_out, &
    macro_out,inventory_out,ok)
  if(.not.small_right%same_values(fresh_right).or.any(small_matrix%pressure_head/=fresh_matrix%pressure_head).or. &
     retry_report%work_used/=fresh_report%work_used)error stop 'fresh direct smaller preparation identity'
  write(*,'(A,3I8)')'ARRIVAL_PREPARATION_REFUSAL_RETRY ',total_limit,failed_report%work_used,retry_report%work_used
  wrong_config=config;wrong_config%source_rule_identity=wrong_config%source_rule_identity+1
  call prepare(request,wrong_config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'wrong source identity admitted'
  big=request;big%step_duration=2*event%duration
  call prepare(big,config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'wrong endpoint admitted'
  big=request;big%base_state%water_content(1)=nearest(big%base_state%water_content(1),-1d0)
  call prepare(big,config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'wrong accepted theta admitted'
  big=request;big%base_state%pressure_head(1)=0
  call prepare(big,config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'wrong initial phase admitted'
  qdra(1,1)=1d-8
  call prepare(request,config,0,20000,failed_preparation,failed_report)
  if(failed_report%valid.or.failed_preparation%ready())error stop 'nonzero external source admitted'
  qdra=0
  if(.not.accepted%same_values(snapshot))error stop 'controls changed owner'
  call encode_macropore_material_words(right_macro,words,ok)
  if(.not.ok)error stop 'prepared right codec'
  call decode_macropore_material_words(words,decoded,ok)
  if(.not.ok.or..not.decoded%same_values(right_macro))error stop 'prepared right roundtrip'
  open(newunit=i,file=trim(path)//'.prepared-right.bin',access='stream',form='unformatted',status='replace')
  write(i)words;close(i)
  write(*,'(A)')'ARRIVAL_PREPARATION_NATIVE_RIGHT_AND_REFUSAL_CONTROLS_PASS_NO_HOST_ADMISSION'
'''

SUB='''
  subroutine prepare(req,cfg,prior,limit,out,rep)
    type(soil_water_solve_request_t),intent(in)::req
    type(macropore_history_reference_config_t),intent(in)::cfg
    integer,intent(in)::prior,limit
    type(arrival_preparation_t),intent(out)::out
    type(arrival_preparation_report_t),intent(out)::rep
    call prepare_static_prefix_arrival(req,accepted,geometry,cfg,1d0,[1.5d0,1.5d0], &
      [.33d0,.33d0],xn,wn,sat,prior,out,rep,limit)
  end subroutine
'''


def generated_probe():
    s=source.generated_probe().replace('program arrival_source_probe','program arrival_preparation_probe')
    s=s.replace('  use mod_macropore_arrival_source','  use mod_macropore_arrival_preparation\n  use mod_macropore_arrival_source',1)
    s=s.replace('  type(arrival_diagnostic_t)::event',DECL+'\n  type(arrival_diagnostic_t)::event',1)
    s=s.replace("  print '(A)','ARRIVAL_SOURCE_ONLY_NOT_HOST_EVENT_ADMISSION'",MAIN)
    s=s.replace('contains\n  subroutine export_source_context','contains\n'+SUB+'\n  subroutine export_source_context',1)
    return s


def run(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert b['complete'] and sha(b['executable'])==b['executable_sha256']
    p=RAW/(opt+'-input.txt');p.write_text((source.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 -.5 .5\n')
    r=command([b['executable'],p,RAW],RAW)
    result=dict(native=r,input_sha256=sha(p),executable_sha256=b['executable_sha256'],host_event_admitted=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(r['stdout'],r['stderr'],flush=True);assert r['returncode']==0,r
    # Reuse the qualified independent executable; keep all new audit output
    # with this preparation, without overwriting the earlier sealed raw set.
    (RAW/(opt+'-oracle-build.json')).write_text((source.RAW/(opt+'-oracle-build.json')).read_text())
    source.RAW=RAW
    result['independent_source_audit']=source.audit(opt,p,r)
    lines={l.split()[0]:l.split()[1:] for l in r['stdout'].splitlines() if l.strip()}
    work=list(map(int,lines['ARRIVAL_PREPARATION_WORK']))
    retry=list(map(int,lines['ARRIVAL_PREPARATION_REFUSAL_RETRY']))
    assert work[0]==14922 and work[1]<=20000 and work[2]>0
    assert retry[0]==work[1]-1 and retry[1]==work[1] and retry[2]<=20000
    assert lines['ARRIVAL_PREPARATION_RIGHT_DIAGNOSTICS']==['0','0','1','0','0','0']
    with localcontext() as ctx:
        ctx.prec=75;B=D.from_float
        root=list(map(float,lines['ARRIVAL_SOURCE_ROOT'][2:]));dt,z=root[1:3]
        F=B(.95);E=D('.12');z=B(z);gu=E*(2-z);u0=E*z*z/2;l0=E*(z+D('.5'))
        det=(F+gu)*(F+E)-F*F
        expected=[((u0-F)*(F+E)+F*(F+l0))/det,((F+gu)*(F+l0)+F*(u0-F))/det]
        actual=list(map(lambda s:B(float(s)),lines['ARRIVAL_PREPARATION_RIGHT']))
        assert all(abs(a-e)<D('2e-15') for a,e in zip(actual,expected))
        ju=u0-gu*actual[0];jl=l0-E*actual[1];face=F*(actual[1]-actual[0]-1)
        rows=[face+ju,-face+jl]
        assert max(map(abs,rows))<D('2e-15')
        result['independent_right_audit']=dict(expected_heads_cm=list(map(str,expected)),
            actual_heads_cm=list(map(str,actual)),zero_storage_rows_cm_day=list(map(str,rows)),
            signed_rates_cm_day=list(map(str,[ju,jl])),
            scope='Independent Decimal75 original frozen SAT wall integral plus native two-cell gravity stencil; separate zero-storage state, not previous interval flux replacement.')
    result['status']='TYPED_ARRIVAL_PREPARATION_NATIVE_RIGHT_AND_LATE_REFUSAL_PASS_HOST_PENDING'
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:
        assert PROBE.read_text()==generated_probe()
        component_build(sys.argv[1],PROBE.name,'worker-science03-arrival-preparation',RAW)
    else:run(sys.argv[1])
