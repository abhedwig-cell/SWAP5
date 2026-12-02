"""Selected one-sided source/root diagnostic. No native host-event publication."""
import json
import math
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
import run_science03_mixed_material as mixed
from run_science03 import REPO,command,sha
from run_science03_fmr_material import RAW as PREVIOUS
from run_science03_saturated_material import build as component_build

RAW=PREVIOUS.parent/'arrival-source-native';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).parent/'science03_arrival_source_probe.f90'

TYPES='''
  type arrival_diagnostic_t
    logical::valid=.false.
    integer::work=0,iterations=0,status=3
    real(real64)::day=0,duration=0,wet=0,lower_head=0,matrix_amount=0,residual=0,water_margin=0
    type(arrival_source_result_t)::source
  end type
  type(arrival_diagnostic_t)::event,failed_event,retry_event,fresh_event
  type(arrival_source_result_t)::mean_control,zero_control,bad_source
  type(arrival_source_result_t)::whole_control
  type(macropore_material_frame_t),allocatable::event_frames(:)
  real(real64)::root_water(2),root_head(2),matrix_rows(2),inventory,fresh_clock
'''

MAIN='''
  write(*,'(A,3ES27.17)')'ARRIVAL_SOURCE_WET_LAW ',hydpar%cofgen(41,1),hydpar%cofgen(42,1), &
    request%base_state%water_content(1)
  call solve_event(2d0**(-15),20000,event)
  if(.not.event%valid)then
    write(*,*)'ARRIVAL_DIAGNOSTIC_REFUSAL ',event%status,event%work,event%source%stage
    error stop 'selected arrival source/root diagnostic'
  endif
  if(.not.accepted%same_values(snapshot))error stop 'source/root changed accepted input'
  call solve_event(2d0**(-15),event%work-1,failed_event)
  if(failed_event%valid.or.failed_event%status/=2.or.failed_event%work/=event%work.or.failed_event%day/=0) &
    error stop 'actual whole diagnostic budget refusal'
  call solve_event(2d0**(-16),20000,retry_event)
  call solve_event(2d0**(-16),20000,fresh_event)
  if(.not.retry_event%valid.or..not.fresh_event%valid)error stop 'smaller diagnostic horizon'
  if(any(transfer([retry_event%day,retry_event%wet,retry_event%lower_head,retry_event%source%rate], &
     [0_int64],4)/=transfer([fresh_event%day,fresh_event%wet,fresh_event%lower_head,fresh_event%source%rate], &
     [0_int64],4)))error stop 'fresh smaller diagnostic'
  if(event%day/=retry_event%day)error stop 'canonical first representable event endpoint'
  write(*,'(A,3I8)')'ARRIVAL_SOURCE_BUDGET_RETRY_PASS ',event%work,failed_event%work,retry_event%work
  root_water=[.04d0+(event%duration-event%matrix_amount),.05d0]
  root_head=[0d0,event%lower_head]
  matrix_rows=[event%matrix_amount-event%duration*(.95d0*(event%lower_head-1)+event%source%rate), &
    -event%duration*(.95d0*(1-event%lower_head)+.12d0*(1+event%wet-event%lower_head-.5d0))]
  inventory=event%matrix_amount+sum(root_water-accepted%water_domain_cp(1,:))-event%duration
  if(maxval(abs(matrix_rows))>2d-15.or.abs(inventory)>2d-14)error stop 'actual native callback inventory'
  write(*,'(A,2I8,12ES27.17)')'ARRIVAL_SOURCE_ROOT ',event%work,event%iterations,event%day,event%duration, &
    event%wet,event%lower_head,event%matrix_amount,event%source%rate,event%source%reference, &
    event%source%old_excess,event%source%young_excess,event%source%cut,event%water_margin,event%residual
  write(*,'(A,3ES27.17)')'ARRIVAL_SOURCE_BALANCES ',matrix_rows,inventory
  write(*,'(A,6ES27.17)')'ARRIVAL_SOURCE_BOUNDS ',event%source%p1_end,event%source%p2_eta,event%source%p2_end, &
    event%source%mean_lower,event%source%negative_curvature,event%source%cut_margin
  call evaluate_arrival_front_source(accepted,config,1,event%day,event%wet,1d0,1.5d0,xn,wn,mean_control, &
    mean_fraction=2d0**(-40))
  if(.not.mean_control%valid.or.mean_control%mean_at_fraction<=0)error stop 'stable sub-ULP age control'
  call evaluate_arrival_front_source(accepted,config,1,event%day,.04d0/.05d0,1d0,1.5d0,xn,wn,zero_control)
  if(.not.zero_control%valid.or..not.zero_control%no_growth.or.zero_control%young_excess/=0)error stop 'exact no-growth source'
  call evaluate_arrival_front_source(accepted,config,1,event%day,event%wet,1d0,1.5d0,xn,wn,bad_source, &
    mean_control%work_used-1,2d0**(-40))
  if(bad_source%valid.or.bad_source%work_used/=mean_control%work_used)error stop 'actual stable mean budget refusal'
  write(*,'(A,3I8,5ES27.17)')'ARRIVAL_SOURCE_CONTROLS ',mean_control%work_used,zero_control%work_used,bad_source%work_used, &
    mean_control%mean_at_fraction,zero_control%rate,zero_control%reference,zero_control%old_excess,mean_control%rate
  call evaluate_arrival_front_source(accepted,config,1,1d0+2d0**(-20), &
    (.04d0+(2d0**(-20)-event%matrix_amount))/.05d0,1d0,1.5d0,xn,wn,whole_control)
  if(.not.whole_control%valid.or..not.whole_control%whole_young_phi)error stop 'whole-Phi bound control'
  write(*,'(A,I8,7ES27.17)')'ARRIVAL_SOURCE_WHOLE_PHI ',whole_control%work_used,1d0+2d0**(-20), &
    (.04d0+(2d0**(-20)-event%matrix_amount))/.05d0,whole_control%reference,whole_control%rate, &
    whole_control%old_excess,whole_control%young_excess,whole_control%cut
  ! Build only a source diagnostic trial. This is not a HeadCalc candidate.
  active=accepted
  associate(h=>active%material_history)
    allocate(event_frames(size(h%frames)+2));event_frames(:size(h%frames))=h%frames
    do node=1,2
      associate(f=>event_frames(size(h%frames)+node))
        f%node=node;f%frame_id=size(h%frames)+node;f%activation_epoch=h%activation_epoch(node)
        f%begin_day=h%accepted_day;f%end_day=event%day
        f%theta_begin=request%base_state%water_content(node);f%theta_end=.405d0
        f%capacity_begin_cm=[.05d0];f%capacity_end_cm=[.05d0]
        f%wet_lower_begin_cm=[0d0];f%wet_lower_end_cm=[0d0]
        f%wet_upper_begin_cm=[accepted%water_domain_cp(1,node)/.05d0]
        f%wet_upper_end_cm=[root_water(node)/.05d0]
      end associate
    enddo
    call move_alloc(event_frames,h%frames);h%accepted_day=event%day;h%revision=h%revision+1
    active%water_domain_cp=reshape(root_water,[1,2])
    call evaluate_history_reference(h,config,1,event%day,2d-15,reference)
    if(.not.reference%valid)error stop 'fresh raw boundary source reference'
    h%common_reference(1)=reference%reference;fresh_clock=reference%reference
    if(abs(fresh_clock-event%source%reference)>128*epsilon(1d0)*abs(fresh_clock))error stop 'boundary reference consistency'
  end associate
  if(.not.active%ready())error stop 'source-only boundary trial ready'
  call export_source_context(active)
  call evaluate_arrival_front_source(active,config,1,event%day+2d0**(-20),event%wet,1d0,1.5d0,xn,wn,bad_source)
  if(bad_source%valid.or.trim(bad_source%stage)/='static-prefix-contract')error stop 'nonstatic prefix guessed'
  call encode_macropore_material_words(active,words,ok)
  if(.not.ok)error stop 'actual source-only boundary capsule'
  open(newunit=i,file=trim(path)//'.source-left.bin',access='stream',form='unformatted',status='replace',action='write')
  write(i)words;close(i)
  call close_macropore_absorption_epochs(active,config,root_head,[.405d0,.405d0],[.true.,.false.],decoded,closed)
  if(.not.closed%valid.or..not.decoded%ready())error stop 'source-only close transform'
  if(any(decoded%water_domain_cp/=active%water_domain_cp))error stop 'closure changed stocks'
  if(any(decoded%material_history%activation_epoch/=0))error stop 'diagnostic closure missed upper epoch'
  call encode_macropore_material_words(decoded,words,ok)
  if(.not.ok)error stop 'actual source-only closed capsule'
  call decode_macropore_material_words(words,active,ok)
  if(.not.ok.or..not.active%same_values(decoded))error stop 'source-only codec roundtrip'
  open(newunit=i,file=trim(path)//'.source-closed.bin',access='stream',form='unformatted',status='replace',action='write')
  write(i)words;close(i)
  if(.not.accepted%same_values(snapshot))error stop 'diagnostic closure mutated accepted owner'
  print '(A)','ARRIVAL_SOURCE_ONLY_NOT_HOST_EVENT_ADMISSION'
contains
  subroutine export_source_context(trial)
    type(macropore_continuation_state_t),intent(in)::trial
    integer::u,j,ic
    open(newunit=u,file=trim(path)//'.context.txt',status='replace',action='write')
    write(u,*)1,2,size(config%source_nodes),0
    write(u,'(*(ES26.17,1X))')event%day,0d0,event%source%reference,1d0,10d0,.95d0,.405d0,.055d0, &
      config%sorptivity_max(1),config%sorptivity_alpha(1),2d-15
    write(u,*)1d0
    do j=1,size(config%source_nodes)
      write(u,'(*(ES26.17,1X))')config%source_nodes(j),config%source_weights(j)
    enddo
    do ic=1,size(trial%material_history%frames)
      associate(f=>trial%material_history%frames(ic))
        if(f%node/=1)cycle
        write(u,'(*(ES26.17,1X))')f%begin_day,f%end_day,f%theta_begin,f%theta_end
        write(u,'(*(ES26.17,1X))')f%capacity_begin_cm,f%capacity_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
      end associate
    enddo
    write(u,'(*(ES26.17,1X))')0d0,event%wet,1d0,1.5d0,.33d0,root_water(1),.95d0*.405d0, &
      .95d0*request%base_state%water_content(1),.04d0,0d0,0d0,event%duration
    write(u,*)size(xn)
    do j=1,size(xn)
      write(u,'(*(ES26.17,1X))')xn(j),wn(j)
    enddo
    close(u)
  end subroutine
  subroutine solve_event(horizon,limit,out)
    real(real64),intent(in)::horizon
    integer,intent(in)::limit
    type(arrival_diagnostic_t),intent(out)::out
    real(real64)::hh(2),tt(2),kk(2),cc(2),dd(2),inc(2),dmass,lo,hi,mid,rl,rh,rm,z,hs,age0,alpha,A,gamma,phi_upper,qmin,margin
    integer::used,it
    logical::alive
    type(arrival_source_result_t)::r,upper_source
    out=arrival_diagnostic_t();used=4;alive=.true.
    if(limit<4.or.limit>20000)return
    hh=[0d0,.5d0]
    call hyd%evaluate(hh,tt,kk,cc,dd)
    call hyd%evaluate_water_content_increment(hh,request%base_state%pressure_head,tt,request%base_state%water_content,inc)
    if(any(tt/=.405d0).or.any(kk/=1))return
    dmass=.95d0*sum(inc)
    lo=1d0+dmass
    if(lo-1d0<dmass)lo=nearest(lo,1d0)
    hi=1d0+horizon
    call event_value(lo,dmass,limit,used,rl,z,hs,r,alive)
    if(.not.alive)then
      out%work=used;out%status=r%status;out%source=r;return
    endif
    write(*,'(A,4ES27.17)')'ARRIVAL_SOURCE_LOWER ',lo,rl,r%old_excess,r%young_excess
    call event_value(hi,dmass,limit,used,rh,z,hs,upper_source,alive)
    if(.not.alive)then
      out%work=used;out%status=upper_source%status;out%source=upper_source;return
    endif
    if(rl<=0.or.rh>=0)return
    write(*,'(A,8ES27.17)')'ARRIVAL_SOURCE_UPPER ',hi,rh,z,upper_source%reference,upper_source%rate, &
      upper_source%old_excess,upper_source%young_excess,upper_source%cut
    alpha=config%sorptivity_alpha(1);age0=accepted%material_history%accepted_day-accepted%material_history%activation_begin_day(1)
    gamma=4*sqrt(.95d0)/10
    A=gamma*config%sorptivity_max(1)/(config%theta_s(1)-config%theta_r(1))**alpha
    phi_upper=A*upper_source%reference**alpha/(2*sqrt(age0))*(1+128*epsilon(1d0))
    hs=(.95d0+.12d0*(1+.04d0/.05d0-.5d0))/(.95d0+.12d0)
    qmin=(.95d0*(hs-1)+.12d0*(.04d0/.05d0)**2/2)*(1-128*epsilon(1d0))
    margin=qmin-(hi-1)*(.04d0/.05d0)*phi_upper/(2*age0)
    if(margin<=0.or.hi-1>=2*(alpha-.5d0)*age0/alpha)return
    do it=1,64
      if(hi-lo<=spacing(lo))exit
      mid=lo+(hi-lo)/2
      if(mid==lo.or.mid==hi)exit
      call event_value(mid,dmass,limit,used,rm,z,hs,r,alive)
      if(.not.alive)then
        out%work=used;out%status=r%status;out%source=r;return
      endif
      if(rm>0)then
        lo=mid;rl=rm
      else
        hi=mid;rh=rm
      endif
    enddo
    if(it>64)return
    call event_value(hi,dmass,limit,used,rh,z,hs,r,alive)
    out%work=used;out%source=r
    if(.not.alive)then
      out%status=r%status;return
    endif
    if(abs(rh)>2d-15)return
    out%valid=.true.;out%status=1;out%iterations=it;out%day=hi;out%duration=hi-1
    out%wet=z;out%lower_head=hs;out%matrix_amount=dmass;out%residual=rh;out%water_margin=margin
  end subroutine
    subroutine event_value(day,dmass,limit,used,res,z,hs,sr,alive)
      real(real64),intent(in)::day,dmass
      integer,intent(in)::limit
      integer,intent(inout)::used
      logical,intent(out)::alive
      real(real64),intent(out)::res,z,hs
      type(arrival_source_result_t),intent(out)::sr
      real(real64)::dt
      integer::remaining
      res=0;z=0;hs=0;alive=.true.
      if(limit-used<=4)then
        used=limit+1;sr=arrival_source_result_t();sr%status=2;alive=.false.;return
      endif
      used=used+4;dt=day-1
      z=(.04d0+(dt-dmass))/.05d0
      hs=(.95d0+.12d0*(1+z-.5d0))/(.95d0+.12d0)
      remaining=limit-used
      call evaluate_arrival_front_source(accepted,config,1,day,z,1d0,1.5d0,xn,wn,sr,remaining)
      used=used+sr%work_used
      if(.not.sr%valid)then
        alive=.false.;return
      endif
      res=dmass-dt*(.95d0*(hs-1)+sr%rate)
    end subroutine
end program
'''


