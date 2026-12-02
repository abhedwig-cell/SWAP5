"""Algebraic frozen reference-clock bounds at the actual grown-prefix frontier.

No model period, source-rule change, candidate construction or publication.
"""
import json
import math
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,RECORD,COMPILER,command,sha
from run_science03_young_bound import RAW as PREVIOUS
from run_science03_geometry import RES

RAW=PREVIOUS.parent/'grown-clock';RAW.mkdir(exist_ok=True)


def run():
    contract=RECORD/'SCIENCE03_CANDIDATE_FRONTIER_CONTRACT.json'
    frontier=json.loads(contract.read_text())
    diagnostic=json.loads((PREVIOUS/'before/O0-result.json').read_text())
    rows=[s.split() for r in diagnostic['runs'] for s in r['stderr'].splitlines()]
    source=[s[1:] for s in rows if s and s[0]=='GROWING_YOUNG_SOURCE_RULE']
    with localcontext() as ctx:
        ctx.prec=80
        B=lambda x:D.from_float(float(x))
        F=B(.95);C=B(.05);ts=B(.405);tr=B(.055);diam=D(10)
        alpha=B(.7873493975544719);smax=B(2.129973435840454)
        gamma=4*(1-C).sqrt()/diam;normal=ts-tr;A=gamma*smax/normal**alpha
        p=frontier['profiles']['O0'];frames=p['active_prefix'];v=list(map(B,p['trial'][4:]))
        begin,end=v[:2];theta_start=v[6];stock_start=v[8];oldwet=stock_start/C
        d0=ts-theta_start;dmass=F*d0;rule=[tuple(map(B,r)) for r in source]
        def qshape(def0,def1):
            delta=def1-def0
            endpoint=sum(w*((x+1)/2)**2*(D('1.5')*(def0+delta*(1-((x+1)/2)**2))**alpha+
                alpha*delta*(1-((x+1)/2)**2)*(def0+delta*(1-((x+1)/2)**2))**(alpha-1)) for x,w in rule)
            origin=D('1.5')*def0**alpha*sum(w*((x+1)/2)**2 for x,w in rule)
            assert min(origin,endpoint)>0
            return min(origin,endpoint),max(origin,endpoint)
        # Completed reference frames are positive shifted-root clock terms.
        # Keep their continuous physical birth supports separate.
        first=list(map(B,frames[0][4:]));grown=list(map(B,frames[1][4:]))
        initial_coefficient=gamma*smax*((ts-first[2])/normal)**alpha*first[4]/F
        terms=[(D(0),initial_coefficient,'inherited')]
        width=grown[5]-grown[4];span=grown[1]-grown[0]
        for j,(x,w) in enumerate(rule):
            u=(x+1)/2;q=1-u*u;birth=grown[1]-span*u*u
            birth_deficit=(ts-grown[2])+((ts-grown[3])-(ts-grown[2]))*q
            coefficient=gamma/F*width*w*u*smax*(birth_deficit/normal)**alpha
            assert coefficient>0 and birth<begin
            terms.append((birth,coefficient,'frame3-source'+str(j+1)))
        clock=lambda time:sum(c*(time-b).sqrt() for b,c,label in terms)
        derivative=lambda time:sum(c/(2*(time-b).sqrt()) for b,c,label in terms)
        curvature=lambda time:sum(c/(4*(time-b)**D('1.5')) for b,c,label in terms)
        # Actual frozen completed-frame endpoint identities follow by direct
        # substitution. Decimal80 independently checks the emitted native T.
        same=json.loads((PREVIOUS/'after/O0-result.json').read_text())
        r=next(r for r in same['independent_audit']['records'] if not r['independent_source'])
        assert B(r['end'])==begin and B(r['actual_water'][0])==stock_start
        p1=0;p2=0;p2eta=0;eta=D('.05')
        for x,w in rule:
            u=(x+1)/2;q=1-u*u;y=u*u;seed=w*u*u
            p1+=seed*(D('1.5')*y**alpha-alpha*q*y**(alpha-1))
            p2+=seed*(D('.75')*y**alpha-3*alpha*q*y**(alpha-1)+alpha*(alpha-1)*q*q*y**(alpha-2))
            y=1-eta*q
            p2eta+=seed*(D('.75')*y**alpha-3*alpha*eta*q*y**(alpha-1)+alpha*(alpha-1)*eta*eta*q*q*y**(alpha-2))
        assert p1>0 and p2eta>0
        lower=begin+dmass
        cases={}
        for name,now in [('water-lower',lower),('remaining-upper',end),('original-event-day',B(1.0000106815981324))]:
            dt=now-begin;wet=(stock_start+(dt-dmass))/C;speed=(wet-oldwet)/dt
            assert wet>=oldwet and now>begin
            young_coefficient=gamma*smax*speed*d0**alpha/(F*normal**alpha)
            young_T=young_coefficient*dt**D('1.5')*sum(w*((x+1)/2)**(2+2*alpha) for x,w in rule)
            mean_lower=derivative(now)+D(2)/3*young_coefficient*dt.sqrt()*p1
            bminus=curvature(begin)+young_coefficient*max(D(0),-p2)/(eta*dt).sqrt()
            cut_margin=2*D('.12')*speed*(3-2*alpha)-A*alpha*bminus*mean_lower**(alpha-1)*dt**(alpha-D('.5'))
            # Existing past-cut proof can replace its unnecessarily global
            # d^(alpha-1) by the actual positive gap to the old frame endpoint.
            qmin,qmax=qshape(ts-grown[2],ts-grown[3])
            old_derivative=initial_coefficient/2+gamma/F*(width/span)*span.sqrt()*smax/normal**alpha*qmax
            positive_gap=clock(now)+young_T-clock(begin)
            past_margin=D('.12')*(wet-grown[5])-A*alpha*(now-grown[0]).sqrt()*old_derivative*positive_gap**(alpha-1)
            # old G(u)=A*gap^alpha-2*u*D*(base+vold*(u²-tau)).
            # At u>=sqrt(tau), its Darcy derivative/2 is at least
            # D*(base+2*vold*tau), not merely D*base.
            past_full_margin=past_margin+2*D('.12')*(width/span)*(now-grown[1])
            cases[name]=dict(day=str(now),duration=str(dt),wet=str(wet),speed=str(speed),
                prefix_clock=str(clock(now)),young_clock=str(young_T),prefix_derivative_lower=str(derivative(now)),
                prefix_derivative_upper=str(derivative(begin)),prefix_negative_curvature_upper=str(curvature(begin)),
                weighted_mean_lower=str(mean_lower),negative_curvature_upper=str(bminus),weighted_cut_margin=str(cut_margin),
                actual_past_gap_lower=str(positive_gap),past_cut_margin=str(past_margin),
                past_complete_darcy_derivative_margin=str(past_full_margin))
        result=dict(status='GROWN_PREFIX_SHIFTED_ROOT_CLOCK_BOUNDS_ASSESSED',
            source_contract_sha256=sha(contract),prefix_terms=[dict(birth=str(b),coefficient=str(c),role=label) for b,c,label in terms],
            prefix_clock_at_begin=str(clock(begin)),prefix_p1=str(p1),prefix_p2=str(p2),prefix_p2eta=str(p2eta),cases=cases,
            contract='For t>=prefix_end, reference=sum c*sqrt(t-b), c>=0,b<prefix_end. Thus Tprime decreases and -Tsecond decreases; endpoint bounds hold on the entire selected interval. Coefficients reconstruct the declared frozen positive reference rule only; physical past-grown max support stays continuous.',
            scope='Decimal80 frozen-real algebra and selected actual prefix. No asserted source/quadrature/IEEE/ODE/root/candidate certificate; nonpositive margins remain refusals. Original budget rules unchanged.',
            original_periods_launched=0,full_macro_goal_achieved=False)
        # A stronger whole-family scalar water argument avoids extending
        # the old static-age negative-Phi bound to new physical births.
        lower_head=(F+D('.12')*(oldwet+D('.5')))/(F+D('.12'))
        face_lower=F*(lower_head-1)
        assert face_lower>0
        result['boundary_water_family_contract']=dict(
            assumptions='Same two-cell fixed geometry, homogeneous Ksat, upper terminal h0, lower signed Youngs SAT wall, fixed positive macro inflow R, zero typed matrix source/external flux. dt>=dmass/R, width=(R*dt-dmass)/C>=0. Frozen positive prefix clock and source8 P1(1)>0. This is the declared endpoint family, not an exact ODE trajectory.',
            past_support='Every prior physical birth has fixed tb<=begin and fixed Tbirth. Tnow(dt) increases, since the prefix is a positive shifted-root sum and the pending endpoint clock is K*width*sqrt(dt)*P0(1). Thus dt*Phi=A*dt*(Tnow-Tbirth)^alpha/(2*sqrt(dt+begin-tb)) increases: dt/sqrt(dt+a) has positive derivative and the reference gap is nondecreasing. dt*Darcy=E*dt*(wet(dt)-z) also increases for fixed z<=oldwet. Their max and its integral over the unchanged old physical support are nondecreasing.',
            pending_support='Use a fixed physical birth fraction r in[0,1]. For each prefix clock term, Gold/sqrt(dt)=c*(sqrt(a/dt+1)-sqrt(a/dt+r)) is nondecreasing in dt. Gnew/sqrt(dt)=K*width*(P0(1)-r^1.5*P0(r)) is nondecreasing, since P1(1)>0 and the frozen-rule Q is decreasing on r with positive endpoint minimum. Therefore gap/sqrt(dt) is nondecreasing. dt*width*Phi is proportional to width*dt^((alpha+1)/2)*(gap/sqrt(dt))^alpha and increases. dt*width*Darcy=E*dt*width²*(1-r) increases. Pointwise max followed by integration on the fixed r interval preserves monotonicity. alpha>.5 gives a finite zero-age terminal limit.',
            strict_margin='The lower saturated row gives h2=(F+E*(wet+.5))/(F+E), so face=F*(h2-1) increases with wet. d(dt*face)/d(dt)>=face(oldwet)>0. Adding the two nondecreasing wall integrals makes the boundary water residual strictly decreasing throughout the whole admissible family.',
            matrix_face_strict_lower_cm_per_day=str(face_lower),
            limitation='Frozen-real uniqueness only under these explicit gates. Requires a native family/source binding and rigorous-enough source/cut enclosures before implementation/admission. It does not repair negative weighted-cut margins or prove phase ordering, IEEE behavior or field trajectories.')
        # A two-interval certificate covers the full duration family without
        # discarding the failed global derivative bound at its lower endpoint.
        min_time=dmass;split=2*min_time;max_time=end-begin
        global_mean=initial_coefficient/(2*end.sqrt())
        beta=3-2*alpha;speed_limit=1/C
        K=gamma*smax*d0**alpha/(F*normal**alpha)
        first_end=min(split,max_time)
        first_speed=(first_end-dmass)/(C*first_end)
        whole_phi_margin=A*global_mean**alpha-2*D('.12')*first_speed*first_end**(beta/2)
        assert whole_phi_margin>0
        cut_uniform=None
        if max_time>split:
            negative=curvature(begin)*max_time**(alpha-D('.5'))+K*speed_limit*max(D(0),-p2)/eta.sqrt()*split**(alpha-1)
            cut_uniform=2*D('.12')*(1/(2*C))*beta-A*alpha*global_mean**(alpha-1)*negative
            assert cut_uniform>0
        _,past_q_upper=qshape(ts-grown[2],ts-grown[3])
        past_clock_upper=initial_coefficient/2+gamma/F*(width/span)*span.sqrt()*smax/normal**alpha*past_q_upper
        old_speed=width/span
        darcy_ratio=max(D(1),speed_limit/old_speed)
        crossing_margin=2-darcy_ratio*max(D(0),2*alpha*past_clock_upper/global_mean-1)
        assert crossing_margin>0
        result['whole_family_cut_contract']=dict(
            time_lower=str(min_time),split_duration=str(split),time_upper=str(max_time),
            uniform_inherited_derivative_lower=str(global_mean),
            short_interval_whole_young_phi_margin=str(whole_phi_margin),
            long_interval_weighted_young_cut_margin=str(cut_uniform),
            past_zero_crossing_margin=str(crossing_margin),
            young_proof='On[tmin,2*tmin], bound speed by its endpoint and mean below by the inherited derivative at the final day: H>=A*m^alpha-2*D*vmax*(2*tmin)^((3-2alpha)/2)>0, so all young support uses Phi. On[2*tmin,tmax], speed>=R/(2C); bound bminus*t^(alpha-.5) by curvature_prefix*tmax^(alpha-.5)+K*(R/C)*(-P2)+/sqrt(eta)*(2*tmin)^(alpha-1). The resulting weighted derivative margin is positive. P1/P2 properties are those of the same frozen source8 rule.',
            past_proof='For the actual past-grown frame, G(u)=A*gap^alpha-2*u*D*delta, delta=base+vold*(u²-tau), u²>=tau. At any zero, Gprime/(2D)=delta*(2alpha*Tprime_birth/(gap/u²)-1)-2*vold*u². Every historical clock derivative is at least m from inherited contact; Tprime_birth<=L on the whole past frame, and delta/(vold*u²)<=max(1,R/(C*vold)). The positive crossing margin2-ratio*max(0,2alpha*L/m-1) implies every zero is a strict downward crossing. Continuity then gives at most one cut even when the older global derivative margin fails. Endpoint signs determine whole-Phi, whole-Darcy or one genuine bracket.',
            limitation='Frozen-real selected-family algebra, not yet native endpoint-source integration, floating enclosure, phase ordering or FMR admission. Old global derivative negatives remain preserved as insufficient proofs, not evidence of physical multiple roots.')
        (RAW/'clock-bounds.json').write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps({k:{n:r[n] for n in ('duration','weighted_cut_margin','past_cut_margin','past_complete_darcy_derivative_margin')} for k,r in cases.items()},indent=2))


