"""One original-soil fixed mixed-phase native owner; no interior event/field period."""
import json
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_fmr_material import RAW as PREVIOUS
from run_science03_saturated_material import build as component_build
from science03_original_soil import Soil

RAW=PREVIOUS.parent/'mixed-material-native';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).parent/'science03_mixed_material_probe.f90'

MAIN='''
  request%boundary%top_flux=.0864d0;request%boundary%bottom_flux=-.096d0
  if(mode==2)then
    request%boundary%top_flux=0;request%boundary%bottom_flux=.0336d0
  endif
  before=request
  call advance(request,workspace,direct)
  write(*,*)'MIXED_STATUS ',direct%valid,direct%work_used,direct%failure_stage
  if(.not.direct%valid)error stop 'native mixed first step'
  if(.not.accepted%same_values(snapshot))error stop 'mixed mutated parent'
  call check_phase(direct)
  call export_stage(1,direct)
  call build_macropore_active_continuation_candidate(accepted,request%base_state%water_content, &
    direct%matrix%candidate_state%water_content,geometry,direct%macro%water_domain_cp,parameters%z,parameters%dz, &
    direct%macro%material_history%accepted_day,config,active,view,heads,candidate_report)
  if(candidate_report%valid.or.active%ready())error stop 'implicit mixed builder reinterpretation'
  call build_macropore_active_continuation_candidate(accepted,request%base_state%water_content, &
    direct%matrix%candidate_state%water_content,geometry,direct%macro%water_domain_cp,parameters%z,parameters%dz, &
    direct%macro%material_history%accepted_day,config,active,view,heads,candidate_report,allow_inactive_saturated=.true.)
  if(.not.candidate_report%valid.or..not.active%same_values(direct%macro))error stop 'explicit mixed builder owner'
  cap=direct%work_used-1
  call advance(request,workspace,rejected,cap)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%work_used/=cap+1)error stop 'mixed late budget refusal'
  if(.not.accepted%same_values(snapshot))error stop 'mixed budget rollback'
  small=request;small%step_duration=request%step_duration/2
  call advance(small,workspace,retry);call advance(small,fresh,rejected)
  if(.not.retry%valid.or..not.rejected%valid)error stop 'mixed smaller retry'
  if(.not.retry%macro%same_values(rejected%macro))error stop 'mixed smaller macro'
  if(any(transfer(retry%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'mixed smaller heads'
  write(*,'(A,2I8)')'MIXED_RETRY_PASS ',cap,retry%work_used
  call execute_pooled_material_step(solver,workspace,request,accepted,geometry,config,1d0, &
    [1.5d0,1.5d0],[.33d0,.33d0],xn,wn,rejected)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%source_evaluations/=0)error stop 'missing mixed SAT config'
  sat%swsep=1
  call advance(request,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%source_evaluations/=0)error stop 'undefined mixed Ernst zone'
  sat%swsep=0
  small=request;small%base_state%pressure_head(2)=-.1d0
  call advance(small,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready())error stop 'wrong mixed SAT head'
  small=request;small%base_state%water_content(2)=.404d0
  call advance(small,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready())error stop 'wrong mixed SAT theta'
  ! A separately reconstructed valid prescribed perched owner must refuse
  ! at topology configuration, not merely fail ready()/tuple validation.
  small=request;small%base_state%pressure_head=[.5d0,-16000d0]
  call hyd%evaluate(small%base_state%pressure_head,small%base_state%water_content,k,capacity,dk)
  if((.405d0-small%base_state%water_content(2))*parameters%dz(2)<=.1d0) &
    error stop 'perched fixture lacks original critical undersaturation'
  active=accepted
  associate(h=>active%material_history)
    h%schema=1;h%activation_epoch=1;h%activation_begin_day=1d0-2d0**(-20);h%common_reference=0
    deallocate(h%closed_epochs);allocate(h%closed_epochs(0))
    do i=1,n
      h%frames(i)%activation_epoch=1;h%frames(i)%begin_day=h%activation_begin_day(i)
      h%frames(i)%theta_begin=small%base_state%water_content(i)
      h%frames(i)%theta_end=small%base_state%water_content(i)
      if(i==1)h%frames(i)%theta_begin=.404d0
    enddo
    do i=1,n
      call evaluate_history_reference(h,config,i,1d0,2d-15,reference)
      if(.not.reference%valid)error stop 'perched fixture reference'
      h%common_reference(i)=reference%reference
    enddo
  end associate
  if(.not.active%ready())error stop 'perched active fixture ready'
  call close_macropore_absorption_epochs(active,config,small%base_state%pressure_head,small%base_state%water_content, &
    [.true.,.false.],decoded,closed)
  if(.not.closed%valid.or..not.decoded%ready())error stop 'perched fixture closure'
  call execute_pooled_material_step(solver,workspace,small,decoded,geometry,config,1d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,rejected,saturated=sat)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%source_evaluations/=0)error stop 'perched mapping guessed'
  print '(A)','MIXED_VALID_PERCHED_OWNER_REFUSED'
  big=request;big%step_duration=.1d0
  call advance(big,workspace,rejected)
  write(*,*)'MIXED_LARGE_REFUSAL ',rejected%work_used,rejected%failure_stage
  if(rejected%valid.or.rejected%macro%ready())error stop 'missing real mixed capacity rejection'
  call advance(request,workspace,rejected)
  if(.not.rejected%valid.or..not.rejected%macro%same_values(direct%macro))error stop 'mixed configuration rollback'
  if(.not.accepted%same_values(snapshot))error stop 'mixed controls mutated owner'
  print '(A)','MIXED_REFUSAL_CONTROLS_PASS'
  call encode_macropore_material_words(direct%macro,words,ok)
  if(.not.ok)error stop 'mixed codec encode'
  call decode_macropore_material_words(words,decoded,ok)
  if(.not.ok.or..not.decoded%same_values(direct%macro))error stop 'mixed codec decode'
  accepted=direct%macro;request%base_state=direct%matrix%candidate_state;snapshot=accepted
  call advance(request,workspace,continued)
  accepted=decoded
  call advance(request,fresh,rejected)
  if(.not.continued%valid.or..not.rejected%valid)error stop 'mixed own continuation'
  if(.not.continued%macro%same_values(rejected%macro))error stop 'mixed decoded continuation'
  if(any(transfer(continued%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(rejected%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'mixed continuation heads'
  call check_phase(continued)
  call export_stage(2,continued)
contains
  subroutine check_phase(out)
    type(pooled_material_step_t),intent(in)::out
    if(out%matrix%candidate_state%pressure_head(1)>=0.or.out%matrix%candidate_state%pressure_head(2)<0) &
      error stop 'mixed candidate phase'
    if(any(out%macro%material_history%activation_epoch/=[1_int64,0_int64]))error stop 'mixed epoch changed'
    if(out%macro%material_history%common_reference(2)/=0.or. &
       out%macro%material_history%activation_begin_day(2)/=0)error stop 'phantom mixed SAT clock'
    if(any(out%macro%material_history%closed_epochs%reference/=snapshot%material_history%closed_epochs%reference)) &
      error stop 'mixed closed history changed'
  end subroutine
'''