def generated_probe():
    text=mixed.generated_probe();text=text[:text.index('  request%boundary%top_flux=.0864d0')]
    text=text.replace('program mixed_material_probe','program arrival_source_probe')
    text=text.replace('  implicit none','  use mod_macropore_arrival_source\n  implicit none',1)
    text=text.replace('  integer,parameter::n=2','  integer,parameter::n=2\n'+TYPES,1)
    return text+MAIN


def build(opt):
    assert PROBE.read_text()==generated_probe()
    component_build(opt,PROBE.name,'worker-science03-arrival-source',RAW)
    build_oracle(opt)


def build_oracle(opt):
    from run_science03 import COMPILER
    b=json.loads((RAW/(opt+'-build.json')).read_text());folder=Path(b['executable']).parent
    sources=[PROBE.parent/'science03_reference_gauss.f90',PROBE.parent/'science03_arrival_source_oracle.f90']
    exe=folder/'oracle.exe';r=command([COMPILER,'-'+opt,'-ffree-line-length-none',*sources,'-o',exe],folder)
    assert r['returncode']==0,r
    (RAW/(opt+'-oracle-build.json')).write_text(json.dumps(dict(recipe=r,executable=str(exe),executable_sha256=sha(exe),
        source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in sources}),indent=2)+'\n')


