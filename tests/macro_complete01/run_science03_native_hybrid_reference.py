"""Independent continuous-time native-soil Darcy ODE/DAE reference."""
import json
from pathlib import Path
import time
import sys
from science03_original_soil import Soil
from run_science03_native_root import RAW as PARENT,OUT
from run_science03_native_hybrid import RAW


def reference(soil,tolerance):
    A=.2;R=.05;kv=.001;Hb=.5;geometry=.0001;Ms=soil.theta_s
    M0=soil.evaluate(-100.)[0];Ks=soil.evaluate(0.)[1]
    y=(M0,0.,0.);t=0.;step=.01;sat=False;event=None;rhs_calls=0
    def rhs(state,saturated):
        nonlocal rhs_calls
        rhs_calls+=1
        if rhs_calls>40000:raise RuntimeError('Independent native reference RHS budget')
        m,z,b=state
        if saturated:
            k=geometry*Ks;head=(kv*Hb+k*z*z/2)/(kv+k*z)
        else:
            if m>=Ms:head=0.;conductivity=Ks
            else:head,conductivity=soil.from_theta(m)
            factor=1-(1-soil.parallel)*(max(0.,Ms-m)/(Ms-soil.theta_r))**.5
            k=geometry*conductivity*factor
        j=k*(z*z/2-head*z);v=kv*(Hb-head)
        return (0. if saturated else v+j),(R-j)/A,v
    def rk(state,dt,saturated):
        k1=rhs(state,saturated)
        k2=rhs(tuple(a+dt*b/2 for a,b in zip(state,k1)),saturated)
        k3=rhs(tuple(a+dt*b/2 for a,b in zip(state,k2)),saturated)
        k4=rhs(tuple(a+dt*b for a,b in zip(state,k3)),saturated)
        return tuple(a+dt*(b+2*c+2*d+e)/6 for a,b,c,d,e in zip(state,k1,k2,k3,k4))
    accepted=rejected=0;mass_error=0.
    while t<3.:
        dt=min(step,3.-t)
        full=rk(y,dt,sat);half=rk(y,dt/2,sat);fine=rk(half,dt/2,sat)
        error=max(abs(full[0]-fine[0]),A*abs(full[1]-fine[1]),abs(full[2]-fine[2]))/15
        if error>tolerance:
            rejected+=1;step=dt*max(.1,.8*(tolerance/error)**.2);continue
        if not sat and fine[0]>=Ms:
            lo,hi=0.,dt
            for _ in range(64):
                mid=(lo+hi)/2
                at=rk(rk(y,mid/2,False),mid/2,False)
                if at[0]<Ms:lo=mid
                else:hi=mid
                if hi-lo<1e-12 and abs(at[0]-Ms)<2e-15:break
            else:raise RuntimeError('Independent native event localization budget')
            tau=mid;event=t+tau
            y=rk((Ms,at[1],at[2]),dt-tau,True);sat=True
        else:y=fine
        t+=dt;accepted+=1
        mass_error=max(mass_error,abs(y[0]+A*y[1]-M0-R*t-y[2]))
        step=dt*(2 if error==0 else min(2.,max(.5,.9*(tolerance/error)**.2)))
    assert mass_error<2e-14 and sat
    return dict(tolerance=tolerance,matrix=y[0],level=y[1],boundary=y[2],event_time=event,
                rhs_calls=rhs_calls,accepted=accepted,rejected=rejected,max_mass_error=mass_error)


def run(saved=False):
    start=time.monotonic()
    if saved:rows=json.loads((RAW/'continuous-reference.json').read_text())['controls']
    else:
        soil=Soil(json.loads((PARENT/'soil-build-O2.json').read_text()),1)
        rows=[reference(soil,tolerance) for tolerance in (1e-10,2.5e-11)]
    assert abs(rows[0]['event_time']-rows[1]['event_time'])<5e-6
    assert abs(rows[0]['level']-rows[1]['level'])<2e-8
    source=json.loads((RAW/'O2-s0.0-n32-qualification.json').read_text())
    refinement=[]
    for n in (32,64,128):
        current=json.loads((RAW/f'O2-s0.0-n{n}-qualification.json').read_text())
        refinement.append(dict(steps=n,event_error=abs(current['events'][0]['time']-rows[-1]['event_time']),
                               level_error=abs(current['end']['level']-rows[-1]['level'])))
    assert all(a['event_error']>b['event_error'] and a['level_error']>b['level_error'] for a,b in zip(refinement,refinement[1:]))
    assert refinement[-1]['level_error']<1e-4
    report=dict(scope='Independent adaptive explicit RK4/continuous-time saturation reference calling actual native soil functions and bounded moisture inverse. Darcy-only, no cohort solver or interval root selection reused.',
                controls=rows,implicit32_event_error=abs(source['events'][0]['time']-rows[-1]['event_time']),
                implicit32_level_error=abs(source['end']['level']-rows[-1]['level']),
                implicit_time_refinement=refinement,reference_reused=saved,
                limit='Convergent selected time grids, not a fully time-converged original application or a production time-accuracy claim.',
                seconds=time.monotonic()-start)
    assert report['seconds']<20
    (OUT/'SCIENCE03_NATIVE_HYBRID_CONTINUOUS_REFERENCE.json').write_text(json.dumps(report,indent=2)+'\n')
    (RAW/'continuous-reference.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))


if __name__=='__main__':run(len(sys.argv)>1 and sys.argv[1]=='assess-saved')
