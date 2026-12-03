"""Independent frozen-rule clock and inherited/past-support contract at true refusal."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;INPUT=ROOT/'young14-old-guard';RAW=ROOT/'young14-coarse-darcy';RAW.mkdir(exist_ok=True)
B=lambda s:D.from_float(float(s))

def one(opt):
    start=time.monotonic();work=0
    def pay(n=1):
        nonlocal work
        work+=n
        if work>20000:raise RuntimeError('independent source budget')
    r=json.loads((INPUT/(opt+'-result.json')).read_text());trial=r['trial']
    assert r['public_module_bytes_exact'] and r['all_prior_stdout_and_native_bytes_exact']
    assert trial['returncode']==0 and trial['seconds']<20
    lines=[l.split() for l in trial['stderr'].splitlines()]
    inp=next(x for x in lines if x and x[0]=='GROWING_YOUNG_INPUT')
    vals=list(map(B,inp[6:]));assert len(vals)==28
    h,hp,begin,now,oldwet,wet,d0,d,alpha,normal,gamma,A,Dcoef,base,T,Lold,Lnew,M2,M2b,margin,H,diam,C,Mref,K,shape,parallel,smax=vals
    guards=next(x for x in lines if x and x[0]=='GROWING_YOUNG_OLD_GUARDS')
    initial_S0=B(guards[1]);old_margin=B(guards[2]);assert guards[3:6]==['F','F','T']
    assert initial_S0>0 and old_margin<0 and margin>0
    frames=[list(map(B,x[4:])) for x in lines if x and x[0]=='GROWING_YOUNG_FRAME'];assert frames and all(len(f)==10 for f in frames)
    q=[tuple(map(B,x[1:])) for x in lines if x and x[0]=='GROWING_YOUNG_SOURCE_RULE'];assert len(q)==8
    cfg=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();ts=B(cfg[0].split()[1])
    assert q==[tuple(map(B,s.split())) for s in cfg[2:10]]
    epoch=frames[0][0];width0=frames[0][-2];assert frames[0][-1]==width0 and frames[0][2]==frames[0][3]
    assert frames[0][1]==1 and initial_S0>0
    coeff0=gamma/Mref*smax*((ts-frames[0][2])/normal)**alpha*width0
    positive=[f for f in frames if f[-1]>f[-2]];assert len(positive)==27
    seed=A/Mref;own=[];post=[];coefficients=[]
    for f in positive:
        t0,t1,th0,th1,c0,c1,z0,z1=f[:6]+f[-2:];span=t1-t0;width=z1-z0;delta=(ts-th1)-(ts-th0)
        Q0=Q1=scale=psum=D(0);cs=[]
        for x,w in q:
            pay();u=(x+1)/2;y=u*u;z=ts-th0+delta*(1-y);assert z>0
            Q0+=w*y*D('1.5')*(ts-th0)**alpha
            a=D('1.5')*z**alpha;b=alpha*delta*(1-y)*z**(alpha-1)
            Q1+=w*y*(a+b);scale+=w*y*(abs(a)+abs(b));psum+=w*z**alpha/2
            cs.append(seed*width*w*u*z**alpha)
        pad=128*D(2)**-52*(abs(Q0)+scale);assert min(Q0,Q1)>pad
        own.append(seed*width/span.sqrt()*(max(Q0,Q1)+pad));post.append(seed*width/span.sqrt()*psum);coefficients.append(cs)
    def clock(t):
        pay();v=coeff0*(t-epoch).sqrt()
        for f in positive:
            t0,t1,th0,th1,c0,c1,z0,z1=f[:6]+f[-2:]
            if t<=t0:break
            span=t1-t0;elapsed=min(t,t1)-t0;width=(z1-z0)*elapsed/span
            for x,w in q:
                pay();u=(x+1)/2;deficit=ts-th0+((ts-th1)-(ts-th0))*elapsed/span*(1-u*u)
                v+=seed*width*w*u*deficit**alpha*(t-min(t,t1)+elapsed*u*u).sqrt()
        return v
    Tind=clock(now);assert abs(Tind-T)<D('2e-19')
    E=D('2e-15')+256*D(2)**-52*(T+D('2e-15'))
    phi=A*(d+Tind)**alpha/(2*(now-epoch).sqrt())
    phi_low=A*(d+Tind-E)**alpha/(2*(now-epoch).sqrt())
    upper_Darcy=Dcoef*(hp-h-width0);assert phi_low>upper_Darcy
    # Uniform inherited cohort has one activation time and zero birth reference;
    # the theoretical seed amplitude affects T, not this spatial primitive.
    edge1=phi-upper_Darcy;edge0=edge1-Dcoef*width0
    if edge0>=0:extra=width0*edge0+Dcoef*width0*width0/2
    else:extra=max(D(0),edge1)**2/(2*Dcoef)
    omitted_cm=extra*(now-begin);assert omitted_cm>D('2e-15')
    segments=[]
    for j,f in enumerate(positive):
        left=f[0];initial_term=coeff0/(2*(left-epoch).sqrt());bound=initial_term+max(own[j],post[j])
        for k,old in enumerate(positive[:j]):
            for (x,w),coefficient in zip(q,coefficients[k]):
                pay();u=(x+1)/2;age=left-old[1]+(old[1]-old[0])*u*u;assert age>0
                bound+=coefficient/(2*age.sqrt())
        bound*=1+D('1e-12');segments.append(bound)
    past=[]
    for f,L in zip(positive[:-1],segments[:-1]):
        pay();past_base=(hp-f[-1])-h
        cut_margin=Dcoef*past_base-A*alpha*(now-f[0]).sqrt()*L*d**(alpha-1)
        assert cut_margin>0
        past.append(dict(begin=str(f[0]),end=str(f[1]),clock_derivative_upper=str(L),cut_margin=str(cut_margin)))
    # Every segment includes the initial seed, its partial current rule and
    # all previously frozen roots at the segment's left boundary. Their
    # maximum bounds the full chronological birth->now interval.
    pay(len(positive))
    global_M=(coeff0/(2*(positive[0][0]-epoch).sqrt())+sum(max(a,b) for a,b in zip(own,post)))*(1+D('1e-12'))
    envelopes=[];eps=D(2)**-52;time_pad=8*eps*max(1,abs(now))
    for f in positive[:-1]:
        pay();tau=now-f[1];span=f[1]-f[0];speed=(f[-1]-f[-2])/span
        amin=tau-time_pad;amax=now-f[0]+time_pad;assert amin>0
        old_base=hp-f[-1]-h
        lower_base=old_base-2*speed*time_pad-256*eps*(abs(hp)+abs(h)+abs(f[-1]))
        q0=lower_base-speed*tau;assert q0>0
        # Widen both actual current/birth reference budgets and birth-time
        # mapping. This is deliberately looser than either literal error.
        allowance=D('8e-15')+2*global_M*time_pad+256*eps*(abs(Tind)+D('8e-15'))
        shifted=deficit=d+allowance
        b=global_M*q0*(2*alpha-1)-3*shifted*speed
        a=global_M*speed*(2*alpha-3);c=-shifted*q0
        assert a<0 and b<0 and c<0
        upper=A*(shifted+global_M*amin)**alpha/(2*amin.sqrt()*Dcoef*(lower_base+speed*(amin-tau)))
        upper*=1+D('1e-12')
        birth=f[1];actual_gap=d+Tind-clock(birth)
        point=A*actual_gap**alpha/(2*(now-birth).sqrt()*Dcoef*old_base)
        assert point<upper
        envelopes.append(dict(begin=str(f[0]),end=str(f[1]),minimum_age=str(amin),
            maximum_age=str(amax),reference_time_allowance=str(allowance),
            log_derivative_numerator_coefficients=list(map(str,(a,b,c))),
            ratio_upper=str(upper),actual_endpoint_ratio=str(point),strictly_Darcy=upper<1-D('1e-12')))
    assert sum(v['strictly_Darcy'] for v in envelopes)==24
    assert all(D(v['actual_endpoint_ratio'])>1 for v in envelopes[-2:])
    unit=json.loads((ROOT/'young14-source-unit'/(opt+'-result.json')).read_text())
    uv=next(l.split()[1:] for l in unit['trial']['stdout'].splitlines() if l.startswith('STATIC_SEED_SOURCE_VALUES'))
    assert abs(B(uv[1])-extra)<B(uv[4])+D('1e-20')
    elapsed=time.monotonic()-start;assert elapsed<20
    return dict(native_owner_sha256=r['prior']['native_owner_sha256'],young_cut_margin=str(margin),old_Darcy_margin=str(old_margin),
        initial_sorptivity=str(initial_S0),initial_first_frame_width=str(frames[0][-1]-width0),
        clock_native=str(T),clock_independent=str(Tind),clock_difference=str(Tind-T),
        inherited_phi=str(phi),inherited_phi_lower=str(phi_low),inherited_top_Darcy=str(upper_Darcy),
        inherited_excess_rate=str(extra),omitted_inherited_amount_cm=str(omitted_cm),
        past_supports=past,global_clock_derivative_upper=str(global_M),old_Darcy_envelopes=envelopes,work=work,seconds=elapsed)

def run():
    with localcontext() as c:
        c.prec=100;profiles={o:one(o) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    result=dict(status='INDEPENDENT_COARSE_COHORT_SUM_24DARCY_TWO_ACTIVE_SUPPORTS',profiles=profiles,
        finding='Minimal seed contract produces correct inherited excess but source unit and host still genuinely refuse20001work. A new conservative chronological envelope certifies24of26oldgrown supports whollyDarcy; the last2have actual Phi>Darcyat their young endpoints and must retain full max integration.',
        proof='For each actual chronological affine segment, the monotone frozen8pointQendpoint lemma plus inherited seed derivative and all earlier frozen roots bounds Tprime. The initial seed at earliest relevant birth plus the sum of each cohort maximum(partial derivative,frozen right derivative) bounds every chronological time, including gaps; not-yet-born cohorts contribute0and frozen roots decrease. Thus actual raw gap<=d+M*x+E, x=age, with declared reference/time/native allowances. The ratio upper is A*(d+E+M*x)^alpha/[2D*sqrt(x)*(q+v*x)]. Its log derivative numerator has coefficients M*v*(2alpha-3), M*q*(2alpha-1)-3(d+E)v, -(d+E)q; all strictly negative here with q>0, proving decreasing ratio throughout each full support. A padded youngest endpoint ratio<1certifies the whole support; endpoint samples only independently cross-check and expose the2genuine non-Darcy cases. Conditional frozen-rule/Decimal/library analysis, not a formal IEEE or global ODE certificate.',
        native_contract=['Precompute and charge the initial seed derivative at earliest relevant birth plus each cohort maximum partial/frozen derivative. Their sum conservatively covers every segment/gap. Reuse this global bound inside the immutable single source query for both whole-support Darcy certificates and the remaining old cut derivative proofs.','Use current matrix deficit explicitly and widen current/birth reference errors and birth-time/native arithmetic in the ratio bound. Validate finite positive minimum age and Darcy base, positive q and strict negative polynomial coefficients. Unproved/near-boundary cases keep original full integration with remaining budget.','Skip a support only after its full conservative ratio envelope is strictly below1. Keep last2genuinely active supports, inherited analytic excess, original current-born source/cut, exact raw birth references, flux rule and every uncertainty/cell/CP/inventory gate.','Reuse precomputed local derivative bounds in the still-active old cuts instead of recomputing them, never refund/reset/pool source work. No cache in accepted/native state and no cap/tolerance increase.','Qualify actual fixed source point against independent whole max oracle, true budget refusal/rollback, whole coupledstep/native/trajectory and existing baselines before production integration.'],
        implementation_pending=True,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('work',a['work'],'Darcy',sum(v['strictly_Darcy'] for v in a['old_Darcy_envelopes']),'active',2)

if __name__=='__main__':run()
