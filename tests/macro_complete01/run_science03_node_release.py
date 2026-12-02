"""One actual known-boundary cell release with another cell remaining saturated."""
import json
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
import run_science03_mixed_material as mixed
from run_science03 import REPO,COMPILER,command,sha
from run_science03_fmr_material import RAW as PREVIOUS
from run_science03_saturated_material import build as component_build
from science03_original_soil import Soil

RAW=PREVIOUS.parent/'node-release-native';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).parent/'science03_node_release_probe.f90'


def generated_probe():
    text=mixed.generated_probe().replace('program mixed_material_probe','program node_release_probe')
    text=text.replace('  integer::mode',
        '  type(pooled_material_provider_t),target::ordinary_provider\n  type(pooled_material_workspace_t),target::ordinary_work\n  integer::mode')
    text=text.replace('[.false.,.true.],accepted,closed)','[.true.,.true.],accepted,closed)')
    text=text.replace('if(node==2)f%theta_begin=.404d0','if(node>0)f%theta_begin=.404d0')
    text=text.replace('request%boundary%top_flux=.0864d0;request%boundary%bottom_flux=-.096d0',
        'request%boundary%top_flux=.0384d0+1d-4;request%boundary%bottom_flux=-.036d0')
    start=text.index('  call build_macropore_active_continuation_candidate(',text.index('  call export_stage(1,direct)'))
    end=text.index('  cap=direct%work_used-1',start);text=text[:start]+text[end:]
    text=text.replace('  call export_stage(1,direct)\n', '''  call export_stage(1,direct)
  call open_macropore_absorption_epochs(accepted,config,request%base_state%pressure_head, &
    request%base_state%water_content,[.true.,.false.],active,closed)
  if(.not.closed%valid.or.closed%opened_nodes/=1)error stop 'single opening control'
  call execute_pooled_material_step(solver,fresh,request,active,geometry,config,1d0,[1.5d0,1.5d0], &
    [.33d0,.33d0],xn,wn,large,saturated=sat)
  if(.not.large%valid.or..not.large%macro%same_values(direct%macro))error stop 'explicit opened branch replay'
  if(any(transfer(large%matrix%candidate_state%pressure_head,[0_int64],n)/= &
    transfer(direct%matrix%candidate_state%pressure_head,[0_int64],n)))error stop 'opened replay matrix'
  if(direct%work_used/=ordinary_work%work_used+closed%work_used+large%work_used)error stop 'shared release work accounting'
  write(*,'(A,4I8)')'NODE_RELEASE_SHARED_WORK ',ordinary_work%work_used,closed%work_used,large%work_used,direct%work_used
''')
    text=text.replace('  sat%swsep=1\n', '''  small=request;small%base_state%pressure_head(1)=1d-3
  call advance(small,workspace,rejected)
  if(rejected%valid.or.rejected%macro%ready().or.rejected%release_activated)error stop 'positive head opened as known h0'
  if(trim(rejected%failure_stage)/='saturated-phase-boundary')error stop 'positive-head actual SAT refusal'
  print '(A)','NODE_RELEASE_POSITIVE_HEAD_NOT_OPENED'
  sat%swsep=1
''',1)
    text=text.replace('  before=request\n  call advance(request,workspace,direct)', '''  before=request
  call ordinary_provider%configure(accepted,geometry,config,request,1d0,[1.5d0,1.5d0],[.33d0,.33d0], &
    xn,wn,ordinary_work,ok,saturated=sat)
  if(.not.ok)error stop 'ordinary SAT setup'
  big=request;big%physical%macropore_active=.true.;big%evaluation%macropore=>ordinary_provider
  call solver%solve(big,workspace,large%matrix)
  if(.not.ordinary_work%failed.or.trim(ordinary_work%failure_stage)/='saturated-phase-boundary') &
    error stop 'ordinary real SAT boundary refusal missing'
  write(*,*)'NODE_RELEASE_ORDINARY_REFUSAL ',ordinary_work%work_used,ordinary_work%failure_stage
  if(.not.accepted%same_values(snapshot))error stop 'ordinary refusal changed owner'
  call advance(request,workspace,direct)
  if(.not.direct%release_activated)error stop 'selected upper release not reported' ''')
    text=text.replace('out%macro%material_history%activation_epoch/=[1_int64,0_int64]',
        'out%macro%material_history%activation_epoch/=[2_int64,0_int64]')
    # An initial Ernst trial is all SAT. Its real failed attempt consumes work
    # before the newly mixed Ernst branch correctly refuses configuration.
    text=text.replace("rejected%macro%ready().or.rejected%source_evaluations/=0)error stop 'undefined mixed Ernst zone'",
        "rejected%macro%ready())error stop 'undefined mixed Ernst zone'")
    return text.replace('MIXED_','NODE_RELEASE_')


