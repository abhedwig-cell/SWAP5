"""Actual ordinary first-half owner followed by native grown arrival composition."""
import json
import sys
from pathlib import Path
from decimal import Decimal as D,localcontext
import run_science03_arrival_interval as previous
from run_science03 import REPO,command,sha
from run_science03_arrival_cold import sealed
from run_science03_saturated_material import build as component_build

RAW=previous.RAW.parent/'grown-interval';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_grown_interval_probe.f90')

MAIN='''
  request%boundary%top_flux=0;request%boundary%bottom_flux=0;request%step_duration=2d0**(-17)
  call execute_pooled_material_step(solver,workspace,request,accepted,geometry,config,1d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,direct,20000,sat)
  write(*,*)'GROWN_PREFIX_STATUS ',direct%valid,direct%work_used,direct%failure_stage
  if(.not.direct%valid)error stop 'original ordinary first half'
  if(.not.accepted%same_values(snapshot))error stop 'first half mutated origin'
  accepted=direct%macro;request%base_state=direct%matrix%candidate_state;snapshot=accepted;before=request
  write(*,'(A,8ES27.17)')'GROWN_PREFIX ',accepted%material_history%accepted_day,request%base_state%pressure_head, &
    request%base_state%water_content,accepted%water_domain_cp,accepted%material_history%common_reference(1)
  call encode_macropore_material_words(accepted,words,ok)
  if(.not.ok)error stop 'original grown prefix encoding'
  open(newunit=i,file=trim(path)//'.grown-prefix.bin',access='stream',form='unformatted',status='replace')
  write(i)words;close(i)
  big=request;big%step_duration=2d0**(-17)
  call composed(big,20000,interval,ireport)
  write(*,*)'GROWN_INTERVAL_STATUS ',ireport%valid,ireport%work_used,ireport%stage,ireport%location%stage
  if(.not.ireport%valid.or..not.interval%ready())error stop 'whole native grown interval'
  if(.not.ireport%location%grown_prefix.or..not.ireport%location%unique_boundary_root)error stop 'grown family proof'
  if(.not.ireport%phase_path%declared_history_ordered)error stop 'grown declared history order'
  call interval%snapshot(final_macro,final_matrix,mean_rate,whole_rows,whole_macro,whole_inventory,ibegin,iend,iarrival,ok)
  if(.not.ok.or.ibegin/=accepted%material_history%accepted_day.or.iend/=ibegin+big%step_duration) &
    error stop 'grown whole time ownership'
  write(*,'(A,5I8)')'GROWN_INTERVAL_WORK ',ireport%location%root_work,ireport%location%work_used, &
    ireport%phase_path%work_used,ireport%remainder_work,ireport%work_used
  write(*,'(A,6ES27.17)')'GROWN_INTERVAL_ROOT ',ireport%location%previous_day,iarrival, &
    ireport%location%previous_residual,ireport%location%residual,ireport%location%water_margin, &
    ireport%location%preparation%left_source_error_cm
  write(*,'(A,6ES27.17)')'GROWN_INTERVAL_FINAL ',final_matrix%pressure_head,final_macro%water_domain_cp,mean_rate
  write(*,'(A,4ES27.17)')'GROWN_INTERVAL_BALANCES ',whole_rows,whole_macro,whole_inventory
  call interval%event_snapshots(left_macro,right_macro,initial_right_matrix,left_matrix,right_matrix, &
    rates_out,rows_out,right_rows_out,macro_out,inventory_out,ok)
  if(.not.ok)error stop 'grown event snapshots'
  write(*,'(A,11ES27.17)')'GROWN_INTERVAL_EVENT ',left_matrix%pressure_head,right_matrix%pressure_head, &
    left_macro%water_domain_cp,rates_out,rows_out,left_macro%material_history%common_reference(1)
  write(*,'(A,3ES27.17)')'GROWN_INTERVAL_PHASE ',ireport%phase_path%lower_pressure_bound, &
    ireport%phase_path%initial_row,ireport%phase_path%projected_row
  call locate_static_prefix_arrival(big,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
    xn,wn,sat,located,location,20000)
  if(.not.location%valid.or..not.location%grown_prefix)error stop 'independent grown location guard input'
  active=accepted;active%water_domain_cp(1,1)=nearest(active%water_domain_cp(1,1),1d0)
  call prepare_arrival_phase_path(big,active,config,sat,[1.5d0,1.5d0],located,0,wrong_path,wrong_path_report)
  if(wrong_path%ready().or.wrong_path_report%valid)error stop 'grown phase wrong exact stock'
  small=big;small%base_state%pressure_head(1)=nearest(small%base_state%pressure_head(1),1d0)
  call prepare_arrival_phase_path(small,accepted,config,sat,[1.5d0,1.5d0],located,0,wrong_path,wrong_path_report)
  if(wrong_path%ready().or.wrong_path_report%valid)error stop 'grown phase wrong exact pressure'
  qdra(1,1)=1d-8
  call locate_static_prefix_arrival(big,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
    xn,wn,sat,located_rejected,location_failure,20000)
  if(location_failure%valid.or.located_rejected%ready().or.location_failure%stage/='grown-family-binding') &
    error stop 'grown all-family nonzero source refused'
  call prepare_arrival_phase_path(big,accepted,config,sat,[1.5d0,1.5d0],located,0,wrong_path,wrong_path_report)
  if(wrong_path%ready().or.wrong_path_report%valid)error stop 'grown all-path nonzero source refused'
  qdra=0
  if(.not.allocated(hydpar%specific_elastic_storage))allocate(hydpar%specific_elastic_storage(n))
  hydpar%specific_elastic_storage=0;hydpar%elastic_storage_active=.true.
  call locate_static_prefix_arrival(big,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
    xn,wn,sat,located_rejected,location_failure,20000)
  if(location_failure%valid.or.located_rejected%ready())error stop 'grown unsupported constitutive family refused'
  hydpar%elastic_storage_active=.false.
  write(*,'(A)')'GROWN_INTERVAL_ORIGIN_SOURCE_GUARDS_PASS'
  cap=ireport%work_used-1
  call composed(big,cap,interval_refused,ifailure)
  if(ifailure%valid.or.interval_refused%ready().or.ifailure%status/=2.or.ifailure%work_used/=cap+1) &
    error stop 'late grown whole refusal'
  if(.not.accepted%same_values(snapshot))error stop 'grown refusal owner'
  small=big;small%step_duration=2d0**(-18)
  call composed(small,20000,interval_retry,iretry)
  call composed(small,20000,interval_fresh,ifresh)
  if(.not.iretry%valid.or..not.ifresh%valid)error stop 'grown smaller retry'
  call interval_retry%snapshot(smacro,smatrix,mean_rate,whole_rows,whole_macro,whole_inventory,ibegin,iend,iarrival,ok)
  call interval_fresh%snapshot(fmacro,fmatrix,mean_rate,whole_rows,whole_macro,whole_inventory,ibegin,iend,iarrival,ok)
  if(.not.smacro%same_values(fmacro).or.any(smatrix%pressure_head/=fmatrix%pressure_head).or. &
    iretry%work_used/=ifresh%work_used)error stop 'grown direct smaller exact'
  small=big;small%base_state=smatrix;small%step_duration=2d0**(-18)
  call execute_pooled_material_step(solver,fresh,small,smacro,geometry,config,1d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,continued,saturated=sat)
  if(.not.continued%valid)error stop 'grown native second half'
  if(maxval(abs(continued%macro%water_domain_cp-final_macro%water_domain_cp))>2d-15.or. &
     maxval(abs(continued%matrix%candidate_state%pressure_head-final_matrix%pressure_head))>2d-15) &
    error stop 'grown full versus halves'
  if(any(continued%macro%material_history%closed_epochs%reference/=final_macro%material_history%closed_epochs%reference)) &
    error stop 'grown halves closed source memory'
  small=big;small%step_duration=ireport%location%end_day-accepted%material_history%accepted_day
  call composed(small,20000,interval_boundary,iboundary)
  if(.not.iboundary%valid.or.iboundary%remainder_work/=0)error stop 'grown boundary-only interval'
  call interval_boundary%snapshot(boundary_macro,boundary_matrix,mean_rate,whole_rows,whole_macro,whole_inventory, &
    ibegin,iend,iarrival,ok)
  if(.not.boundary_macro%same_values(right_macro).or.any(boundary_matrix%pressure_head/=right_matrix%pressure_head)) &
    error stop 'grown boundary versus prepared right'
  if(.not.accepted%same_values(snapshot))error stop 'grown controls changed original owner'
  call encode_macropore_material_words(final_macro,words,ok)
  if(.not.ok)error stop 'grown final encoding'
  call decode_macropore_material_words(words,decoded,ok)
  if(.not.ok.or..not.decoded%same_values(final_macro))error stop 'grown final exact codec'
  open(newunit=i,file=trim(path)//'.grown-final.bin',access='stream',form='unformatted',status='replace')
  write(i)words;close(i)
  write(*,'(A,4I8)')'GROWN_INTERVAL_REFUSAL_RETRY ',cap,ifailure%work_used,iretry%work_used,iboundary%work_used
  write(*,'(A)')'GROWN_INTERVAL_NATIVE_COMPOSITION_PASS_FMR_PENDING'
'''


