"""A whole selected event-containing native interval; no FMR admission yet."""
import json
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import command,sha
import run_science03_arrival_location as previous
from run_science03_saturated_material import build as component_build

RAW=previous.RAW.parent/'arrival-interval';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_arrival_interval_probe.f90')
DECL='''
  type(arrival_interval_t)::interval,interval_refused,interval_retry,interval_fresh,interval_boundary
  type(arrival_interval_report_t)::ireport,ifailure,iretry,ifresh,iboundary
  type(macropore_continuation_state_t)::final_macro,smacro,fmacro,boundary_macro
  type(soil_water_physical_state_t)::final_matrix,smatrix,fmatrix,boundary_matrix
  type(soil_water_physical_state_t)::initial_right_matrix
  type(arrival_phase_path_t)::wrong_path
  type(arrival_phase_path_report_t)::wrong_path_report
  real(real64)::mean_rate(2),whole_rows(2),whole_macro,whole_inventory,ibegin,iend,iarrival
'''
MAIN='''
  big=request;big%step_duration=2d0**(-15)
  call composed(big,20000,interval,ireport)
  write(*,*)'ARRIVAL_INTERVAL_STATUS ',ireport%valid,ireport%work_used,ireport%stage
  if(.not.ireport%valid.or..not.interval%ready())error stop 'whole native event interval'
  if(.not.ireport%phase_path%declared_history_ordered)error stop 'missing declared history order'
  call interval%snapshot(final_macro,final_matrix,mean_rate,whole_rows,whole_macro,whole_inventory,ibegin,iend,iarrival,ok)
  if(.not.ok.or.iend/=1d0+big%step_duration.or.iarrival/=event%day)error stop 'whole interval time ownership'
  if(.not.accepted%same_values(snapshot))error stop 'whole interval mutated accepted input'
  write(*,'(A,5I8)')'ARRIVAL_INTERVAL_WORK ',ireport%location%root_work,ireport%location%work_used, &
    ireport%phase_path%work_used,ireport%remainder_work,ireport%work_used
  write(*,'(A,3ES27.17)')'ARRIVAL_INTERVAL_PHASE_PATH ',ireport%phase_path%lower_pressure_bound, &
    ireport%phase_path%initial_row,ireport%phase_path%projected_row
  write(*,'(A,6ES27.17)')'ARRIVAL_INTERVAL_FINAL ',final_matrix%pressure_head,final_macro%water_domain_cp,mean_rate
  write(*,'(A,4ES27.17)')'ARRIVAL_INTERVAL_BALANCES ',whole_rows,whole_macro,whole_inventory
  write(*,'(A,5I8)')'ARRIVAL_INTERVAL_DIAGNOSTICS ',ireport%linear_solves,ireport%phase_path%linear_solves, &
    ireport%remainder_diagnostics%headcalc_calls,ireport%remainder_diagnostics%linear_solves, &
    ireport%remainder_diagnostics%nonlinear_iterations
  call interval%event_snapshots(active,decoded,initial_right_matrix,left_matrix,right_matrix, &
    rates_out,rows_out,right_rows_out,macro_out,inventory_out,ok)
  if(.not.ok)error stop 'private event snapshots'
  write(*,'(A,2ES27.17)')'ARRIVAL_INTERVAL_INITIAL_RIGHT ',initial_right_matrix%pressure_head
  active=accepted;active%water_domain_cp(1,1)=nearest(active%water_domain_cp(1,1),1d0)
  call prepare_arrival_phase_path(big,active,config,sat,[1.5d0,1.5d0],located,0,wrong_path,wrong_path_report)
  if(wrong_path%ready().or.wrong_path_report%valid)error stop 'phase path bound to wrong accepted stock'
  small=big;small%base_state%pressure_head(1)=nearest(small%base_state%pressure_head(1),1d0)
  call prepare_arrival_phase_path(small,accepted,config,sat,[1.5d0,1.5d0],located,0,wrong_path,wrong_path_report)
  if(wrong_path%ready().or.wrong_path_report%valid)error stop 'phase path bound to wrong accepted pressure bits'
  qdra(1,1)=1d-8
  call prepare_arrival_phase_path(big,accepted,config,sat,[1.5d0,1.5d0],located,0,wrong_path,wrong_path_report)
  if(wrong_path%ready().or.wrong_path_report%valid)error stop 'state-independent zero source profile'
  qdra=0
  cap=ireport%work_used-1
  call composed(big,cap,interval_refused,ifailure)
  if(ifailure%valid.or.interval_refused%ready().or.ifailure%status/=2.or.ifailure%work_used/=cap+1) &
    error stop 'late whole interval refusal'
  call interval_refused%snapshot(active,small_matrix,mean_rate,whole_rows,whole_macro,whole_inventory, &
    ibegin,iend,iarrival,ok)
  if(ok.or.active%ready())error stop 'whole refused interval leaked state'
  small=big;small%step_duration=2d0**(-16)
  call composed(small,20000,interval_retry,iretry)
  call composed(small,20000,interval_fresh,ifresh)
  if(.not.iretry%valid.or..not.ifresh%valid)error stop 'whole interval smaller retry'
  call interval_retry%snapshot(smacro,smatrix,mean_rate,whole_rows,whole_macro,whole_inventory,ibegin,iend,iarrival,ok)
  call interval_fresh%snapshot(fmacro,fmatrix,mean_rate,whole_rows,whole_macro,whole_inventory,ibegin,iend,iarrival,ok)
  if(.not.smacro%same_values(fmacro).or.any(smatrix%pressure_head/=fmatrix%pressure_head).or. &
    iretry%work_used/=ifresh%work_used)error stop 'whole interval fresh direct smaller identity'
  write(*,'(A,3I8)')'ARRIVAL_INTERVAL_REFUSAL_RETRY ',cap,ifailure%work_used,iretry%work_used
  ! Native full versus two physical halves. The first half contains the same
  ! event; the second half uses the unchanged all-SAT material owner.
  small=big;small%base_state=smatrix;small%step_duration=2d0**(-16)
  call execute_pooled_material_step(solver,fresh,small,smacro,geometry,config,1d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,continued,saturated=sat)
  if(.not.continued%valid)error stop 'native second half after arrival'
  if(maxval(abs(continued%macro%water_domain_cp-final_macro%water_domain_cp))>2d-15.or. &
     maxval(abs(continued%matrix%candidate_state%pressure_head-final_matrix%pressure_head))>2d-15) &
    error stop 'native full versus two half physical endpoints'
  if(any(continued%macro%material_history%closed_epochs%reference/=final_macro%material_history%closed_epochs%reference)) &
    error stop 'full versus two half closed source memory'
  write(*,'(A,I8,4ES27.17)')'ARRIVAL_INTERVAL_TWO_HALVES ',continued%work_used, &
    continued%macro%water_domain_cp-final_macro%water_domain_cp, &
    continued%matrix%candidate_state%pressure_head-final_matrix%pressure_head
  small=big;small%step_duration=event%duration
  call composed(small,20000,interval_boundary,iboundary)
  if(.not.iboundary%valid.or.iboundary%remainder_work/=0)error stop 'exact boundary interval'
  call interval_boundary%snapshot(boundary_macro,boundary_matrix,mean_rate,whole_rows,whole_macro,whole_inventory, &
    ibegin,iend,iarrival,ok)
  if(.not.boundary_macro%same_values(right_macro).or.any(boundary_matrix%pressure_head/=right_matrix%pressure_head)) &
    error stop 'exact boundary versus qualified native preparation'
  write(*,'(A,I8)')'ARRIVAL_INTERVAL_BOUNDARY_ONLY ',iboundary%work_used
  if(.not.accepted%same_values(snapshot))error stop 'whole interval controls changed accepted owner'
  call encode_macropore_material_words(final_macro,words,ok)
  if(.not.ok)error stop 'whole interval final codec'
  call decode_macropore_material_words(words,decoded,ok)
  if(.not.ok.or..not.decoded%same_values(final_macro))error stop 'whole interval final codec roundtrip'
  open(newunit=i,file=trim(path)//'.interval-final.bin',access='stream',form='unformatted',status='replace')
  write(i)words;close(i)
  write(*,'(A)')'ARRIVAL_INTERVAL_NATIVE_COMPOSITION_AND_ROLLBACK_RETRY_PASS_NO_FMR_ADMISSION'
'''
SUB='''
  subroutine composed(req,limit,out,rep)
    type(soil_water_solve_request_t),intent(in)::req
    integer,intent(in)::limit
    type(arrival_interval_t),intent(out)::out
    type(arrival_interval_report_t),intent(out)::rep
    call execute_arrival_material_interval(solver,workspace,req,accepted,geometry,config,1d0,[1.5d0,1.5d0], &
      [.33d0,.33d0],xn,wn,sat,out,rep,limit)
  end subroutine
'''


