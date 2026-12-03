"""Independent frozen-rule clock and inherited/past-support contract at true refusal."""
import json,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'young14-old-guard'
B=lambda s:D.from_float(float(s))

def one(opt):
    start=time.monotonic();work=0
    def pay(n=1):
        nonlocal work
        work+=n
        if work>20000:raise RuntimeError('independent source budget')
    r=json.loads((RAW/(opt+'-result.json')).read_text());trial=r['trial']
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
    elapsed=time.monotonic()-start;assert elapsed<20
    return dict(native_owner_sha256=r['prior']['native_owner_sha256'],young_cut_margin=str(margin),old_Darcy_margin=str(old_margin),
        initial_sorptivity=str(initial_S0),initial_first_frame_width=str(frames[0][-1]-width0),
        clock_native=str(T),clock_independent=str(Tind),clock_difference=str(Tind-T),
        inherited_phi=str(phi),inherited_phi_lower=str(phi_low),inherited_top_Darcy=str(upper_Darcy),
        inherited_excess_rate=str(extra),omitted_inherited_amount_cm=str(omitted_cm),
        past_supports=past,work=work,seconds=elapsed)

def run():
    with localcontext() as c:
        c.prec=100;profiles={o:one(o) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    result=dict(status='YOUNG14_POSITIVE_YOUNG_MARGIN_OLD_INHERITED_MAX_FALLBACK_CONTRACT_IDENTIFIED',profiles=profiles,
        finding='Refusal is the old-support disjunct, not a negative young cut derivative: youngmargin>0, oldDarcy margin<0,initialS0>0, first physical frame has zero contact growth. Existing fallback only admits initialS0==0. The uniform inherited positive Phi exceeds Darcy near the top and gives non-negligible inventory correction; dropping it is not allowed.',
        independent='Decimal100reconstructs actual frozen8point chronological clock plus nonzero initial sqrt-age seed and agrees with literal native reference. Analytic inherited spatial max primitive is valid for one uniform activation age/zero birth-reference irrespective of initialS0. All26past-grown supports have positive sufficient cut margins when their actual partial/frozen-source derivative envelope INCLUDES the inherited seed derivative. Conditional numerical/library/source rule analysis, not a global IEEE/continuum-time certificate.',
        minimal_contract=['Admit existing integrate_past_support fallback for nonzero initialS0only when the entire first frame has no contact growth; initial seed remains in actual T/current/past reference reconstruction. Keep original zero-initial case unchanged.','Add the inherited initial seed derivative coefficient/(2sqrt(anchor-activation)) to interval_clock_bound for every positive inherited domain. Charge every added term. If anchor<=activation for positive coefficient, refuse rather than use an unbounded derivative.','First non-growing frame is skipped by past cohort integration, so no incorrect first-frame pure-power clock assumption can be activated for nonzero seed. Do not remove the initialS0gate unconditionally.','Keep current-born source proof/root, per-past-cohort cut proof, original raw birth references, positive flux rule, all uncertainty,20000work/64roots/256boxes and fresh cell/macro/inventory guards unchanged.','Before admission: qualify literalstep14newsource/oracle and complete physical attempt, genuine refusal/rollback/directretry, own native/trajectory, original16/32preservation O0/O2. No field or full application claim.'],
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print(json.dumps(a,indent=2))

if __name__=='__main__':run()