def generated_probe():
    text=(PROBE.parent/'science03_release_material_probe.f90').read_text()
    prefix=text[:text.index('  call activation_controls()')]
    prefix=prefix.replace('program release_material_probe','program mixed_material_probe')
    prefix=prefix.replace('  integer::mode','  type(material_candidate_report_t)::candidate_report\n  integer::mode')
    prefix=prefix.replace('f%theta_begin=.404d0;f%theta_end=.405d0',
        'f%theta_begin=request%base_state%water_content(node);f%theta_end=f%theta_begin\n        if(node==2)f%theta_begin=.404d0')
    prefix=prefix.replace('[.true.,.true.],accepted,closed)','[.false.,.true.],accepted,closed)')
    prefix=prefix.replace('  accepted%icp_bottom_domain=n;',
        '  if(mode==2)accepted%water_domain_cp=reshape([0d0,.04d0],[1,n])\n  accepted%icp_bottom_domain=n;')
    prefix=prefix.replace('sat%swsep=mode;','sat%swsep=0;')
    export=text[text.index('  subroutine export_stage('):text.index('  subroutine diagnose_follow()')]
    advance=text[text.index('  subroutine advance('):].replace('end program','end program',1)
    return prefix+MAIN+export+advance


def build(opt):
    assert PROBE.read_text()==generated_probe()
    component_build(opt,PROBE.name,'worker-science03-mixed-material',RAW)
    b=json.loads((RAW/(opt+'-build.json')).read_text());folder=Path(b['executable']).parent
    sources=[PROBE.parent/'science03_reference_gauss.f90',PROBE.parent/'science03_growing_exchange_oracle.f90']
    exe=folder/'oracle.exe';r=command([COMPILER,'-'+opt,'-ffree-line-length-none',*sources,'-o',exe],folder)
    assert r['returncode']==0,r
    (RAW/(opt+'-oracle-build.json')).write_text(json.dumps(dict(recipe=r,executable=str(exe),executable_sha256=sha(exe),
        source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in sources}),indent=2)+'\n')