def native(opt):
    c=json.loads((RECORD/'SCIENCE03_CANDIDATE_FRONTIER_CONTRACT.json').read_text())['profiles'][opt]
    v=c['trial'][4:];frames=[r[4:] for r in c['active_prefix']]
    diagnostics=json.loads((PREVIOUS/'before'/(opt+'-result.json')).read_text())
    rows=[s.split() for r in diagnostics['runs'] for s in r['stderr'].splitlines()]
    rule=[s[1:] for s in rows if s and s[0]=='GROWING_YOUNG_SOURCE_RULE']
    head=[v[0],'0','0','1','10',repr(.95),repr(.405),repr(.055),repr(2.129973435840454),repr(.7873493975544719),'1',v[1]]
    data=[['2','8'],head,*rule]
    for r in frames:data.append([*r[:4],repr(.05),repr(.05),'0','0',*r[4:]])
    path=RAW/(opt+'-input.txt');path.write_text('\n'.join(' '.join(r) for r in data)+'\n')
    folder=Path(RES[opt]['path'])/'worker-science03-grown-clock';folder.mkdir(exist_ok=True)
    process=REPO/'src/process/macropore'
    sources=[REPO/'src/runtime/mod_macropore_continuation_state.f90',process/'mod_macropore_material_reference.f90',
        process/'mod_macropore_history_reference.f90',process/'mod_macropore_material_age_cache.f90',
        process/'mod_macropore_history_prefix_cache.f90',Path(__file__).with_name('science03_grown_clock_probe.f90')]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'native.exe';build=command([COMPILER,*flags,*sources,'-o',exe],folder)
    result=dict(compile=build,source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources})
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert build['returncode']==0,build
    result.update(executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(path),native=command([exe,path],folder))
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert result['native']['returncode']==0,result['native']
    print(result['native']['stdout'])


if __name__=='__main__':
    if len(sys.argv)>1:native(sys.argv[1])
    else:run()
