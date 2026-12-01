"""Analytic/event-RK reference and transaction controls for saturation composition."""
from dataclasses import asdict,replace
import hashlib
import json
import math
from pathlib import Path
import time

from science03_contact_memory import Parameters,encoded
from science03_coupled_path import Store,Policy,WorkLimit
from science03_saturation_event import Model

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'integration/macro-complete01'
RAW=Path('C:/Users/Veldh012/SWAP5-work/01a1d419-6607-7c12-b0dc-f8ae427e8330-3bef53d8/science03-saturation-transition')


def reference(n):
    # Independent continuous Darcy-only ODE/DAE, explicit RK4 and event bisection.
    M0=.35;Ms=.4;A=.2;R=.05;kv=.1;kl=.04;Hb=.5;C=.1
    y=(M0,0.,0.);sat=False;event=None;dt=1/n
    def rhs(state,saturated):
        m,z,b=state
        h=(kv*Hb+kl*z*z/2)/(kv+kl*z) if saturated else (m-Ms)/C
        j=kl*(z*z/2-h*z);v=kv*(Hb-h)
        return (0. if saturated else v+j),(R-j)/A,v
    def rk(state,step,saturated):
        k1=rhs(state,saturated)
        k2=rhs(tuple(a+step*b/2 for a,b in zip(state,k1)),saturated)
        k3=rhs(tuple(a+step*b/2 for a,b in zip(state,k2)),saturated)
        k4=rhs(tuple(a+step*b for a,b in zip(state,k3)),saturated)
        return tuple(a+step*(b+2*c+2*d+e)/6 for a,b,c,d,e in zip(state,k1,k2,k3,k4))
    mass_error=0.
    for j in range(n):
        trial=rk(y,dt,sat)
        if not sat and trial[0]>=Ms:
            lo,hi=0.,dt
            for _ in range(60):
                mid=(lo+hi)/2;at=rk(y,mid,False)
                if at[0]<Ms:lo=mid
                else:hi=mid
                if hi-lo<1e-14:break
            tau=(lo+hi)/2;at=rk(y,tau,False)
            assert abs(at[0]-Ms)<2e-15
            y=rk((Ms,at[1],at[2]),dt-tau,True);sat=True;event=j*dt+tau
        else:y=trial
        mass_error=max(mass_error,abs(y[0]+A*y[1]-M0-R*(j+1)*dt-y[2]))
    assert mass_error<2e-14
    return dict(steps=n,matrix=y[0],level=y[1],boundary=y[2],event_time=event,max_mass_error=mass_error)


def trajectory(model,n,label):
    state=model.initial();events=[];trace=[]
    for j in range(n):
        state,info=model.advance(state,(j+1)/n)
        events+=info['events'];trace.append(dict(state=asdict(state),diagnostics=info,pressure=model.pressure(state)))
    assert len(events)==1 and state.phase=='SATURATED'
    (RAW/(label+'.bin')).write_bytes(model.native(state))
    (RAW/(label+'.json')).write_text(json.dumps(trace,indent=2))
    return state,events[0]