def build(opt):
    assert PROBE.read_text()==generated_probe()
    component_build(opt,PROBE.name,'worker-science03-node-release',RAW)
    b=json.loads((RAW/(opt+'-build.json')).read_text());folder=Path(b['executable']).parent
    sources=[PROBE.parent/'science03_reference_gauss.f90',PROBE.parent/'science03_growing_exchange_oracle.f90']
    exe=folder/'oracle.exe';r=command([COMPILER,'-'+opt,'-ffree-line-length-none',*sources,'-o',exe],folder)
    assert r['returncode']==0,r
    (RAW/(opt+'-oracle-build.json')).write_text(json.dumps(dict(recipe=r,executable=str(exe),executable_sha256=sha(exe),
        source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in sources}),indent=2)+'\n')


def route(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert b['complete'] and sha(b['executable'])==b['executable_sha256']
    path=RAW/(opt+'-input.txt');path.write_text((PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 0 1\n')
    r=command([b['executable'],path,RAW],RAW)
    result=dict(native=r,input_sha256=sha(path),executable_sha256=b['executable_sha256'])
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(r['stdout'],r['stderr'],flush=True);assert r['returncode']==0,r
    result['independent_audits']=audit(opt,path,r)
    result.update(status='NATIVE_SINGLE_NODE_RELEASE_SOURCE_INVENTORY_ROLLBACK_RETRY_PASS',
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')


def audit(opt,path,run):
    qb=json.loads((RAW/(opt+'-oracle-build.json')).read_text());assert sha(qb['executable'])==qb['executable_sha256']
    soil=Soil(json.loads((PREVIOUS.parent/'stable-retention-fit'/(opt+'-build.json')).read_text()),1)
    stages=[line.split() for line in run['stdout'].splitlines() if line.startswith('RELEASE_STAGE')]
    assert len(stages)==2 and 'NODE_RELEASE_ORDINARY_REFUSAL' in run['stdout'] and 'NODE_RELEASE_RETRY_PASS' in run['stdout']
    with localcontext() as ctx:
        ctx.prec=75;B=lambda x:D.from_float(float(x));F=B(.95);C=B(.05);dt=D(2)**(-20)
        parent_theta=[B(.405)]*2;parent_water=list(map(B,[.04,.05]));top=B(.0384+1e-4);bottom=B(-.036);audits=[]
        for line in stages:
            stage,work=map(int,line[1:3]);v=list(map(B,line[3:]));assert work<=20000
            h=v[:2];theta=v[2:4];water=v[4:6];flux=v[6:8];T=v[8:10]
            assert h[0]<0<h[1] and T[1]==0 and theta[1]==B(.405)
            assert all(B(soil.evaluate(float(h[i]))[0])==theta[i] for i in range(2))
            p=Path(str(path)+f'.stage{stage}-node1.txt');r=command([qb['executable'],p,'old-max'],RAW)
            (RAW/f'{opt}-stage{stage}-oracle.json').write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
            tok=r['stdout'].splitlines()[0].split();assert int(tok[0])<=20000
            active=D(tok[7]);assert abs(T[0]-D(tok[2]))<D('1e-28')
            sat=B(.12)*(sum(water)/C-h[1]-D('.5'));rates=[active,sat];face=F*(h[0]-h[1]+1)
            mr=[F*(theta[0]-parent_theta[0])-dt*(-top-face+active),-dt*(bottom+face+sat)]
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
    else:route(sys.argv[1])
