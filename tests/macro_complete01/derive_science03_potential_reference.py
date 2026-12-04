"""One-budget controlledK100 complete CURRENT NEWBORN max-flux proposal."""
import heapq,json,time,sys,struct,math
from science03_prefix_reversal import evaluate_prefix_reversal
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_current_group_recurrence import CurrentGroupRecurrence
from science03_hyperbolic_window_context import m
from derive_science03_pooled_outer_enclosure import Disc,Unsupported
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'potential-reference';RAW.mkdir(exist_ok=True)
def run(cap=20000):
    cap=int(cap);assert 1<=cap<=20000;mp.mp.dps=75;started=time.monotonic();i=1
    while (RAW/f'combined-{i:03d}.json').exists():i+=1
    out=RAW/f'combined-{i:03d}.json';native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);data=parse(input.read_bytes())
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];s=CurrentGroupRecurrence(input.read_bytes(),text,cap);o=s.o
    ts,tr,sm,alpha,H,diam,p1,p2,M=s.cfg;deficit=ts-mp.mpf(data['frames'][-2]['time'][3]);gammaq=mp.sqrt(1-sum(s.o.groups[-1][0]['c1'])/H)
    domains=s.context.raw[-1][2];walls=[4*p/diam*gammaq for p in (p1,p2)];rmax=[mp.sqrt(d['Lq']) for d in s.new]
    moisture=mp.mpf(float(.33))+(1-mp.mpf(float(.33)))*(1-(deficit/(ts-tr))**alpha)
    bulk=[8*mp.mpf(float(.15))*p/diam**2*moisture for p in (p1,p2)];heads=[]
    for d in range(2):
        rem=sum(data['water'][d::2]);gwl=0.
        for j in (1,0):
            c=data['capacity'][2*j+d]
            if rem>=c:rem-=c;gwl+=1.
            else:gwl+=rem/c;break
        heads.append(mp.mpf(gwl-1))
    for _ in range(12):o.pay()
    Wmax,Emax=s.evaluate_delta(s.q-s.t0);guard=mp.mpf('1e-35');rho=mp.mpf(4);serial=0;attempts=[];heap=[];failure=None
    cache={};observations=[];completed=[];pending=[];partition_attempts=0;partition_work=None;regions=[];chosen=[];darcy_values=[mp.mpf(0),mp.mpf(0)];darcy_errors=[mp.mpf(0),mp.mpf(0)];excess=[mp.mpf(0),mp.mpf(0)];charts=[]
    margin=mp.mpf('1e-30');target=mp.mpf('1e-17')
    def endpoint(R):
        o.pay();key=R._mpf_
        if key in cache:return cache[key]
        before=o.work;v,e=s.evaluate_delta(R*R);o.pay();cache[key]=(v,e)
        observations.append(dict(root=mp.nstr(R,90),reference=str(v),reference_error=str(e),fresh_work=o.work-before));return v,e
    def phi_bounds(R):
        v,e=endpoint(R)
        return [(w*sm*((deficit+v-e)/(ts-tr))**alpha-margin,w*sm*((deficit+v+e)/(ts-tr))**alpha+margin) for w in walls]
    def darcy_value(d,R):
        o.pay();A,B,C,D=map(m,domains[d]);born=s.q-R*R;f=(born-s.t0)/s.span;z=H*(A+f*B)/(C+f*D)
        return 2*R*bulk[d]*100*(heads[d]-z-mp.mpf(float(-.2)))
    def make(d,a,b,depth):
        nonlocal serial,partition_attempts
        o.pay();pa=phi_bounds(a)[d];pb=phi_bounds(b)[d];da=darcy_value(d,a);db=darcy_value(d,b)
        assert da>=-margin and db>=da-margin and pb[1]>=pa[0]
        kind='phi' if pa[0]>db+margin else 'darcy' if da-margin>pb[1] else 'unresolved'
        A,B,C,D=map(m,domains[d]);Ca=C+(s.q-a*a-s.t0)/s.span*D;Cb=C+(s.q-b*b-s.t0)/s.span*D
        Fmax=(B*C-A*D)/(s.span*min(Ca,Cb)**2);bound=(b-a)*H*Fmax*max(0,db+margin-pa[0])+margin*(b-a)
        r=dict(domain=d+1,left=mp.nstr(a,90),right=mp.nstr(b,90),depth=depth,kind=kind,phi_lower=str(pa[0]),phi_upper=str(pb[1]),darcy_lower=str(da-margin),darcy_upper=str(db+margin),max_excess_bound=str(bound))
        serial+=1;partition_attempts+=1;return (-bound,serial,r)
    monotone=[]
    for domain in s.new:
        for _ in range(4):s.o.pay()
        aa,cc=domain['a'],domain['c'];Lq=domain['Lq']
        sign0=2*cc-alpha*aa;sign1=sign0+aa*cc*(alpha-2)*Lq
        if min(sign0.c-sign0.r,sign1.c-sign1.r)<=0:raise Unsupported('real production monotonicity')
        GammaE=mp.sqrt(1-(s.capacity0+s.capacity_slope*(domain['E']-s.t0))/H)
        fq=(1-aa*Lq).power(alpha)/((1-cc*Lq)*(1-cc*Lq))
        factor=(Disc(gammaq,mp.mpf('1e-60'))/Disc(GammaE,mp.mpf('1e-60'))*fq).upper()*(1+guard)
        monotone.append(factor)
    oldlo=sum(s.old)*gammaq/(2*mp.sqrt(s.q));oldhi=sum(s.old)*mp.sqrt(1-s.capacity0/H)/(2*mp.sqrt(s.t0))
    # Gamma(t)/sqrt(t) is decreasing when its squared affine numerator
    # has positive intercept: gamma(t)^2=A+B*t, A>0.
    if 1-(s.capacity0-s.capacity_slope*s.t0)/H<=0:raise Unsupported('old production monotonicity')
    def real_window_interval(delta):
        s.o.pay();lo=delta*oldlo;hi=delta*oldhi
        for domain,factor in zip(s.new,monotone):
            s.o.pay();Lq=domain['Lq'];z=min(delta,Lq)/Lq
            difference=Lq**mp.mpf('1.5') if z==1 else -Lq**mp.mpf('1.5')*mp.expm1(mp.mpf('1.5')*mp.log1p(-z))
            lo+=(domain['K'].c-domain['K'].r)*mp.mpf(2)/3*difference
            hi+=domain['K'].upper()*factor*mp.mpf(2)/3*difference
        return lo-guard,hi+guard

    def D(x):return Disc(x,mp.mpf('1e-60')*max(1,abs(x)))
    def poly(coeff,V):
        centre=mp.mpf(0);radius=mp.mpf(0)
        for k in range(len(coeff)):
            t=mp.mpf(0)
            for j in range(k,len(coeff)):
                s.o.pay();t+=mp.binomial(j,k)*coeff[j]*V.c**(j-k)
            if k==0:centre=t
            else:radius+=abs(t)*V.r**k
        return Disc(centre,radius+guard)
    def geometry(chart,V):
        gv=V
        R=D(chart['lo'])+D(chart['hi']-chart['lo'])*gv
        Rp=D(chart['hi']-chart['lo'])
        born=D(s.q)-R*R;Gamma=(1-(D(s.capacity0)+D(s.capacity_slope)*(born-s.t0))/H).power(mp.mpf('.5'))
        return R,Rp,born,Gamma
    def upper_modulus(chart,a,b):
        s.o.pay();mid=(a+b)/2;r=(b-a)*(rho+1/rho)/4;V=Disc(mid,r)
        R,Rp,born,Gamma=geometry(chart,V)
        if born.c<=born.r:raise Unsupported('old time contour')
        tprime=sum(abs(pref) for pref in s.old)*Gamma.upper()/(2*mp.sqrt(born.c-born.r))
        fd={};birth_proofs=[]
        for d in chart['reference_active']:
            s.o.pay();domain=s.new[d];L=born-domain['E'];A,B,C,DD=map(m,domains[d])
            capacity=D(C)+(born-s.t0)/s.span*DD
            fd[d]=D(B*C-A*DD)/(D(s.span)*capacity*capacity)
            if L.c>L.r:root=L.power(mp.mpf('.5')).upper();Lnorm=L.upper();factor='regular'
            else:raise Unsupported('unfactored positive-birth contour')
            aa,cc=domain['a'].upper(),domain['c'].upper()
            if max(aa,cc)*Lnorm>=1:raise Unsupported('Abel constitutive contour')
            birth_proofs.append(dict(domain=d+1,mode=factor,root_modulus=str(root),birth_span_modulus=str(Lnorm),a_modulus=str(aa),c_modulus=str(cc)))
            GammaE=mp.sqrt(1-(s.capacity0+s.capacity_slope*(domain['E']-s.t0))/H)-mp.mpf('1e-60')
            tprime+=domain['K'].upper()*Gamma.upper()/GammaE*root*(1+aa*Lnorm)**alpha/(1-cc*Lnorm)**2
        derivative=2*R.upper()*Rp.upper()*tprime*(1+guard)
        if r*derivative>=deficit+Wmax+Emax+guard:raise Unsupported('gap preflight')
        # Paid real-centre observation, combined with a complex derivative
        # bound valid throughout the whole enclosing disc.
        v=mid;gv=v
        root=chart['lo']+(chart['hi']-chart['lo'])*gv;wl,wu=real_window_interval(root*root)
        gap=Disc(deficit+(wl+wu)/2,(wu-wl)/2+r*derivative+guard)
        normalized=(gap/(ts-tr)).power(alpha)
        by_domain=[mp.mpf(0),mp.mpf(0)]
        for d in chart['active']:
            F=fd[d];by_domain[d]=(D(walls[d])*sm*normalized*F*H*Rp).upper()
        bound=sum(by_domain)
        return bound,dict(birth_proofs=birth_proofs,birth_centre=str(born.c),birth_radius=str(born.r),Gamma_centre=str(Gamma.c),Gamma_radius=str(Gamma.r),domain_moduli=list(map(str,by_domain)),mid=str(mid),radius=str(r),root_centre=str(R.c),root_radius=str(R.r),gap_centre=str(gap.c),gap_radius=str(gap.r),real_window_lower=str(wl),real_window_upper=str(wu),derivative_modulus=str(derivative),modulus=str(bound))
    def point(chart,v):
        s.o.pay();gv=v
        R=chart['lo']+(chart['hi']-chart['lo'])*gv;Rp=chart['hi']-chart['lo']
        w,e=s.evaluate_delta(R*R);gap=Disc(deficit+w,e+guard);result=Disc(0);parts=[Disc(0),Disc(0)];born=s.q-R*R
        for d in chart['active']:
            s.o.pay();A,B,C,DD=map(m,domains[d]);capacity=D(C)+(D(born)-s.t0)/s.span*DD
            F=D(B*C-A*DD)/(D(s.span)*capacity*capacity)
            parts[d]=D(walls[d])*sm*(gap/(ts-tr)).power(alpha)*F*H*D(Rp)
            result=result+parts[d]
        return result,parts
    def panel(ci,a,b,depth):
        nonlocal serial
        before=s.o.work;s.o.pay();chart=charts[ci];width=b-a;U=mp.mpf(0);Udom=[mp.mpf(0),mp.mpf(0)]
        for d in chart['active']:
            A,B,C,DD=map(m,domains[d]);Fd=(B*C-A*DD)/(s.span*min(C,C+DD)**2)
            Udom[d]=walls[d]*sm*((deficit+Wmax+Emax)/(ts-tr))**alpha*Fd*H*(chart['hi']-chart['lo'])*mp.mpf('1');U+=Udom[d]
        value=U*width/2;error=value;inner=mp.mpf(0);outer=error;proof=None;reason=None;method='positive_range';values_dom=[u*width/2 for u in Udom];errors_dom=values_dom.copy()
        try:
            bound,proof=upper_modulus(chart,a,b)
            outer=4*width*bound*rho**(-28)/(1-1/rho)
            sampled=mp.mpf(0);inner=mp.mpf(0);sdom=[mp.mpf(0),mp.mpf(0)];edom=[mp.mpf(0),mp.mpf(0)]
            for x,w in zip(s.nodes,s.weights):
                v=(a+b)/2+width*x/2;result,parts=point(chart,v);sampled+=w*result.c*width/2;inner+=abs(w)*result.r*width/2
                for d in chart['active']:
                    s.o.pay();sdom[d]+=w*parts[d].c*width/2;edom[d]+=abs(w)*parts[d].r*width/2
            allowance=outer+inner+guard*width*(1+abs(sampled))
            if allowance<error:
                value=sampled;error=allowance;method='analytic_gauss';values_dom=sdom
                errors_dom=[4*width*mp.mpf(proof['domain_moduli'][d])*rho**(-28)/(1-1/rho)+edom[d]+guard*width*(1+abs(sdom[d])) for d in range(2)]
        except Unsupported as exc:reason=str(exc)
        serial+=1;r=dict(chart=ci,left=str(a),right=str(b),depth=depth,value=str(value),error=str(error),outer_error=str(outer),inner_error=str(inner),method=method,reason=reason,proof=proof,domain_values=list(map(str,values_dom)),domain_errors=list(map(str,errors_dom)),work=s.o.work-before)
        attempts.append(r);return (-error,serial,r)
    def persist(status):
        result=dict(status=status,reason=failure,work=o.work,cap=cap,seconds=time.monotonic()-started,preparation_work=s.preparation_work,
            partition_work=partition_work,partition_attempts=partition_attempts,regions=regions,partition_pending=[t[2] for t in pending],observations=observations,
            chosen_phi=chosen,charts=[dict(lo=str(c['lo']),hi=str(c['hi']),active=list(c['active']),reference_active=list(c['reference_active'])) for c in charts],
            darcy_values=list(map(str,darcy_values)),darcy_errors=list(map(str,darcy_errors)),max_excess_bounds=list(map(str,excess)),
            attempts=attempts,panels=[t[2] for t in heap],input_sha256=sha(input),record_sha256=sha(record),source_sha256=sha(__file__),source_dependencies={name:sha(Path(__file__).with_name(name)) for name in ('science03_current_group_series.py','science03_current_group_polynomial.py','science03_current_group_recurrence.py','science03_prefix_reversal.py')},
            full_physical_source_qualified=False,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,native_implementation=False,original_periods_launched=0,full_macro_goal_achieved=False)
        out.write_text(json.dumps(result,indent=2)+'\n');return result
    persist('PREPARED')
    try:
        for d in range(2):heapq.heappush(pending,make(d,mp.mpf(0),rmax[d],0))
        while pending:
            if len(pending)+len(completed)>=256:raise RuntimeError('panel limit')
            for t in list(pending):
                if t[2]['kind']!='unresolved':pending.remove(t);completed.append(t[2])
            heapq.heapify(pending)
            if sum(-t[0] for t in pending)<=target:break
            _,_,r=heapq.heappop(pending)
            if r['depth']>=64:raise RuntimeError('depth limit')
            a,b=mp.mpf(r['left']),mp.mpf(r['right']);mid=(a+b)/2
            for lo,hi in ((a,mid),(mid,b)):heapq.heappush(pending,make(r['domain']-1,lo,hi,r['depth']+1))
        regions=completed+[t[2] for t in pending];partition_work=o.work
        for d in range(2):
            selected=[];certified=[]
            for r in sorted((r for r in regions if r['domain']==d+1),key=lambda r:mp.mpf(r['left'])):
                o.pay();a,b=mp.mpf(r['left']),mp.mpf(r['right']);group=certified if r['kind']=='darcy' else selected
                if group and group[-1][1]==a:group[-1][1]=b
                else:group.append([a,b])
                if r['kind']=='unresolved':excess[d]+=mp.mpf(r['max_excess_bound'])
            chosen.append([[mp.nstr(a,90),mp.nstr(b,90)] for a,b in selected])
            for a,b in certified:
                for _ in range(4):o.pay()
                A,B,C,DD=map(m,domains[d])
                def height(R):
                    f=(s.q-R*R-s.t0)/s.span;return H*(D(A)+D(B)*f)/(D(C)+D(DD)*f)
                za,zb=height(a),height(b);head=D(heads[d])-mp.mpf(float(-.2))
                value=D(bulk[d]*100)*(head*(za-zb)-(za*za-zb*zb)/2)
                assert value.c>=0;darcy_values[d]+=value.c;darcy_errors[d]+=value.r+guard
        boundaries=sorted(set(mp.mpf(x) for group in chosen for pair in group for x in pair))
        for lo,hi in zip(boundaries,boundaries[1:]):
            o.pay();mid=(lo+hi)/2
            active=tuple(d for d in range(2) if any(mp.mpf(a)<=mid<=mp.mpf(b) for a,b in chosen[d]))
            if not active:continue
            reference_active=tuple(d for d in range(2) if hi<rmax[d])
            if len(reference_active)!=2:raise Unsupported('selected strict pre-entry phi chart family')
            charts.append(dict(lo=lo,hi=hi,active=active,reference_active=reference_active))
        for ci in range(len(charts)):heapq.heappush(heap,panel(ci,mp.mpf(0),mp.mpf(1),0))
        while -sum(t[0] for t in heap)+sum(excess)+sum(darcy_errors)>mp.mpf('2e-15'):
            if len(heap)+len(regions)>=256:raise RuntimeError('panel limit')
            _,_,p=heapq.heappop(heap)
            if p['depth']>=64:raise RuntimeError('depth limit')
            a,b=mp.mpf(p['left']),mp.mpf(p['right']);mid=(a+b)/2
            children=[panel(p['chart'],lo,hi,p['depth']+1) for lo,hi in ((a,mid),(mid,b))]
            for child in children:heapq.heappush(heap,child)
            persist('RUNNING')
        values=[darcy_values[d]+sum(mp.mpf(t[2]['domain_values'][d]) for t in heap) for d in range(2)]
        errors=[darcy_errors[d]+excess[d]+sum(mp.mpf(t[2]['domain_errors'][d]) for t in heap) for d in range(2)]
        if sum(errors)>mp.mpf('2e-15'):raise RuntimeError('domain error target')
        newborn_values=values.copy();newborn_errors=errors.copy();old_start=o.work
        # A paid, conservative source-history certificate can resolve the
        # physical old-wall max without reconstructing/publishing T(q).
        raw=s.context.raw;assert len(raw)==4
        o.pay();assert raw[0][0]==0 and not data['closed']
        nd,nn=data['domains'],data['nodes'];offset=7+nd+5*nd*nn+nn+5+1+nn
        o.pay();stored_common=struct.unpack_from('<d',input.read_bytes(),offset*8)[0];assert stored_common==0
        assert all(raw[g][1]==raw[g+1][0] for g in range(3))
        width_old=[];support=[];history_proof=[]
        for d in range(2):
            endvalues=[]
            for g,(ta,tb,ds) in enumerate(raw):
                o.pay();A,B,C,DD=ds[d];kappa=B*C-A*DD
                assert (kappa==0 if g==0 else kappa>0 if g in (1,3) else kappa<0)
                points=[]
                for f in (0,1):
                    o.pay();points.append(min(mp.mpf(1),max(mp.mpf(0),m((A+f*B)/(C+f*DD)))))
                endvalues.append(points)
            assert endvalues[0][0]==endvalues[0][1]==endvalues[1][0]==endvalues[2][1]==endvalues[3][0]
            assert endvalues[1][1]==endvalues[2][0]==endvalues[3][1]
            old=endvalues[0][0];peak=endvalues[1][1];width_old.append(old);support.append(peak)
            history_proof.append(dict(domain=d+1,endpoints=[[str(v) for v in pair] for pair in endvalues],old_width=str(old),maximum_support=str(peak),episode_pattern='constant/increase/decrease/increase'))
        for group in s.o.groups:
            frame=group[0]
            for endpoint in (0,1):
                o.pay();theta=frame['th0' if endpoint==0 else 'th1'];assert tr<=theta<=ts
                cs=frame['c0' if endpoint==0 else 'c1'];assert 0<=sum(cs)<=H
        counter_upper=mp.mpf(0)
        duration_old=m(raw[-1][1]-raw[0][0]);duration_first=m(raw[2][1]-raw[1][0]);duration_last=m(raw[3][1]-raw[3][0])
        for d in range(2):
            o.pay();counter_upper+=4*(p1,p2)[d]/diam*H/M*sm*(width_old[d]*mp.sqrt(duration_old)+(support[d]-width_old[d])*(mp.sqrt(duration_first)+mp.sqrt(duration_last)))
        counter_upper+=margin
        old_proof=[]
        for d in range(2):
            if width_old[d]==0:continue
            for _ in range(4):o.pay()
            height=H*width_old[d]
            phi_upper=walls[d]*sm*((deficit+counter_upper)/(ts-tr))**alpha/(2*mp.sqrt(duration_old))+margin
            darcy_lower=bulk[d]*100*(heads[d]-height-mp.mpf(float(-.2)))-margin
            if darcy_lower<=phi_upper:raise Unsupported('old K100 max not resolved by history bound')
            # Original linear Darcy law in physical height; no Gamma factor.
            integral=D(bulk[d]*100)*((D(heads[d])-mp.mpf(float(-.2)))*D(height)-D(height)*D(height)/2)
            values[d]+=integral.c;errors[d]+=integral.r+margin
            old_proof.append(dict(domain=d+1,phi_upper=str(phi_upper),darcy_lower=str(darcy_lower),height=str(height),value=str(integral.c),allowance=str(integral.r+margin)))
        if sum(errors)>mp.mpf('2e-15'):raise RuntimeError('complete potential error target')
        old_branch_work=o.work-old_start
        prefix=evaluate_prefix_reversal(s,input.read_bytes())
        # Six actual certificate/binding/conversion/output visits. The
        # already paid current window is shared; no new context or cap.
        o.pay();prefix_value=mp.mpf(prefix['value'])
        o.pay();prefix_error=mp.mpf(prefix['allowance'])
        o.pay();day_offset=7+nd+5*nd*nn+nn+5
        assert mp.mpf(struct.unpack_from('<d',input.read_bytes(),day_offset*8)[0])==s.q
        o.pay();assert mp.mpf(data['frames'][-nn]['time'][3])==s.o.groups[-1][0]['th1']
        current_centre=prefix_value+Wmax
        current_error=prefix_error+Emax+guard*(1+abs(current_centre))
        o.pay();reference_word=float(current_centre);current_error+=abs(mp.mpf(reference_word)-current_centre)
        if reference_word<stored_common:raise Unsupported('reference monotonicity')
        allowance_word=float(current_error)
        if mp.mpf(allowance_word)<current_error:allowance_word=math.nextafter(allowance_word,math.inf)
        if allowance_word>float(2e-15):raise Unsupported('current reference target')
        o.pay() # prepared certificate packet write, no native state mutation
        result=persist('SELECTED_NODE1_POTENTIAL_AND_ACCURATE_REFERENCE_PREPARED_PASS')
        result.update(domain_values=list(map(str,values)),domain_allowances=list(map(str,errors)),allowance=str(sum(errors)),
            newborn_values=list(map(str,newborn_values)),newborn_allowances=list(map(str,newborn_errors)),selected_newborn_K100_flux_qualified=True,
            old_history_proof=history_proof,old_counter_upper=str(counter_upper),old_max_proof=old_proof,old_branch_work=old_branch_work,
            source_counter_origin='zero at history begin0; no patches or closed epochs; selected current common-reference word0',stored_common_reference=stored_common,
            prefix_reference=prefix,current_window_value=str(Wmax),current_window_allowance=str(Emax),
            prepared_current_reference=reference_word,prepared_current_reference_allowance=allowance_word,current_reference_centre=str(current_centre),
            exact_current_reference_published=False,selected_node1_accurate_reference_prepared=True,selected_node1_complete_K100_potential_flux_qualified=True)
        out.write_text(json.dumps(result,indent=2)+'\n')
    except (RuntimeError,Unsupported) as exc:failure=str(exc);result=persist('REFUSED')
    assert sha(input)==native['input_sha256']
    p=Path(__file__);(RAW/('source-'+sha(p)+'.py')).write_bytes(p.read_bytes())
    print(json.dumps({k:result[k] for k in ('status','reason','work','seconds','partition_work')}))
if __name__=='__main__':run(*sys.argv[1:])