def run():
    start=time.monotonic();RAW.mkdir(exist_ok=True)
    boundary_model=Model(Parameters(smax=0.),lateral=0.)
    exact_time=math.log(2.);boundary_rows=[]
    for n in (8,16,32,64,128,256):
        s,event=trajectory(boundary_model,n,'boundary-'+str(n))
        boundary_rows.append(dict(steps=n,event_time=event['time'],event_error=abs(event['time']-exact_time),
                                  macro_error=abs(boundary_model.area*s.level-.05)))
    assert all(a['event_error']>b['event_error'] for a,b in zip(boundary_rows,boundary_rows[1:]))
    assert boundary_rows[-1]['event_error']<.002
    refs=[reference(n) for n in (512,2048)]
    assert abs(refs[0]['event_time']-refs[1]['event_time'])<2e-9
    darcy=Model(Parameters(smax=0.));darcy_rows=[]
    for n in (16,32,64,128,256):
        s,e=trajectory(darcy,n,'darcy-'+str(n))
        darcy_rows.append(dict(steps=n,event_time=e['time'],event_error=abs(e['time']-refs[-1]['event_time']),
                               level=s.level,level_error=abs(s.level-refs[-1]['level'])))
    assert all(a['event_error']>b['event_error'] for a,b in zip(darcy_rows,darcy_rows[1:]))
    assert darcy_rows[-1]['level_error']<5e-5,darcy_rows[-1]
    nonlinear=Model();nonlinear_rows=[]
    for n in (16,32,64,128):
        s,e=trajectory(nonlinear,n,'sorption-'+str(n))
        assert e['right_head']>0 and e['left_head']==0 and e['stock_jump']==0
        nonlinear_rows.append(dict(steps=n,event_time=e['time'],level=s.level,pressure=nonlinear.pressure(s),
                                   event_balance=e['event_balance_residual']))
    gaps=[abs(a['level']-b['level']) for a,b in zip(nonlinear_rows,nonlinear_rows[1:])]
    assert all(a>b for a,b in zip(gaps,gaps[1:])),gaps
    # Own restart before and after the event; same physical time grid, no replay.
    native_checks=[]
    for checkpoint_time in (.5,.8):
        warm=Store(nonlinear)
        prefix=(.125,.25,.375,.5) if checkpoint_time==.5 else (.125,.25,.375,.5,.625,.75,.8)
        for end in prefix:warm.commit(warm.propose(end))
        assert warm.state.phase==('UNSATURATED' if checkpoint_time==.5 else 'SATURATED')
        before=nonlinear.native(warm.state);name='native-'+str(checkpoint_time)
        (RAW/(name+'-checkpoint.bin')).write_bytes(before)
        cold=Store(nonlinear,nonlinear.restore(before))
        if checkpoint_time==.5:
            failed=Store(nonlinear,nonlinear.restore(before))
            try:failed.propose(1.,Policy(max_evaluations=1))
            except WorkLimit as error:refusal=str(error)
            else:raise AssertionError('Expected genuine event work refusal')
            assert nonlinear.native(failed.state)==before
            refused_bytes=nonlinear.native(failed.state)
            retry=failed;direct=Store(nonlinear,nonlinear.restore(before))
            retry.commit(retry.propose(.55));direct.commit(direct.propose(.55))
            assert nonlinear.native(retry.state)==nonlinear.native(direct.state)
            rejected=Store(nonlinear,nonlinear.restore(before));proposal=rejected.propose(.55)
            rejected.reject(proposal)
            try:rejected.commit(proposal)
            except ValueError:pass
            else:raise AssertionError('Explicitly rejected event proposal reused')
            assert nonlinear.native(rejected.state)==before
            for label,payload in [('before',before),('refused',refused_bytes),('retry',nonlinear.native(retry.state)),('direct',nonlinear.native(direct.state)),('explicit-reject',nonlinear.native(rejected.state))]:
                (RAW/(label+'.bin')).write_bytes(payload)
        for end in ((.6,.7,.8,1.) if checkpoint_time==.5 else (.9,1.)):
            warm.commit(warm.propose(end));cold.commit(cold.propose(end))
            assert nonlinear.native(warm.state)==nonlinear.native(cold.state)
        for label,s in [('warm',warm.state),('cold',cold.state)]: (RAW/(name+'-'+label+'.bin')).write_bytes(nonlinear.native(s))
        native_checks.append(dict(checkpoint_time=checkpoint_time,checkpoint_phase=nonlinear.restore(before).phase,exact_payload=True))
    # Checksum alone cannot make a wrong phase or ledger a physically valid state.
    sample=(RAW/'native-0.8-checkpoint.bin').read_bytes();refusals={}
    for label,field,value in [('phase','phase','UNSATURATED'),('boundary','boundary',.8)]:
        doc=json.loads(sample[40:]);doc['state'][field]=value;body=encoded(doc)
        payload=b'S3E00001'+hashlib.sha256(body).digest()+body
        try:nonlinear.restore(payload)
        except ValueError as error:refusals[label]=str(error)
        else:raise AssertionError(label)
    report=dict(scope='One matrix/reservoir and material-wall history through explicit saturation and positive-pressure DAE. Manufactured constant lateral conductance/linear retention and fixed boundary; not original day65/66 qualification.',
                source_sha256=hashlib.sha256((Path(__file__).parent/'science03_saturation_event.py').read_bytes()).hexdigest(),
                boundary_analytic_event=exact_time,boundary_refinement=boundary_rows,
                independent_Darcy_RK4=refs,Darcy_refinement=darcy_rows,variable_sorption_refinement=nonlinear_rows,
                native_checks=native_checks,real_work_refusal=refusal,direct_smaller_retry_exact=True,
                same_failed_store_smaller_retry=True,completed_proposal_rejection_exact=True,
                native_forgery_refusals=refusals,production_changes=False,seconds=time.monotonic()-start)
    assert report['seconds']<20
    (OUT/'SCIENCE03_SATURATION_EVENT_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('boundary_refinement','Darcy_refinement','variable_sorption_refinement')}))


if __name__=='__main__':run()