def generated_probe():
    s=previous.generated_probe().replace('program arrival_interval_probe','program grown_interval_probe')
    start=s.index("  write(*,'(A,3ES27.17)')'ARRIVAL_SOURCE_WET_LAW '")
    end=s.index('\ncontains\n',start)
    return s[:start]+MAIN+s[end:]


def route(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert b['complete'] and sha(b['executable'])==b['executable_sha256']
    path=RAW/(opt+'-input.txt');path.write_text((previous.previous.previous.source.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 -.5 .5\n')
    r=command([b['executable'],path,RAW],RAW)
    result=dict(native=r,input_sha256=sha(path),executable_sha256=b['executable_sha256'],host_event_admitted=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(r['stdout'],r['stderr'],flush=True)
    assert r['returncode']==0,r
    lines={s.split()[0]:s.split()[1:] for s in r['stdout'].splitlines() if s.strip()}
    prior=json.loads(sealed('SCIENCE03_GROWN_SOURCE_EVIDENCE.zip','raw/grown-source/FMR-arrival/'+opt+'-result.json'))
    old=[s.split() for q in prior['runs'] for s in q['stderr'].splitlines() if s.startswith('MATERIAL_INTERVAL_DIAGNOSTIC')]
    old=next(list(map(float,s[3:])) for s in old if s[1]=='0' and float(s[9])<0)
    with localcontext() as ctx:
        ctx.prec=80;B=lambda v:D.from_float(float(v));F=B(.95);C=B(.05);E=D('.12')
        prefix=list(map(B,lines['GROWN_PREFIX']));root=list(map(B,lines['GROWN_INTERVAL_ROOT']))
        assert prefix[0]==B(old[1]) and prefix[3:7]==list(map(B,old[8:10]+old[12:14]))
        head_difference=[prefix[1+i]-B(old[6+i]) for i in range(2)]
        final=list(map(B,lines['GROWN_INTERVAL_FINAL']));event=list(map(B,lines['GROWN_INTERVAL_EVENT']))
        begin=prefix[0];duration=D(2)**-17;first=root[1]-begin;tail=duration-first
        hu,hl,wu,wl,ju,jl=final;wet=wu/C
        signed_final=[E*(wet*wet/2-(2-wet)*hu),E*(wet+D('.5')-hl)]
        source=json.loads(sealed('SCIENCE03_GROWN_SOURCE_EVIDENCE.zip','raw/grown-source/'+opt+'-audit.json'))
        qsource=list(map(D,source['cases']['5']['native']['stdout'].splitlines()[-1].split()[3:]))
        assert B(source['root_audit']['day'])==root[1]
        assert abs(event[-1]-qsource[0])<D('2e-19')
        lower_event=E*(event[4]/C+D('.5')-event[1]);left_rates=[qsource[4],lower_event]
        expected=[(first*left_rates[i]+tail*signed_final[i])/duration for i in range(2)]
        assert max(abs(v-e) for v,e in zip([ju,jl],expected))<D('2e-15')
        mass=[F*(B(.405)-v) for v in prefix[3:5]]
        faces=first*F*(event[1]-1)+tail*F*(hl-hu-1)
        rows=[mass[0]-faces-duration*ju,mass[1]+faces-duration*jl]
        macro=wu+wl-prefix[5]-prefix[6]-duration*(1-ju-jl)
        inventory=sum(mass)+wu+wl-prefix[5]-prefix[6]-duration
        assert max(map(abs,[*rows,macro,inventory]))<D('2e-15')
        result['independent_audit']=dict(prefix_theta_stocks_exact_to_original_FMR_first_half=True,
            native_minus_previous_FMR_pressure_cm=list(map(str,head_difference)),
            root_day=str(root[1]),independent_real128_event_source=list(map(str,qsource[:5])),
            expected_integrated_rates=list(map(str,expected)),per_cell_residual_cm=list(map(str,rows)),
            macro_residual_cm=str(macro),inventory_cm=str(inventory),
            scope='Genuine same-original native first step; pressure bits differ by a few ULP from prior FMR scratch, explicitly retained. Theta/stocks/raw source-clock history agree. Independent real128 event source inherited by exact physical prefix and root; Decimal80 native faces, signed final SAT walls and subinterval inventory. Not a complete original application or exact ODE/IEEE certificate.')
    result['prefix_sha256']=sha(str(path)+'.grown-prefix.bin')
    result['final_sha256']=sha(str(path)+'.grown-final.bin')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:
        assert PROBE.read_text()==generated_probe()
        component_build(sys.argv[1],PROBE.name,'worker-science03-grown-interval',RAW)
    else:route(sys.argv[1])
