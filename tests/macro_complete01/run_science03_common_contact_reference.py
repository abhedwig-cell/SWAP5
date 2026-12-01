"""Independent mean-reference/contact ODE and exact two-regime Philip limit."""
import json
import math
from pathlib import Path
import sys
import time
from science03_original_soil import Soil
from run_science03_reference_basis import RAW as BASIS
from run_science03 import RECORD,command

RAW=BASIS.parent/'common-contact-reference';RAW.mkdir(exist_ok=True)
SOILS=BASIS.parent.parent/'science03-native-coefficient-root'


def reference(opt,pure,tol):
    begin=time.monotonic()
    soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
    measured=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    smax,alpha=measured['smax'],measured['alpha'];F=.95
    theta0=soil.evaluate(-100.)[0];submin=.405-.385
    w0=.05+F*(.405-theta0-submin)/(1-submin)
    m0=F*theta0;s0=smax*((.405-theta0)/soil.coefficients()[24])**alpha
    y=[m0,w0,0.,0.];u=0.;du=.002;work=steps=0;trace=[];event=None
    def rhs(u,y):
        nonlocal work
        work+=1
        if work>20000:raise RuntimeError('Common-contact reference RHS budget')
        m,w,T,_=y;theta=m/F
        if not theta0-1e-14<=theta<.405:raise ValueError('Saturation outside selected reference scope')
        h,k=soil.from_theta(theta)
        pred=.05+max(0.,F*(.405-theta-submin)/(1-submin))
        capacity=max(pred,w);z=w/capacity;gamma=.4*math.sqrt(1-capacity)
        if not(0<w<=w0 and 0<z<=1):raise ValueError('Common-contact reference stock')
        Sact=smax*((.405+T-theta)/soil.coefficients()[24])**alpha
        phi=gamma*Sact
        sf=1-(1-.33)*((.405-theta)/soil.coefficients()[24])**alpha
        # Source no-frost K includes FrArMtrx. ShapeFac1.5, diameter10.
        e=0. if pure else 2*u*(8*1.5/100)*F*k*sf
        cross=0. if e==0 else min(z,max(0.,z-h-phi/e))
        # Independently integrated spatial max; no common implicit solver.
        J=e*((z-h)*cross-cross*cross/2)+phi*(z-cross)
        V=0. if pure else 2*u*.001*(.5-h)
        return [V+J,-J,gamma*z*s0/F,V]
    def rk(u,y,du):
        a=rhs(u,y);b=rhs(u+du/2,[q+du*k/2 for q,k in zip(y,a)])
        c=rhs(u+du/2,[q+du*k/2 for q,k in zip(y,b)])
        d=rhs(u+du,[q+du*k for q,k in zip(y,c)])
        return [q+du*(ka+2*kb+2*kc+kd)/6 for q,ka,kb,kc,kd in zip(y,a,b,c,d)]
    while y[1]>.0475:
        if du<1e-9:raise RuntimeError('Common-contact independent step lower bound')
        try:
            coarse=rk(u,y,du);half=rk(u,y,du/2);fine=rk(u+du/2,half,du/2)
        except ValueError:
            du/=2;continue
        error=max(abs(a-b) for a,b in zip(coarse,fine))/15
        if error<=tol:
            if y[1]>=.05>fine[1]:event=[u*u,(u+du)**2]
            u+=du;y=fine;steps+=1
            theta=y[0]/F;pred=.05+max(0.,F*(.405-theta-submin)/(1-submin));C=max(pred,y[1])
            trace.append(dict(time=u*u,matrix=y[0],macro=y[1],reference=y[2],boundary=y[3],
                              capacity=C,level=y[1]/C,mass=y[0]+y[1]-m0-w0-y[3],
                              pure_philip_invariant=theta-theta0-y[2]))
        du=min(.005,du*min(2.,max(.2,.8*(tol/max(error,1e-30))**.2)))
    assert event is not None and trace[-1]['level']<1
    analytic=None
    if pure:
        g0=math.sqrt(1-w0);ustar=(math.sqrt(.95)-g0)/(.2*s0)
        def exact(u):
            if u<=ustar:return 1-(g0+.2*s0*u)**2
            return .05*math.exp(-(.4*math.sqrt(.95)*s0/.05)*(u-ustar))
        error=max(abs(x['macro']-exact(math.sqrt(x['time']))) for x in trace)
        invariant=max(abs(x['pure_philip_invariant']) for x in trace)
        assert error<3e-9 and invariant<1e-12
        assert event[0]<=ustar*ustar<=event[1]
        analytic=dict(held_to_partial_time=ustar*ustar,max_macro_error=error,
                      max_mean_theta_reference_invariant=invariant,
                      held_formula='W=1-(sqrt(1-W0)+0.2*S0*sqrt(t))^2',
                      receding_formula='W=.05*exp(-Gamma_static*S0/.05*(sqrt(t)-sqrt(t_transition)))')
    assert max(abs(x['mass']) for x in trace)<1e-13
    return dict(optimization=opt,pure_philip=pure,tolerance=tol,seconds=time.monotonic()-begin,
                original_coefficients=measured,source_identity=soil.identity(),initial=dict(theta=theta0,matrix=m0,macro=w0,s0=s0),
                steps=steps,rhs_evaluations=work,transition_bracket=event,final=trace[-1],trace=trace,analytic=analytic,
                scope='Independent transformed-time ODE for one uniform event, initially full wet wall, actual native layer1 hydraulics and measured Parlange; corrected common mean reference. No implicit owner, original model period or production admission.')


def child(opt):
    results=[reference(opt,pure,tol) for pure in (True,False) for tol in (1e-10,2.5e-11)]
    (RAW/(opt+'.json')).write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps([{k:r[k] for k in ('pure_philip','seconds','steps','transition_bracket','final','analytic')} for r in results]))


def assess():
    a=json.loads((RAW/'O0.json').read_text());b=json.loads((RAW/'O2.json').read_text())
    for x,y in zip(a,b):
        assert x['trace']==y['trace'] and x['transition_bracket']==y['transition_bracket']
    report=dict(status='COMMON_MEAN_REFERENCE_RECEDING_CONTACT_INDEPENDENT_ODE_AND_ANALYTIC_LIMIT_QUALIFIED',
                contract='SCIENCE03_COMMON_REFERENCE_CONTACT_CONTRACT.json',o0_o2_traces_exact=True,
                analytic=a[1]['analytic'],actual_coefficient_transition_brackets=[a[2]['transition_bracket'],a[3]['transition_bracket']],
                selected_unsaturated_implicit_end=a[3]['final']['time'],selected_state=a[3]['final'],
                max_mass_error=max(abs(p['mass']) for r in a+b for p in r['trace']),
                seconds=[r['seconds'] for r in a+b],route_cap=20,
                limitation='Continuous-time independent small-process evidence only. New implicit contact owner, certificates and native/rollback are still unimplemented/unqualified. Pure-Philip invariant supports the common mean reference; no 2D nonlinear diffusion or whole-application equivalence claim.',
                production_changed=False,original_periods_launched=0,canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_COMMON_CONTACT_REFERENCE_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':
    if sys.argv[1]=='child':child(sys.argv[2])
    elif sys.argv[1]=='assess':assess()
    else:
        result=command([sys.executable,'-B',Path(__file__).resolve(),'child',sys.argv[1]],RAW)
        (RAW/(sys.argv[1]+'-route.json')).write_text(json.dumps(result,indent=2)+'\n')
        assert result['returncode']==0,result
        print(result['stdout'])
