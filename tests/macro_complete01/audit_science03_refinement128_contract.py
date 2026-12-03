"""Independent uniform old-support Darcy certificate at8literal source points.

No native/source query is added. Only a proposed sufficient inequality is
qualified; unchanged exact young integration and every old fallback stay needed.
"""
import json,time,zlib
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128';B=lambda s:D.from_float(float(s))
def load(p):return json.loads(Path(p).read_text())
def one(opt):
    started=time.monotonic();work=0
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000,'independent route budget'
    route=load(RAW/(opt+'-result.json'));diag=load(ROOT/'refinement128-diagnostic'/(opt+'-result.json'))
    decoded=load(ROOT/'refinement128-diagnostic'/(opt+'-frames.json'))
    assert route['final_sha256'] is None and route['refused_owner_sha256']==diag['initial_owner_sha256']
    assert route['refused_owner_sha256']=='029bfc936027648dd719a02e1bc9a88bbb79264354f80b78bc9e1ef60d46ec11'
    for mode,t in route['runs'].items():
        assert t['seconds']<20 and t['returncode']!=0 and not t.get('timed_out')
        lines=[l.split() for l in t['stdout'].splitlines()]
        assert len([l for l in lines if l and l[0]=='ARRIVAL_FMR_STATE'])==(17 if mode=='write' else 16)
        source=[l for l in lines if l and l[0]=='FMR_SOURCE'];assert source[-1][1:4]==['20001','8','work-limit']
    assert diag['trial']['seconds']<20 and diag['public_module_bytes_exact']
    providers=[l.split() for l in diag['trial']['stderr'].splitlines() if l.lstrip().startswith('REFINE128_PROVIDER')]
    assert len(providers)==8 and providers[0][5]=='6516' and all(l[5]=='770' for l in providers[1:])
    youngs=[l.split() for l in diag['trial']['stderr'].splitlines() if l.lstrip().startswith('REFINE128_YOUNG')]
    assert len(youngs)==8 and youngs[0][2]=='5943' and all(l[2]=='197' for l in youngs[1:])
    assert all(l[4]=='F' and float(l[8])>0 and float(l[9])>0 for l in youngs)
    text=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();ts=B(text[0].split()[1])
    nq=int(text[1]);q=[tuple(map(B,l.split())) for l in text[2:2+nq]]
    eps=D(2)**-52;cases=[]
    for capture in sorted(Path(diag['folder']).glob('point-*.parameters.txt'),key=lambda p:int(p.name.split('-')[1].split('.')[0])):
        vals=list(map(B,capture.read_text().split()));assert len(vals)==28
        h,hp,begin,now,oldwet,wet,d0,d,alpha,normal,gamma,A,Dcoef,base,T,Lold,Lnew,Lmax,Ecache,speed,H,diam,C,Mref,K,shape,parallel,smax=vals
        key=capture.name.removesuffix('.parameters.txt')+'.macro';decoded_run=decoded['runs'][key]
        lines=[l.split() for l in decoded_run['trial']['stdout'].splitlines()]
        frames=[list(map(B,l[2:])) for l in lines if l and l[0]=='ARRIVAL15_FRAME']
        assert len(frames)==36 and frames[0][-2]==frames[0][-1] and frames[0][2]==frames[0][3]
        positive=[f for f in frames if f[-1]>f[-2]];assert len(positive)==35
        initial=A/Mref*(ts-frames[0][2])**alpha*frames[0][-2]
        accum=D(0);tcheck=initial*(now-frames[0][0]).sqrt();old_derivative=D(0)
        old_derivative=initial/(2*(begin-frames[0][0]).sqrt())
        for f in positive:
            pay();t0,t1,th0,th1,w0,w1=f;span=t1-t0;width=w1-w0;def0=ts-th0;def1=ts-th1;delta=def1-def0
            qa=qb=post=D(0);assert min(def0,def1)>0
            for x,w in q:
                pay();u=(x+1)/2;v=u*u;z=def0+delta*(1-v)
                qa+=w*v*D('1.5')*def0**alpha
                qb+=w*v*(D('1.5')*z**alpha+alpha*delta*(1-v)*z**(alpha-1))
                post+=w/2*max(def0,def1)**alpha
                coefficient=A/Mref*width*w*u*z**alpha
                age=now-t1+span*v;tcheck+=coefficient*age.sqrt()
                if t1<=begin:old_derivative+=coefficient/(2*(begin-t1+span*v).sqrt())
            assert min(qa,qb)>0
            # Q is monotone with sign(delta), and every completed positive
            # frozen root derivative decreases after its right endpoint.
            accum+=A/Mref*width/span.sqrt()*max(qa,qb,post)
        earliest=min(f[0] for f in positive);assert earliest>frames[0][0]
        globalM=(accum+initial/(2*(earliest-frames[0][0]).sqrt()))*(1+4096*eps)
        assert abs(tcheck-T)<D('2e-18')
        assert old_derivative<=Lold+4096*eps*max(old_derivative,Lold)
        timepad=8*eps*max(D(1),abs(now));E=D('8e-15')+2*globalM*timepad+256*eps*(abs(T)+D('8e-15'))
        past=positive[:-1];xmin=now-max(f[1] for f in past)-timepad;xmax=now-min(f[0] for f in past)+timepad
        assert 0<xmin<xmax and xmin*globalM<d
        inherited=A*(d+T+E)**alpha/(2*(now-frames[0][0]-timepad).sqrt())
        # f(x)=(d+E+Mx)^alpha/sqrt(x) has a derivative with
        # sign M*x*(2alpha-1)-(d+E). Its interior stationary point,
        # if present, is a MINIMUM for alpha>1/2. Maxima are endpoints.
        endpoints=[A*(d+globalM*x+E)**alpha/(2*x.sqrt()) for x in (xmin,xmax)]
        old_phi=max(inherited,*endpoints)*(1+4096*eps)
        Dmin=Dcoef*(hp-h-oldwet)-512*eps*Dcoef*(abs(hp)+abs(h)+abs(oldwet))
        margin=Dmin-old_phi;assert margin>0
        cases.append(dict(paid_prefix=int(capture.name.split('-')[1].split('.')[0]),capture_sha256=decoded_run['input_sha256'],matrix_head=str(h),
            global_clock_upper=str(globalM),native_current_clock_upper=str(Lmax),independent_clock_difference=str(tcheck-T),
            oldest_and_youngest_ages=list(map(str,(xmin,xmax))),initial_phi_upper=str(inherited),grown_phi_endpoint_upper=list(map(str,endpoints)),
            old_Darcy_lower=str(Dmin),whole_old_support_Darcy_margin=str(margin)))
    assert len(cases)==8
    elapsed=time.monotonic()-started;assert elapsed<20
    native={}
    folder=Path(route['folder'])
    for p in folder.rglob('*.bin'):
        data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little');native[p.relative_to(folder).as_posix()]=sha(p)
    return dict(cases=cases,native=native,inventory=inventory(list(route['runs'].values())),work=work,seconds=elapsed,
        original_young_cost=dict(first_source_total=6516,first_pre_young=5943,later_source_total=770,later_pre_young=197,birth_queries=31,cut_iterations=3),
        owner_sha256=route['refused_owner_sha256'])
