"""Selected post-fill forcing jump: complete first-activation root contract.

Analytical frozen-real support/derivative bounds, no accepted drainage step.
The deliberate boundary-head jump is a process control, not a field forcing.
"""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_native_interval import I,D,decimal
from run_science03_closed_fill_phase import setup,RAW as PREVIOUS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'integrated-release-contract';RAW.mkdir(exist_ok=True)


def child(opt,denominator):
    begin=time.monotonic();owner,_=setup(opt);payload=PREVIOUS/(opt+'-fill-direct.bin');s=owner.restore(payload.read_bytes())
    used,tick=owner.reference.budget(20000);owner.validate(s,tick)
    o=owner.reference;c=owner.water.coefficients
    F=I(.95);C=I(.05);g=I(.001);bh=I(-.5);rain=I(.05);tau=I(1/denominator)
    alpha=decimal(o.seed.alpha);a=I(c[40]);ab=I(c[41]);normal=I(o.seed.range)
    E0=I(owner.E);gamma=I(o.gamma);smax=I(o.seed.smax);factor=I(o.seed.calibration['factor']);z0=I(s.macro/.05)
    assert D('.5')<alpha<1 and a.lo>0 and ab.lo>0
    tick();sat_head=(g*bh+E0*z0*z0/2)/(g+E0*z0)
    assert sat_head.hi<0
    # For any admissible unsaturated root, J>=0 and B>=g*bh imply
    # F*d<=-tau*g*bh. This is a physical water bound, not a root scan.
    upper=-tau*g*bh/F;lower=upper/8
    def H(d):return d/(ab+a*d)
    def q_upper(d):return (F*d+tau*(rain+g*(bh+H(d))))/C
    qmax=q_upper(upper);qlow=(F*lower+tau*(rain+g*bh))/C
    assert 0<qlow.lo and (z0+qmax).hi<1 and H(upper).hi<10
    source_moment=I(0)
    for node,w in o.nodes:
        tick();v=I((node+1)/2)
        source_moment+=I(w)*v*v*(1-v*v)**alpha
    A=gamma*smax/(normal**alpha);p=alpha+D('1.5')
    def K(d,q):return A/F*q*tau**D('.5')*d**alpha*source_moment
    Kmax=K(upper,qmax);kmax=(1-factor)*(upper/normal)**alpha;Emin=E0*(1-kmax)
    assert Emin.lo>0
    qsmall=q_upper(lower);Ksmall=K(lower,qsmall);zsmall=z0+qsmall
    tick();darcy_upper=tau*E0*(zsmall*zsmall/2+H(lower)*zsmall)
    old_phi_upper=A*z0*tau**D('.5')*(lower+Ksmall)**alpha/(2*(alpha+D('.5')))
    new_phi_upper=A*qsmall*tau**D('.5')*(lower+Ksmall)**alpha/(alpha+D('1.5'))
    early_residual_upper=F*lower+tau*g*(bh+H(lower))+darcy_upper+old_phi_upper+new_phi_upper
    assert early_residual_upper.hi<0
    # Negative derivative can only come from the moisture multiplier E.
    # Retention, geometry, all source gaps and Phi increase with d.
    tick();Gmax=(z0+qmax)**2/2+H(upper)*(z0+qmax)
    loss=tau*E0*alpha*(1-factor)/(normal**alpha)*lower**(alpha-1)*Gmax/(alpha+1)
    residual_derivative=F-loss
    assert residual_derivative.lo>0
    tick();scaled_positive=A*alpha*Kmax*p*lower**(alpha-1)
    scaled_negative=tau**D('.5')*Emin*lower/(ab+a*upper)
    scaled_margin=scaled_negative-scaled_positive
    assert scaled_margin.lo>0
    # Ratio Phi_old / Darcy_at_old_top strictly decreases with f. Its
    # limit is infinite at f=0, while its endpoint is below one.
    tick();log_ratio_upper=I(alpha-D('1.5'))+alpha*(p-1)*Kmax/lower+alpha*kmax/(1-kmax)+a*upper/ab
    assert log_ratio_upper.hi<0
    phi_old_upper=A*(upper+Kmax)**alpha/(2*tau**D('.5'))
    old_deep_margin=Emin*z0-phi_old_upper
    old_top_end_margin=Emin*(qlow+H(lower))-phi_old_upper
    assert old_deep_margin.lo>0 and old_top_end_margin.lo>0
    result=dict(status='SELECTED_INTEGRATED_FIRST_RELEASE_ROOT_AND_CONTACT_CONTRACT_DERIVED',optimization=opt,
        horizon=1/denominator,source_native_sha256=sha(payload),source_sha256=sha(Path(__file__)),
        forcing_jump=dict(time=s.time,old_boundary_head=.5,new_boundary_head=-.5,inflow=.05),
        saturated_candidate_head_cm=sat_head.record(),unsaturated_deficit_domain=[str(lower.lo),str(upper.hi)],
        excluded_early_deficit_residual_upper_cm=str(early_residual_upper.hi),
        root_residual_derivative_lower=str(residual_derivative.lo),
        young_age_scaled_derivative_positive_margin=scaled_margin.record(),
        outer_old_top_log_ratio_derivative_upper=str(log_ratio_upper.hi),
        old_deep_Darcy_margin=old_deep_margin.record(),old_top_final_Darcy_margin=old_top_end_margin.record(),
        finite_source_moment=source_moment.record(),active_counter_endpoint_upper=str(Kmax.hi),
        work=used[0],seconds=time.monotonic()-begin,
        equations=dict(path='d(f)=d_end*f; theta=theta_s-d(f); h=-d(f)/(ab+a*d(f)); z=z0+q*f; tau>0.',
            boundary='Bbar=g*(bh+integral_0^1 H(d*f)df); q=(F*d+tau*(R+Bbar))/C.',
            active_reference='Inherited wet support has S0_activation=0, active Tb=0 and activation age tau*f. New wet births have S0(b)=Smax*(d*b/range)^alpha. The original finite8node age source rule gives T(f)=K*f^p, p=alpha+1.5, K=gamma*Smax/range^alpha/F*q*sqrt(tau)*d^alpha*sum(w*v^2*(1-v^2)^alpha). Thus actual Tbirth=K*b^p, with no endpoint interpolation.',
            inherited_Phi='Phi_old(f)=A*(d*f+K*f^p)^alpha/(2*sqrt(tau*f)), uniform over inherited wet x. This uses activation age, not physical wet age.',
            new_scaled_difference='u=sqrt(f-b); G(u)=A*(d*f+K*(f^p-(f-u^2)^p))^alpha-2*sqrt(tau)*u*E(f)*(H(f)+q*u^2). New total max integrates q/sqrt(tau)*max(G(u),0) plus whole new Darcy.',
            exchange='Use exactly max(Phi,Darcy) for each material. Root F*d+tau*Bbar+J_integrated=0; matrix loses F*d, macro gains F*d+tau*(R+Bbar).'),
        derivations=dict(existence='J>=0 bounds every candidate d by dU=-tau*g*bh/F. On0..dU/8, max<=Phi+Darcy and nonnegative sources give the recorded strictly negative upper residual. At dU, F*dU+tau*Bbar+J=tau*g*mean(H)+J>0. The integrated max law is continuous and integrable; a selected unsaturated root exists.',
            uniqueness='On the remaining positive interval, q, every common-reference gap and all unscaled Phi terms increase with d. Geometric/hydraulic Darcy factors increase. The only possible negative derivative is the decreasing E(f); integrate its upper loss f^alpha exactly and retain F. The recorded strictly positive residual derivative gives exactly one selected continuum root.',
            contact='For all candidate d and f>0, G(0)>0. Bound its positive source derivative by2*A*alpha*K*p*d^(alpha-1)*f^(2alpha), and negative Darcy derivative by2*sqrt(tau)*Emin*d/(ab+a*d)*f. alpha>1/2and the recorded margin make G strictly decreasing on0..sqrt(f): either whole Phi or one young crossing.',
            time_cut='Phi_old/Darcy_at_old_top has f-log-derivative bounded by alpha-1.5+alpha*(p-1)*K/d+alpha*k/(1-k)+a*d/ab<0. It starts infinite and ends below1, so exactly one positive outer contact cut. Deep old wall stays Darcy by the recorded positive margin; old excess has the analytic clipped triangular integral.'),
        native_contract='A forcing event changes no stocks, ledgers, closed source history or physical wet births. Since the saturated algebraic pressure is negative, release at this exact event opens a new explicit activation at theta_s and zero active counter. Inherited wet material retains physical birth data but binds activation S0=0,Tbirth=0. New births bind actual nonlinear active reference in the new epoch. Closed and active counters remain separate; reject missing/changed activation in a new typed codec.',
        limitations=['Analytical selected continuum contract only; no evaluated exchange/root, accepted release, native active state or cold continuation.',
            'The explicit -0.5cm boundary jump is a declared process control, not original Andelst forcing or a day66 solution.',
            'Finite8node source identity retained; complete quadrature/IEEE and source/time/spatial convergence remain separate.',
            'Fully surviving static growing support and original layer1 alpha between1/2and1; no general topology/overflow/draining wet-support claim.'],
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(f'{opt}-{denominator}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','horizon','status','seconds','work','root_residual_derivative_lower','outer_old_top_log_ratio_derivative_upper')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for denominator in (1024,2048):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(denominator)],capture_output=True,text=True,timeout=20)
                (RAW/(f'{opt}-{denominator}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
