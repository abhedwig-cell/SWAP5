"""Frozen-real complete root/contact guards from the own first active native.

No water continuation is accepted. Clock derivative curves are bounds on the
original finite-source history, never an affine replacement for that history.
"""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_active_release_native import ActiveReleaseOwner
from science03_native_interval import I,D,decimal
from run_science03_active_release_native import RAW as SOURCE
from run_science03_closed_fill_phase import setup
from run_science03 import sha

RAW=SOURCE.parent/'active-continuation-contract';RAW.mkdir(exist_ok=True)


def child(opt,denominator):
    begin=time.monotonic();parent,_=setup(opt);owner=ActiveReleaseOwner(parent);path=SOURCE/(opt+'-direct-2048.bin')
    state=owner.restore(path.read_bytes());used,tick=owner.reference.budget(20000);owner.validate(state,tick)
    c=parent.water.coefficients;o=owner.reference;b=state.epoch.births[0]
    d0=I(.405-state.theta);F=I(.95);C=I(.05);g=I(.001);bh=I(-.5);R=I(.05)
    tau=I(1/denominator);duration=I(b.end-b.begin);alpha=decimal(o.seed.alpha)
    a,ab=I(c[40]),I(c[41]);normal=I(o.seed.range);E0=I(parent.E);factor=I(o.seed.calibration['factor'])
    gamma=I(o.gamma);smax=I(o.seed.smax);A=gamma*smax/normal**alpha
    old_width=I(b.right-b.left);old_speed=old_width/duration;z0=I(state.macro/.05);zinherited=I(state.epoch.inherited_level)
    active0=I(state.epoch.reference);power=alpha+D('1.5');dL=d0/2;dU=d0-tau*g*bh/F
    if not D('.5')<alpha<1 or min(a.lo,ab.lo,d0.lo)<=0:
        raise RuntimeError('Original selected constitutive premises')
    def H(d):return d/(ab+a*d)
    Hmin=H(dL);Hmax=H(dU)
    qmax=(F*(dU-d0)+tau*(R+g*(bh+Hmax)))/C
    qminimum=(F*(0-d0)+tau*(R+g*bh))/C
    if qminimum.lo<=0 or (z0+qmax).hi>=1 or Hmax.hi>=10:raise RuntimeError('Selected growing rational continuation domain')
    Lold_min=I(0);Lold_max=I(0);completed_end=active0;raw_first=I(0);M2=I(0);M2b=I(0);source_margin=I(0)
    for node,w in o.nodes:
        tick();v=I((node+1)/2);one=1-v*v
        dx=old_width*I(w)*v;age=duration*v*v
        S0=smax*(d0*one/normal)**alpha;coefficient=dx*gamma*S0/F
        raw_first+=coefficient*age**D('.5')
        Lold_max+=coefficient/(2*age**D('.5'));Lold_min+=coefficient/(2*(age+tau)**D('.5'))
        completed_end+=coefficient*tau/((age+tau)**D('.5')+age**D('.5'))
        M2+=I(w)*v*v;M2b+=I(w)*v*v*one
        source_margin+=I(w)*v**(2*alpha)*((I('1.5')+alpha)*v*v-alpha)
    if source_margin.lo<=0:raise RuntimeError('Finite source positive-time margin unresolved')
    delta=dU-d0
    if delta.lo<(d0/2).hi:raise RuntimeError('Absolute endpoint-deficit variation bound')
    Smax=smax*(dU/normal)**alpha
    Lnew=gamma/F*qmax/tau**D('.5')*(I('1.5')*Smax*M2+alpha*delta*smax/normal**alpha*dL**(alpha-1)*M2b)
    Lmax=Lold_max+Lnew;Lmin=Lold_min;Tmax=active0+tau*Lmax
    kmax=(1-factor)*(dU/normal)**alpha;Emin=E0*(1-kmax)
    # Strictly exclude the whole0..dLrange using max<=Darcy+Phi.
    # Concavity of H gives its Jensen mean upper bound at this endpoint.
    Hlow_mean_upper=H((d0+dL)/2)
    qlow_max=(F*(dL-d0)+tau*(R+g*(bh+Hlow_mean_upper)))/C
    Tlowmax=completed_end+gamma/F*qlow_max*tau**D('.5')*smax*(d0/normal)**alpha*M2
    gapmax=d0+Tlowmax
    tick();bulk_low_upper=tau*E0*(z0*z0/2+z0*qlow_max/2+qlow_max*qlow_max/6+(z0+qlow_max)*Hlow_mean_upper)
    inherited_phi=A*zinherited*gapmax**alpha*tau/((duration+tau)**D('.5')+duration**D('.5'))
    old_phi=I(2)/3*old_speed*A*gapmax**alpha*((duration+tau)**D('1.5')-duration**D('1.5')-tau**D('1.5'))
    new_phi=I(2)/3*qlow_max*A*gapmax**alpha*tau**D('.5')
    lower_exclusion=F*(dL-d0)+tau*g*(bh+Hlow_mean_upper)+bulk_low_upper+inherited_phi+old_phi+new_phi
    if lower_exclusion.hi>=0:raise RuntimeError('Complete early deficit exclusion insufficient')
    tick();Gmax=(z0+qmax)**2/2+Hmax*(z0+qmax)
    derivative=F-tau*E0*alpha*(1-factor)/normal**alpha*dL**(alpha-1)*Gmax/2
    if derivative.lo<=0:raise RuntimeError('Full continuation positive residual derivative unresolved')
    tick();new_age_margin=tau**D('.5')*Emin*Hmin-A*alpha*tau*Lmax*dL**(alpha-1)
    tick();old_age_margin=Emin*Hmin-A*alpha*(duration+tau)**D('.5')*dL**(alpha-1)*active0*power/duration
    inherited_margin=Emin*Hmin-A*(dU+Tmax)**alpha/(2*duration**D('.5'))
    old_deep_margin=inherited_margin
    band=I('.02')
    tick();Cbound=alpha*(delta+tau*Lmax)/dL+E0*alpha*(1-factor)/normal**alpha*dL**(alpha-1)*delta/Emin+delta/(ab*Hmin)
    outer_margin=1/(2*band)-Cbound
    late_margin=Emin*Hmin-A*(dU+tau*Lmax)**alpha/(2*(tau*band)**D('.5'))
    margins=(new_age_margin,old_age_margin,inherited_margin,old_deep_margin,outer_margin,late_margin)
    if any(v.lo<=0 for v in margins):
        result=dict(status='CONTACT_GUARD_INSUFFICIENT',margins=[v.record() for v in margins])
    else:result=dict(status='COMPLETE_SELECTED_ACTIVE_CONTINUATION_ROOT_AND_CONTACT_CONTRACT_DERIVED')
    result.update(optimization=opt,horizon=1/denominator,source_native_sha256=sha(path),source_sha256=sha(Path(__file__)),
        full_water_deficit_upper=str(dU.hi),excluded_early_domain=[str(D(0)),str(dL.hi)],
        early_domain_residual_upper=str(lower_exclusion.hi),remaining_root_domain=[str(dL.lo),str(dU.hi)],
        remaining_residual_derivative_lower=str(derivative.lo),finite8_source_time_margin=source_margin.record(),
        clock_derivative_lower=str(Lmin.lo),clock_derivative_upper=str(Lmax.hi),
        first_source_raw_minus_published=(raw_first-active0).record(),
        new_age_derivative_margin=new_age_margin.record(),old_birth_age_derivative_margin=old_age_margin.record(),
        inherited_whole_Darcy_margin=inherited_margin.record(),old_first_deep_Darcy_margin=old_deep_margin.record(),
        initial_time_fraction_band=float(band.hi),initial_outer_log_ratio_derivative_margin=outer_margin.record(),
        later_whole_old_Darcy_margin=late_margin.record(),work=used[0],seconds=time.monotonic()-begin,
        physical_counter='Existing activation and closed reference stay unchanged. Completed first-frame finite8material sources have retained end-age nodes. Recenter current evaluation at the published active counter, adding exact sqrt(age+elapsed)-sqrt(age) increments and the current nonlinear partial8node source. This is derived source evaluation, not reactivation or a physical clock reset. Expose original real-sum vs published rounding separately.',
        new_partial='Tnew(f)=gamma*q*sqrt(tau)/F*f^1.5*sum(w*v^2*Smax*((d0+(d1-d0)*f*(1-v^2))/range)^alpha). Every new Tbirth is the actual common history at its birth; neither linear interpolation nor zero reference is allowed.',
        clock_guard='For decreasing birth deficit, source derivative B(r) decreases on0<=r<=1 for0<alpha<1. The recorded finite8B(1)>0 proves positive time production even at endpoint d1=0. For increasing deficit all terms are positive. Source increments differentiated in d1 contain f^2.5*d_birth^(alpha-1), increasing in f for either sign of d1-d0. Together with qprime>0, all Phi gaps increase in endpoint deficit.',
        root_guard='J>=0 and B>=g*bh bound every admissible endpoint by dU=d0-tau*g*bh/F. On0..dL, max<=Phi+Darcy plus the concave retention mean and whole potential integrals give the strict negative upper residual. At dU, residual=tau*g*mean(H)+J>0. On dL..dUonly E can give a negative derivative; retain F and subtract the integrated upper loss. Thus exactly one selected continuum unsaturated root, without a pressure or root scan.',
        contact_guard='Inherited pre-activation wall is wholly Darcy. The completed first active birth frame and every current new source have strictly decreasing scaled Phi-Darcy differences in square-root age. Old deepest material is Darcy, leaving at most one young old cutoff. Old-top/new-oldest contact ratio strictly decreases in the initial2percenttime band, starts infinite, and is negative beyond that band; hence exactly one outer time cut and no late old-excess tail.',
        limitations=['Frozen-real analytical selected two-frame root/contact/clock contract only. No integrated continuation flux/root, accepted water followup or active cold continuation yet.',
            'The derivative envelopes bound actual nonlinear source increments; they do not prescribe affine physical history.',
            'Own initial active checkpoint under explicit process-control forcing, not the original field/day66 context.'],
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(f'{opt}-{denominator}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','horizon','status','seconds','work','remaining_residual_derivative_lower')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for denominator in (2048,4096):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(denominator)],capture_output=True,text=True,timeout=20)
                (RAW/(f'{opt}-{denominator}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
