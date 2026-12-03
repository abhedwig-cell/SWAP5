"""Conditional two-sided cut/node enclosure at the existing uncertain sign.

No new native source/solver request and no runtime tolerance change. Bounds
concern the actual cut-dependent positive24rule, not an exact integral claim.
"""
import json,math,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-location20'

def run():
    started=time.perf_counter();capture=json.loads((RAW/'O0-clock.json').read_text())
    other=json.loads((RAW/'O2-clock.json').read_text())
    assert {k:r['stderr'] for k,r in capture['runs'].items()}=={k:r['stderr'] for k,r in other['runs'].items()}
    input_text=sealed('SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip','raw/integrated32/O0-input.txt').decode().splitlines()
    cases=[]
    with localcontext() as ctx:
        ctx.prec=100;B=lambda v:D.from_float(float(v));eps=D(2)**-52;alpha=B(.7873493975544719)
        power=lambda z:(z.ln()*alpha).exp() if z>0 else D(0)
        rule=[tuple(map(B,l.split())) for l in input_text[11:35]];assert len(rule)==24
        for route,rn in capture['runs'].items():
            rows={};sources={}
            status=capture['original']['runs'][route]['stdout'].splitlines()[1].split()
            day=B(status[4]);oldres=B(status[5]);old_error=B(status[6]);origin=B(1+7*2**-20);dt=day-origin
            for line in rn['stderr'].splitlines():
                t=line.split()
                if t and t[0]=='BOUNDED_CLOCK' and B(t[1])==day and B(t[-1])>=1: rows[int(t[2])]=t
                if t and t[0]=='BOUNDED_SOURCE' and B(t[1])==day:sources[day]=t
            assert set(rows)=={25,27,29} and day in sources
            total_lower=D(0);total_upper=D(0);supports=[]
            for idx,t in sorted(rows.items()):
                begin,end,speed,base,L,M,Terror,Tnow,A,dc,tau,span,oldE,ratio=map(B,t[3:])
                a=tau.sqrt();b=(tau+span).sqrt();q=base-speed*tau
                E=Terror+128*eps/(1-128*eps)*(Tnow+Terror)+M*8*eps*max(D(1),abs(day))
                assert L*tau>E and q>=0
                # The two bounding Phi/Darcy ratios decrease throughout the
                # full support: their logarithmic derivative numerator is a
                # downward quadratic whose vertex lies left of tau and whose
                # value at tau is negative. This is a uniform algebraic check.
                derivatives=[]
                for m,s in ((L,-1),(M,1)):
                    aa=m*speed*(2*alpha-3);bb=m*q*(2*alpha-1)-3*speed*s*E;cc=-s*E*q
                    assert aa<0 and 2*aa*tau+bb<0 and aa*tau*tau+bb*tau+cc<0
                    derivatives.append(dict(m=str(m),offset=s,leading=str(aa),slope_at_tau=str(2*aa*tau+bb),value_at_tau=str(aa*tau*tau+bb*tau+cc)))
                H=lambda u:2*u*dc*(base+speed*(u*u-tau))
                G=lambda u,m,s:A*power(m*u*u+s*E)-H(u)
                def cut(m,s):
                    if G(a,m,s)<=0:return a,a,0
                    if G(b,m,s)>=0:return b,b,0
                    lo=a;hi=b
                    for it in range(64):
                        mid=(lo+hi)/2
                        if G(mid,m,s)>0:lo=mid
                        else:hi=mid
                    return lo,hi,64
                lower0,_,ni=cut(L,-1);_,upper0,nj=cut(M,1)
                rho=max(D(1),base/(speed*tau));margin=2-rho*max(D(0),2*alpha*M/L-1)
                assert margin>0
                slope=2*dc*speed*tau*margin
                # Existing cut tolerance and adjacent-native cut rounding.
                # Reserve half the slope and verify it uniformly over each
                # resulting neighborhood, rather than extrapolate a derivative
                # known only at an exact zero.
                pad=2*D('2e-20')/slope+16*B(math.ulp(float(b)))
                slope_checks=[]
                for root,m,s in ((lower0,L,-1),(upper0,M,1)):
                    ul=max(a,root-pad);ur=min(b,root+pad)
                    # u*(m*u^2+sE)^(alpha-1) increases on this interval.
                    assert m*ul*ul*(2*alpha-1)+s*E>0
                    derivative_upper=2*alpha*A*m*ur*power(m*ur*ur+s*E)/(m*ur*ur+s*E)-2*dc*(base+speed*(3*ul*ul-tau))
                    assert derivative_upper<=-slope/2
                    slope_checks.append(str(derivative_upper))
                cl=max(a,lower0-pad);cu=min(b,upper0+pad)
                assert a<=cl<=cu<=b
                lower=D(0);upper=D(0)
                for x,w in rule:
                    fraction=(x+1)/2;ul=a+(cl-a)*fraction;ur=a+(cu-a)*fraction
                    low=max(A*power(L*ul*ul-E)-H(ur),D(0))
                    high=max(A*power(M*ur*ur+E)-H(ul),D(0))
                    assert high>=low
                    lower+=speed*(cl-a)*w/2*low
                    upper+=speed*(cu-a)*w/2*high
                total_lower+=lower;total_upper+=upper
                supports.append(dict(frame=idx,tight_gap_error=str(E),old_gap_error=str(oldE),
                    derivative_checks=derivatives,cut_lower=str(cl),cut_upper=str(cu),
                    uniform_cut_neighborhood_derivative_upper=slope_checks,
                    lower_rate=str(lower),upper_rate=str(upper),cut_iterations=[ni,nj],positive_node_boxes=24))
            source=sources[day];old_past=B(source[5]);mid=(total_lower+total_upper)/2;uncertainty=(total_upper-total_lower)/2
            predicted_residual=oldres-dt*(mid-old_past)
            predicted_error=old_error-dt*old_past+dt*uncertainty
            assert predicted_error>0
            cases.append(dict(route=route,day=str(day),supports=supports,old_residual=str(oldres),old_error=str(old_error),
                total_lower=str(total_lower),total_upper=str(total_upper),old_past_midpoint=str(old_past),
                predicted_residual=str(predicted_residual),predicted_error=str(predicted_error),
                predicted_sign_separated=abs(predicted_residual)>predicted_error,
                integrated_interval_halfwidth_cm=str(dt*uncertainty)))
    elapsed=time.perf_counter()-started;assert elapsed<20
    result=dict(status='CONDITIONAL_TWO_SIDED_CUT_NODE_ENCLOSURE_AT_SELECTED_UNCERTAIN_NATIVE_SIGN',cases=cases,seconds=elapsed,
        derivation=['Use existing physical chronological derivative bounds L<=Tprime<=M over each physical birth support and the actual current-plus-raw-birth/time error E. Then Gminus(u)<=G(u)<=Gplus(u), Gpm=A*(m*u^2+/-E)^alpha-2uDdelta.',
            'The ratio derivative numerator is m*v*(2alpha-3)*x^2+[m*q*(2alpha-1)-3v*sE]*x-sE*q, x=u^2,q=base-v*tau. Negative leading coefficient, negative slope and negative value at tau establish strictly decreasing ratio on the whole support. Positive support cuts therefore lie between the two bounding roots, including empty/full support.',
            'For every cut c in[cl,cu], positive-rule node uj lies in[a+(cl-a)tj,a+(cu-a)tj]. Bound Phi at the appropriate endpoint using L/M and bound monotone Darcy oppositely. Multiply nonnegative lower/upper integrands by the respective cut widths and actual positive weights. This bounds cut-dependent nodes and widths directly, without assuming a fixed cut or quadrature exactness.'],
        limitations='Conditional finite Decimal100 algebra on six captured supports, not an implemented native enclosure or formal IEEE/libm certificate. Requires actual physical L/M, current/raw-birth uniform error and continuous/cut numerical assumptions. Additional source/evaluation/reduction floating bounds, guard work and native runtime cost still require implementation/qualification. Predicted sign is a necessary local discriminator, not an adjacent-day event certificate, accepted step or model run.',
        next='Implement one guarded two-sided source-support enclosure with uniform derivative/cut conditions, root and positive-node interval bounds and actual charged work. Qualify against raw source/independent references before an explicit locator retry. Do not loosen sign, mass, budget or native guards.',
        automatic_integration_allowed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'two-sided-bound.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])
    for c in cases:print(c['route'],c['predicted_residual'],c['predicted_error'],c['predicted_sign_separated'])

if __name__=='__main__':run()