def run():
    with localcontext() as c:
        c.prec=100;profiles={o:one(o) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    result=dict(status='SELECTED128_TRUE_STEP18_REFUSAL_AND_UNIFORM_OLD_DARCY_CERTIFICATE_CONTRACT_QUALIFIED',profiles=profiles,
        diagnosis='Original source-equation work20001after8completed sources, before15eventfamily. Full128routeaccepts17proposals; direct/ownfirststepcold/O0/O2exactfullnative accepted owner, no candidate. Readonly isolated18reproduces refusal. First source6516work,5943beforeyoung;7later770work,197beforeyoung. Each exactyoung query uses31birth references/3cutiterations. The next fresh evaluation exhausts budget before reaching young stage; all final same-state refresh work must remain charged.',
        contract='Before expensive refined per-past-birth reference queries, attempt a sufficient uniform all-old-support Darcy proof using the existing paid positive-cohort global derivative envelope, only for its supported static-initial-seed family. Bound every grown age by endpoint maxima of (d+E+Mx)^alpha/(2sqrt(x)); stationary point is a minimum. Bound the inherited age separately using d+Tcurrent+E. Compare with the minimum physical Darcy over all old wet support. If strictproofpasses skip ONLY zero oldexcess/refinedreference work; keep original exactyoung quadrature/rate/currentclock/sourceerror/phase/cache/coupling gates. Unsupported/nonfinite/uncertain cases retain original refinement/integration with actual spent work; exhausted work remains refusal. Do not select by node/attempt/date/budget or change physical max law.',
        implementation_constraints='Reuse the computed query-local globalM in a later old-support fallback to avoid duplicate paid scans when the sufficient Darcy proof fails. Do not set query_clock_bound_valid merely because the new oldproof usedM: that would silently switch the already qualified young integration. No accepted state/codec/default/physical source option/cap/tolerance change. Validate point/native/sourcework equivalence and negative boundary/seed/proof/budget cases before integration.',
        oracle='IndependentDecimal100raw captured candidateframes/source8, positive partial-Q/frozen derivative envelopes plus inherited seed, independentclock/oldderivative recomputation and uniform whole-old-support endpoint proof. All8actualsourcepoints strictlypass. Conditional arithmetic/library/frozenrule certificate, not IEEE/globalODE or a complete128trajectory.',
        implementation_pending=True,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('independentwork',a['work'],'minimum_margin',min(D(c['whole_old_support_Darcy_margin']) for c in a['cases']))
if __name__=='__main__':run()