def route(opt,case=0):
    case=int(case);assert case in (0,2)
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert b['complete'] and sha(b['executable'])==b['executable_sha256']
    tag=opt+('-dry' if case else '')
    path=RAW/(tag+'-input.txt');path.write_text((PREVIOUS/(opt+'-fmr-input.txt')).read_text()+f'{case} -.5 .5\n')
    r=command([b['executable'],path,RAW],RAW)
    result=dict(native=r,input_sha256=sha(path),executable_sha256=b['executable_sha256'])
    (RAW/(tag+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(r['stdout'],r['stderr'],flush=True);assert r['returncode']==0,r
    result['independent_audits']=audit(opt,path,r,case)
    result.update(status='NATIVE_FIXED_MIXED_PHASE_SOURCE_INVENTORY_ROLLBACK_RETRY_PASS',
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(tag+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')


def audit(opt,path,run,case=0):
    qb=json.loads((RAW/(opt+'-oracle-build.json')).read_text());assert sha(qb['executable'])==qb['executable_sha256']
    soil=Soil(json.loads((PREVIOUS.parent/'stable-retention-fit'/(opt+'-build.json')).read_text()),1)
    stages=[line.split() for line in run['stdout'].splitlines() if line.startswith('RELEASE_STAGE')]
    assert len(stages)==2 and 'MIXED_RETRY_PASS' in run['stdout'] and 'MIXED_REFUSAL_CONTROLS_PASS' in run['stdout']
    with localcontext() as ctx:
        ctx.prec=75;B=lambda x:D.from_float(float(x));F=B(.95);C=B(.05);dt=D(2)**(-20)
        parent_theta=list(map(B,[soil.evaluate(-.5)[0],.405]));parent_water=list(map(B,[0.,.04] if case else [.04,.05]));audits=[]
        top,bottom=map(B,[0.,.0336] if case else [.0864,-.096])
        for line in stages:
            stage,work=map(int,line[1:3]);v=list(map(B,line[3:]));assert work<=20000
            h=v[:2];theta=v[2:4];water=v[4:6];flux=v[6:8];T=v[8:10]
            assert T[1]==0 and theta[1]==B(.405) and all(B(soil.evaluate(float(h[i]))[0])==theta[i] for i in range(2))
            p=Path(str(path)+f'.stage{stage}-node1.txt');r=command([qb['executable'],p,'old-max'],RAW)
            (RAW/f'{opt}{"-dry" if case else ""}-stage{stage}-oracle.json').write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
            tok=r['stdout'].splitlines()[0].split();assert int(tok[0])<=20000
            active=D(tok[7]);assert abs(T[0]-D(tok[2]))<D('1e-18')
            wet=water[1]/C;hp=sum(water)/C
            sat=B(.12)*((hp-h[1])*wet-wet*wet/2)-B(.24)*(1-wet)*h[1]
            rates=[active,sat];face=F*(h[0]-h[1]+1)
            mr=[F*(theta[0]-parent_theta[0])-dt*(-top-face+rates[0]),
                F*(theta[1]-parent_theta[1])-dt*(bottom+face+rates[1])]
            dw=sum(water)-sum(parent_water);macro=dw-dt*(1-sum(rates));inventory=F*(sum(theta)-sum(parent_theta))+dw-dt*(1+bottom-top)
            assert max(map(abs,[*mr,macro,inventory]))<D('2e-15')
            assert max(abs(flux[i]-rates[i]) for i in range(2))<D('2e-16')
            audits.append(dict(stage=stage,work=work,rates=list(map(str,rates)),matrix_residual_cm=list(map(str,mr)),
                macro_residual_cm=str(macro),inventory_cm=str(inventory),oracle=r,
                capsule_sha256=sha(str(path)+f'.stage{stage}.macro.bin')))
            parent_theta=theta;parent_water=water
    return audits


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1],0 if sys.argv[2]=='route' else sys.argv[2])