def route(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert b['complete'] and sha(b['executable'])==b['executable_sha256']
    path=RAW/(opt+'-input.txt');path.write_text((PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 -.5 .5\n')
    r=command([b['executable'],path,RAW],RAW)
    result=dict(native=r,input_sha256=sha(path),executable_sha256=b['executable_sha256'],host_event_admitted=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(r['stdout'],r['stderr'],flush=True);assert r['returncode']==0,r
    result['independent_audit']=audit(opt,path,r)
    result['status']='SELECTED_NATIVE_ARRIVAL_SOURCE_ROOT_DIAGNOSTIC_INDEPENDENT_PASS_HOST_EVENT_PENDING'
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')


def audit(opt,path,run):
    from science03_original_soil import Soil
    lines=[line.split() for line in run['stdout'].splitlines()]
    marker=lambda tag:next(line[1:] for line in lines if line[0]==tag)
    root=marker('ARRIVAL_SOURCE_ROOT');work,iterations=map(int,root[:2]);root=list(map(D,root[2:]))
    controls=marker('ARRIVAL_SOURCE_CONTROLS');controls=list(map(D,controls[3:]))
    whole=marker('ARRIVAL_SOURCE_WHOLE_PHI');whole=list(map(D,whole[1:]))
    bounds=list(map(D,marker('ARRIVAL_SOURCE_BOUNDS')))
    law=list(map(float,marker('ARRIVAL_SOURCE_WET_LAW')))
    assert work<=20000 and iterations<=64 and marker('ARRIVAL_SOURCE_BUDGET_RETRY_PASS')==['14922','14922','14554']
    qb=json.loads((RAW/(opt+'-oracle-build.json')).read_text());assert sha(qb['executable'])==qb['executable_sha256']
    for label,digest in qb['source_sha256'].items():assert sha(REPO/label)==digest
    source_path=Path(str(path)+'.context.txt');base=source_path.read_text().splitlines();nq=int(base[0].split()[2])
    frame=3+nq+2;geometry=frame+1;flow=frame+2
    actual=lambda text:[D.from_float(float(x)) for x in text.split()]
    with localcontext() as ctx:
        ctx.prec=75;B=lambda x:D.from_float(float(x));eps=D.from_float(sys.float_info.epsilon)
        F=B(.95);C=B(.05);E=D(12)/100;initial=B(law[2]);a,ab=map(B,law[:2])
        rational_dmass=F*ab*D('.5')/(1-a*D('.5'))
        # Literal default callback: the h>=0 corner returns the difference of
        # stored theta. The continuous-conductivity variant is not selected.
        dmass=F*(B(.405)-initial);assert abs(dmass-B(root[4]))<64*eps*dmass
        assert abs(rational_dmass-dmass)<D('2e-15')
        soil_receipt=json.loads((PREVIOUS.parent/'stable-retention-fit'/(opt+'-build.json')).read_text())
        soil=Soil(soil_receipt,1);assert B(soil.evaluate(-.5)[0])==initial and soil.evaluate(0.)[0]==.405
        assert actual(base[frame])[2]==initial
        native_day=float(root[0]);prev=math.nextafter(native_day,-math.inf)
        native_dm=float(root[4]);wet_at=lambda day:(.04+((day-1)-native_dm))/.05
        cases={'root':(native_day,float(root[2])),'previous':(prev,wet_at(prev)),
            'no-growth':(native_day,.04/.05),'whole-phi':(float(whole[0]),float(whole[1]))}
        uppers={float(row[1]):row[1:] for row in lines if row[0]=='ARRIVAL_SOURCE_UPPER'}
        for i,(day,row) in enumerate(sorted(uppers.items())):cases[f'upper{i}']=(day,float(row[2]))
        lower=float(next(row[1] for row in lines if row[0]=='ARRIVAL_SOURCE_LOWER'));cases['lower']=(lower,wet_at(lower))
        records={};qvalues={}
        for name,(day,wet) in cases.items():
            rows=list(base);header=actual(rows[1]);header[0]=B(day);rows[1]=' '.join(map(str,header))
            theta=actual(rows[frame]);theta[1]=B(day);rows[frame]=' '.join(map(str,theta))
            geom=actual(rows[geometry]);geom[-1]=B(wet);rows[geometry]=' '.join(map(str,geom))
            f=actual(rows[flow]);f[1]=B(wet);f[5]=C*B(wet);f[-1]=B(day)-1;rows[flow]=' '.join(map(str,f))
            p=RAW/f'{opt}-{name}-oracle-input.txt';p.write_text('\n'.join(rows)+'\n')
            r=command([qb['executable'],p],RAW)
            (RAW/f'{opt}-{name}-oracle.json').write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
            tok=r['stdout'].split();assert len(tok)==16 and int(tok[0])<=20000 and int(tok[1])<=64 and int(tok[2])<=256
            values=list(map(D,tok[3:]));qvalues[name]=values
            hsat=(F+E*(1+B(wet)-D('.5')))/(F+E)
            residual=dmass-(B(day)-1)*(F*(hsat-1)+values[4])
            records[name]=dict(input_sha256=sha(p),native=r,source=list(map(str,values)),
                independent_algebraic_sat_head=str(hsat),event_residual_cm=str(residual))
        q=qvalues['root']
        assert abs(B(root[6])-q[0])<128*eps*abs(q[0])
        assert abs(B(root[7])-q[1])<D('1e-20') and abs(B(root[8])-q[3])<D('1e-23')
        assert abs(B(root[5])-q[4])<16*eps*abs(q[4])+D('1e-23')
        assert abs(B(root[9])-q[5])<128*eps*(B(native_day)-1).sqrt()
        assert abs(B(controls[0])-q[6])<D('2e-19')
        assert bounds[3]<=q[10] and bounds[4]>=q[12] and bounds[5]<=q[11]
        assert abs(B(controls[1])-qvalues['no-growth'][4])<16*eps*abs(qvalues['no-growth'][4])
        assert abs(B(controls[2])-qvalues['no-growth'][0])<128*eps*abs(qvalues['no-growth'][0])
        assert abs(B(whole[3])-qvalues['whole-phi'][4])<16*eps*abs(qvalues['whole-phi'][4])
        assert abs(B(whole[5])-qvalues['whole-phi'][3])<D('1e-23')
        # Every mean/theory comparison uses literal real128 chronological
        # differences, independently of native log1p/expm1 divided differences.
        dt=B(native_day)-1;wet=B(root[2]);hsat=B(root[3]);face=F*(1-hsat)
        lower_rate=E*(1+wet-hsat-D('.5'))
        matrix=[dmass-dt*(-face+q[4]),-dt*(face+lower_rate)]
        water=actual(base[flow])[5];dw=water-B(.04)
        macro=dw-dt*(1-q[4]-lower_rate);inventory=dmass+dw-dt
        assert max(map(abs,[*matrix,macro,inventory]))<D('2e-15')
        assert D(records['previous']['event_residual_cm'])>0>D(records['root']['event_residual_cm'])
        assert D(records['lower']['event_residual_cm'])>0
        assert all(D(r['event_residual_cm'])<0 for name,r in records.items() if name.startswith('upper'))
        # Frozen-real uniqueness: old Phi can decrease no faster than
        # -Phi/(2*age); young max and signed lower pressure term increase.
        max_name=max((name for name in cases if name.startswith('upper')),key=lambda name:cases[name][0])
        upper_dt=B(cases[max_name][0])-1;oldwet=actual(base[geometry])[-2]
        alpha=actual(base[1])[9];normal=actual(base[1])[6]-actual(base[1])[7]
        gamma=4*(1-C).sqrt()/10;A=gamma*B(2.129973435840454)/normal**alpha
        hmin=(F+E*(1+oldwet-D('.5')))/(F+E)
        qmin=F*(hmin-1)+E*oldwet*oldwet/2
        phi_upper=A*qvalues[max_name][0]**alpha/2
        uniqueness=qmin-upper_dt*oldwet*phi_upper/2
        assert uniqueness>0 and upper_dt<2*(alpha-D('.5'))/alpha
        return dict(status='INDEPENDENT_REAL128_SOURCE_BOUND_CONTROLS_AND_SELECTED_ROOT_PASS',
            cases=records,independent_constitutive_increment_cm=str(dmass),
            actual_increment_branch='DEFAULT_ORIGINAL_H0_CORNER_STORED_THETA_DIFFERENCE',
            independent_unrounded_rational_increment_cm=str(rational_dmass),
            rational_minus_discrete_increment_cm=str(rational_dmass-dmass),
            matrix_residual_cm=list(map(str,matrix)),macro_residual_cm=str(macro),inventory_cm=str(inventory),
            frozen_real_water_derivative_margin=str(uniqueness),
            adjacent_native_day_bracket=[str(B(prev)),str(B(native_day))],
            scope='Selected static-prefix discrete end-state arrival source and scalar reduction; finite real128 quadrature/controls and frozen-real monotonicity, not formal IEEE/quadrature/global field proof. No event host publication.')


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    elif sys.argv[2]=='oracle':build_oracle(sys.argv[1])
    else:route(sys.argv[1])
