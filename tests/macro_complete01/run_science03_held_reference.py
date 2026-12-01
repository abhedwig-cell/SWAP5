"""Independent continuous-time stock/history ODE; no interval owner imports."""
import json
import math
from pathlib import Path
import sys
import time
from science03_original_soil import Soil
from run_science03_held_geometry import RAW,SOILS
from run_science03 import RECORD,command


def reference(tol):
    begin=time.monotonic()
    soil=Soil(json.loads((SOILS/'soil-build-O2.json').read_text()),1)
    theta0=soil.evaluate(-100.)[0]
    w0=.05+.95*(.405-theta0-(.405-.385))/(1-(.405-.385))
    theta_range=soil.coefficients()[24]
    s0=.03*math.sqrt((.405-theta0)/theta_range)
    y=[.95*theta0,w0,.4*math.sqrt(1-w0)*s0*math.sqrt(.5),0.]
    total=y[0]+y[1];t=0.;dt=.01;work=0;steps=0;mass=0.
    def rhs(t,q):
        nonlocal work
        work+=1
        if work>20000:raise RuntimeError('Independent RHS budget')
        m,w,b,_=q;theta=m/.95;h,k=soil.from_theta(theta)
        predicted=.05+max(0.,.95*(.405-theta-(.405-.385))/(1-(.405-.385)))
        if not predicted<=w<=w0:raise ValueError('Continuous held-open branch')
        gamma=.4*math.sqrt(1-w)
        phi=gamma*.03*math.sqrt((.405+b-theta)/theta_range)/(2*math.sqrt(.5+t))
        effective=.0001*k*(1-(1-soil.parallel)*math.sqrt((.405-theta)/theta_range))
        # Independent wall midpoint quadrature, no clipped-crossing formula.
        j=sum(max(phi,effective*(1-h-(i+.5)/64)) for i in range(64))/64
        v=.001*(.5-h)
        return [v+j,-j,gamma*s0/(2*math.sqrt(.5+t)),v]
    def rk(t,y,dt):
        a=rhs(t,y);b=rhs(t+dt/2,[q+dt*k/2 for q,k in zip(y,a)])
        c=rhs(t+dt/2,[q+dt*k/2 for q,k in zip(y,b)])
        d=rhs(t+dt,[q+dt*k for q,k in zip(y,c)])
        return [q+dt*(ka+2*kb+2*kc+kd)/6 for q,ka,kb,kc,kd in zip(y,a,b,c,d)]
    while t<.1:
        dt=min(dt,.1-t)
        coarse=rk(t,y,dt);half=rk(t,y,dt/2);fine=rk(t+dt/2,half,dt/2)
        error=max(abs(a-b) for a,b in zip(coarse,fine))/15
        if error<=tol:
            t+=dt;y=fine;steps+=1;mass=max(mass,abs(y[0]+y[1]-total-y[3]))
        if dt<1e-8:raise RuntimeError('Independent step lower bound')
        dt*=min(2.,max(.2,.8*(tol/max(error,1e-30))**.2))
    return dict(tolerance=tol,final=y,head=soil.from_theta(y[0]/.95)[0],steps=steps,
                rhs_evaluations=work,mass_error_max=mass,seconds=time.monotonic()-begin)


def child():
    records=[reference(1e-11),reference(2.5e-12)]
    difference=max(abs(a-b) for a,b in zip(records[0]['final'],records[1]['final']))
    assert difference<1e-9
    errors=[]
    for n in (8,16,32):
        result=json.loads((RAW/('O2-S0.03-N'+str(n)+'.json')).read_text())
        f=result['final'];r=records[-1]['final']
        errors.append(dict(n=n,matrix=abs(f['matrix']-r[0]),macro=abs(f['macro']-r[1]),reference=abs(f['reference']-r[2])))
    assert all(x['matrix']>y['matrix'] and x['macro']>y['macro'] and x['reference']>y['reference'] for x,y in zip(errors,errors[1:]))
    report=dict(status='HELD_GEOMETRY_CONTINUOUS_STOCK_HISTORY_REFERENCE_QUALIFIED_SELECTED',
                method='Adaptive explicit RK4 step doubling of independent M,W,B,boundary ODE, native hydraulic inverse and64point wall midpoint quadrature; no interval/head-owner residual or epoch-memory integration reused.',
                records=records,refinement_difference_max=difference,implicit_errors=errors,
                qualification_limit='Convergence on selected smooth fully wet held-open branch. No field-period time-accuracy, contact-event, matrix normalization calibration, global full-profile root or long-history cost admission.')
    (RAW/'continuous-reference.json').write_text(json.dumps(report,indent=2)+'\n')
    (RECORD/'SCIENCE03_HELD_GEOMETRY_CONTINUOUS_REFERENCE.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='child':child()
    else:
        result=command([sys.executable,'-B',Path(__file__).resolve(),'child'],RAW)
        (RAW/'continuous-reference-route.json').write_text(json.dumps(result,indent=2)+'\n')
        assert result['returncode']==0,result
        print(result['stdout'])
