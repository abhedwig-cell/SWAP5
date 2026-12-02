"""80-digit independent analytical upper source bound on one exact private lower point.
No wall birth sampling: a global chronological derivative bound covers all physical births.
This is a focused finite contract diagnostic, not native admission or a formal libm proof.
"""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'lower-sign'
B=lambda x:D.from_float(float(x))
def audit(opt):
    r=json.loads((RAW/(opt+'-result.json')).read_text());lines=[l.split() for l in r['native']['stdout'].splitlines()]
    def row(label):return [B(x) for x in next(l[1:] for l in lines if l[0]==label)]
    begin,end,day,wet,dmass,h2,lower_rate,actual_residual=row('LOWER_POINT')
    actual_rate,actual_ref,rate_error,darcy,old_extra,past_extra,young_extra,p1=row('LOWER_SOURCE')
    prefix,prefix_error,deriv_lo,deriv_hi,curvature,mean_error=row('LOWER_CACHE')
    H,diam,ts,tr,smax,alpha,Mref=row('LOWER_CONFIG')
    frames=[[B(x) for x in l[2:]] for l in lines if l[0]=='LOWER_FRAME' and l[1]=='1']
    input_lines=Path(r['input']).read_text().splitlines();n=int(input_lines[1]);quadrature=[[B(x) for x in l.split()] for l in input_lines[2:2+n]]
    eps=D(2)**-52;fp=(512+64*24+16*n+4*len(frames))*eps
    gamma=4*(1-B(.05)/H).sqrt()/diam;A=gamma*smax/(ts-tr)**alpha;Cbase=A/Mref;Dcoef=8*B(1.5)/diam**2
    dt=day-begin;oldwet=frames[-1][-1];pending=wet-oldwet;d0=ts-frames[-1][3]
    assert dt>0 and pending>=0 and D('.5')<alpha<1
    seeds=[(w*((u+1)/2)**2,((u+1)/2)**2) for u,w in quadrature]
    p0=sum(seed*y**alpha for seed,y in seeds);seed_sum=sum(seed for seed,y in seeds)
    part_bound=sum(seed*(D('1.5')+alpha*(1-y)*y**(alpha-1)) for seed,y in seeds)
    coeff=Cbase*(pending/dt)*d0**alpha
    T=prefix+coeff*dt**D('1.5')*p0;Terror=prefix_error+128*eps*abs(T);Tupper=(T+Terror)*(1+fp)
    initial=frames[0];initial_coefficient=Cbase*(ts-initial[2])**alpha*initial[-1]
    grown=[f for f in frames if f[-1]>f[-2]];assert grown and grown[0][0]>0
    Mhist=initial_coefficient/(2*grown[0][0].sqrt());contributions=[]
    for t0,t1,theta0,theta1,z0,z1 in grown:
        span=t1-t0;width=z1-z0;d0=ts-theta0;d1=ts-theta1;delta=d1-d0
        assert span>0 and width>0 and d0>0 and d1>=0
        Q0=sum(seed*D('1.5')*d0**alpha for seed,y in seeds)
        Q1=sum(seed*(D('1.5')*(d0+delta*(1-y))**alpha+alpha*delta*(1-y)*(d0+delta*(1-y))**(alpha-1)) for seed,y in seeds)
        assert min(Q0,Q1)>fp*max(Q0,Q1)
        post=sum(w*(d0+delta*(1-((u+1)/2)**2))**alpha/2 for u,w in quadrature)
        own=Cbase*width/span.sqrt()*max(Q0,Q1);after=Cbase*width/span.sqrt()*post
        term=max(own,after)*(1+fp);Mhist+=term
        contributions.append(dict(begin=str(t0),end=str(t1),Q0=str(Q0),Q1=str(Q1),own=str(own),after=str(after)))
    delta_time=8*eps*max(1,abs(day));Mhist*=1+fp
    age_max=day-grown[0][0]+delta_time
    Meff=Mhist*(1+delta_time/dt)+(coeff*dt**D('1.5')*p0+Terror+256*eps*Tupper)/dt
    phi_past=A*Meff**alpha*age_max**(alpha-D('.5'))/2
    past_bound=2*sum(f[-1]-f[-2] for f in grown)*phi_past
    phi_initial=A*Tupper**alpha/(2*day.sqrt())
    edge1=phi_initial-Dcoef*(wet-initial[-1]);edge0=edge1-Dcoef*initial[-1]
    initial_bound=0
    if edge0>=0:initial_bound=initial[-1]*(edge0+edge1)/2
    elif edge1>0:initial_bound=edge1**2/(2*Dcoef)
    Mnew=deriv_hi+D('1.5')*coeff*dt.sqrt()*seed_sum+mean_error+128*eps*(deriv_hi+coeff*dt.sqrt()*part_bound)
    young_bound=2*pending*A*Mnew**alpha*dt**(alpha-D('.5'))
    rate_bound=(Dcoef*wet**2/2+initial_bound+past_bound+young_bound)*(1+fp)
    row_padding=fp*(abs(dmass)+dt*(abs(lower_rate)+rate_bound))
    lower_sign=dmass-dt*(max(0,lower_rate)+rate_bound)-row_padding
    assert rate_bound>actual_rate+rate_error and lower_sign>0 and lower_sign<actual_residual
    assert initial_bound>old_extra-past_extra and past_bound>past_extra and young_bound>young_extra
    result=dict(status='EXACT_PRIVATE_LOWER_POSITIVE_SIGN_ANALYTICAL_BOUND_DIAGNOSTIC_PASS',
        chronological_derivative_upper=str(Mhist),derivative_contributions=contributions,
        initial_excess_upper=str(initial_bound),past_excess_upper=str(past_bound),pending_excess_upper=str(young_bound),
        source_rate_upper=str(rate_bound),native_source_rate=str(actual_rate),native_rate_error=str(rate_error),
        lower_residual_bound=str(lower_sign),native_lower_residual=str(actual_residual),
        interpolation_proxy_gap=str(actual_residual-lower_sign),fp_allowance=str(fp),
        scope='Positive derivative endpoint proof for every affine historical frame and frozen post-frame roots. Continuous physical birth supports; no wall/source quadrature reinterpretation. Decimal80 mathematical evaluation of frozen binary64 inputs with explicit positive floating allowances; not a formal IEEE/libm certificate, final native candidate or time-convergence result.',
        full_macro_goal_achieved=False)
    (RAW/(opt+'-audit.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,json.dumps({k:v for k,v in result.items() if k not in ('derivative_contributions','scope')}))
    return result
if __name__=='__main__':
    with localcontext() as c:
        c.prec=80;a=audit('O0');b=audit('O2');assert a==b