def generated_probe():
    s=previous.generated_probe().replace('program arrival_location_probe','program arrival_interval_probe')
    s=s.replace('  use mod_macropore_arrival_location','  use mod_macropore_arrival_interval\n  use mod_macropore_arrival_phase_path\n  use mod_macropore_arrival_location',1)
    s=s.replace('  type(arrival_preparation_t)::located',DECL+'\n  type(arrival_preparation_t)::located',1)
    s=s.replace("  write(*,'(A)')'ARRIVAL_LOCATION_BOUNDARY_ROOT_AND_PREPARATION_PASS_NO_TRAJECTORY_OR_HOST_ADMISSION'",MAIN)
    s=s.replace('  subroutine locate(req,limit',SUB+'\n  subroutine locate(req,limit',1)
    assert '  subroutine composed(req,limit' in s
    return s


def run(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert b['complete'] and sha(b['executable'])==b['executable_sha256']
    p=RAW/(opt+'-input.txt');p.write_text((previous.previous.source.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 -.5 .5\n')
    r=command([b['executable'],p,RAW],RAW)
    result=dict(native=r,input_sha256=sha(p),executable_sha256=b['executable_sha256'],host_event_admitted=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(r['stdout'],r['stderr'],flush=True);assert r['returncode']==0,r
    lines={l.split()[0]:l.split()[1:] for l in r['stdout'].splitlines() if l.strip()}
    assert int(lines['ARRIVAL_INTERVAL_WORK'][-1])<=20000
    with localcontext() as ctx:
        ctx.prec=80;B=lambda v:D.from_float(float(v));F=B(.95);C=B(.05);E=D('.12');dt=D(2)**-15
        root=list(map(B,lines['ARRIVAL_SOURCE_ROOT'][2:]));day=root[0];first_dt=day-1
        hu,hl,wu,wl,ju,jl=map(B,lines['ARRIVAL_INTERVAL_FINAL'])
        theta0=B(lines['ARRIVAL_SOURCE_WET_LAW'][2]);dm=F*(B(.405)-theta0)
        wet=wu/C;gu=E*(2-wet);a0=E*wet*wet/2;a1=E*(wet+D('.5'))
        det=(F+gu)*(F+E)-F*F
        expected=[((a0-F)*(F+E)+F*(F+a1))/det,((F+gu)*(F+a1)+F*(a0-F))/det]
        assert all(abs(v-e)<D('2e-15') for v,e in zip([hu,hl],expected))
        inventory=dm+(wu-B(.04))+(wl-B(.05))-dt
        macro=(wu-B(.04))+(wl-B(.05))-dt*(1-ju-jl)
        # Native root left heads/source and independent final SAT wall integral.
        lf=F*(root[3]-1);rf=F*(hl-hu-1)
        faces=first_dt*lf+(dt-first_dt)*rf
        rows=[dm-faces-dt*ju,faces-dt*jl]
        assert max(map(abs,[inventory,macro,*rows]))<D('2e-15')
        result['independent_whole_interval_audit']=dict(expected_final_heads_cm=list(map(str,expected)),
            per_cell_residual_cm=list(map(str,rows)),macro_residual_cm=str(macro),inventory_cm=str(inventory),
            scope='Decimal80 actual binary inputs, native left event, independent final signed SAT wall/gravity constraints and integrated subinterval ledgers; no exact ODE/global IEEE proof.')
    result['status']='NATIVE_WHOLE_ARRIVAL_INTERVAL_PHASE_PATH_BALANCES_REFUSAL_RETRY_PASS_FMR_PENDING'
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:
        assert PROBE.read_text()==generated_probe()
        component_build(sys.argv[1],PROBE.name,'worker-science03-arrival-interval',RAW)
    else:run(sys.argv[1])
