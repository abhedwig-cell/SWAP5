"""Candidate frozen active potential-law amount bound from actually sealed native histories."""
import hashlib,json,time,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from audit_science03_history_prefix_functional import B,rows
opened={};receipts={}
def evidence(name,label):
    def owner(name):
        if name not in opened:
            receipt=json.loads((RECORD/name.replace('_EVIDENCE.zip','_PRESERVATION.json')).read_text())
            assert sha(RECORD/name)==receipt['sha256'];receipts[name]=receipt['sha256'];opened[name]=zipfile.ZipFile(RECORD/name)
        return opened[name]
    z=owner(name);r=next(r for r in json.loads(z.read('MANIFEST.json'))['files'] if r['path']==label)
    data=owner(r.get('archive',name)).read(r['member']);assert hashlib.sha256(data).hexdigest()==r['sha256'];return json.loads(data)
def derive(a,b,future,transport,state,cfg,owner):
    started=time.monotonic();work=0
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000
    def root(x):pay();assert x>=0;return x.sqrt()
    with localcontext() as c:
        c.prec=100;fa=[tuple(map(D,x)) for x in a['front']];fb=[tuple(map(D,x)) for x in b['front']]
        base=D(owner[0]);epoch=D(owner[1]);H=D(future['horizon']);w0=fa[0][2];wa=fa[-1][3];wb=fb[-1][3];wmin=min(wa,wb);wmax=max(wa,wb)
        assert w0==fb[0][2] and H>0 and wmax<1
        def find(front,z):
            for f in front:
                pay()
                if f[2]<=z<=f[3]:return f
            raise AssertionError('wall not covered')
        def birth(f,z):pay();ta,tb,za,zb=f;return ta+(tb-ta)*(z-za)/(zb-za)
        def J(age,endpoint=False):
            assert age>=-D('1e-75');age=max(D(0),age)
            if endpoint:return root(H+age)
            return D(2)/3*((H+age)*root(H+age)-age*root(age))
        def integral(f,lo,hi,endpoint=False):
            al=base-birth(f,lo);ar=base-birth(f,hi);v=(f[3]-f[2])/(f[1]-f[0]);value=v*(J(al,endpoint)-J(ar,endpoint))
            assert value>=-D('1e-70');return max(D(0),value)
        knots=sorted({w0,wmin,*[z for f in fa+fb for z in f[2:] if w0<=z<=wmin]})
        Ia=Ib=Iage=Ea=Eb_kernel=Eage=D(0)
        for lo,hi in zip(knots,knots[1:]):
            f=find(fa,(lo+hi)/2);g=find(fb,(lo+hi)/2)
            dl=birth(f,lo)-birth(g,lo);dr=birth(f,hi)-birth(g,hi);cuts=[lo,hi]
            if dl*dr<0:cuts.insert(1,lo+(hi-lo)*(-dl)/(dr-dl))
            for x,y in zip(cuts,cuts[1:]):
                va=integral(f,x,y);vb=integral(g,x,y);Ia+=va;Ib+=vb;Iage+=abs(va-vb)
                va=integral(f,x,y,True);vb=integral(g,x,y,True);Ea+=va;Eb_kernel+=vb;Eage+=abs(va-vb)
        Iunmatched=Eunmatched=D(0);larger=fa if wa>wb else fb
        for f in larger:
            lo=max(wmin,f[2]);hi=min(wmax,f[3])
            if hi>lo:Iunmatched+=integral(f,lo,hi);Eunmatched+=integral(f,lo,hi,True)
        delta=D(transport['birth_time_uniform_error_days']);vmax=min(max((f[3]-f[2])/(f[1]-f[0]) for f in fa),max((f[3]-f[2])/(f[1]-f[0]) for f in fb))
        coarse=min((wmin-w0)*root(delta),2*vmax*delta*root(H));assert Iage<=coarse+D('1e-70')
        assert Iunmatched<=(wmax-wmin)*root(H)+D('1e-70')
        assert Eage<=min((wmin-w0)*delta/(4*H*root(H)),vmax*delta/root(H))+D('1e-70')
        assert Eunmatched<=(wmax-wmin)/(2*root(H))+D('1e-70')
        ts,tr,smax,alpha,height,diam,wall=map(D,cfg);M,C=map(D,owner[2:4]);assert 0<alpha<=1 and 0<C<height
        h=D(state[1]);theta=D(state[3]);d=ts-theta;assert h<0 and d>0
        A=4*wall/diam*root(1-C/height)*smax/(ts-tr)**alpha
        # Declared common constitutive probe inputs, not an evolved coupled
        # future: native128 h/theta, K=1, shape=1 and parallel=0.33.
        K=D(1);shape=D(1);parallel=B(.33)
        Dcoef=8*shape*wall*K/diam**2*(parallel+(1-parallel)*(1-(d/(ts-tr))**alpha))
        E=D(future['error']);Eb=D(transport['common_wall_birth_reference_error_upper'])
        Tstart=min(D(future['Tstart_a']),D(future['Tstart_b']));Tend=max(D(future['Tend_a']),D(future['Tend_b']))
        seed=D(a['initial_amplitude'])*root(1-epoch);assert a['initial_amplitude']==b['initial_amplitude']
        Gnew=d+Tend-seed;assert Gnew>=d
        def power_modulus(error,minimum):
            pay();return min(error**alpha,alpha*minimum**(alpha-1)*error)
        Iinitial=w0*(root(base+H-epoch)-root(base-epoch))
        terms=dict(initial_clock=A*power_modulus(E,d+Tstart)*Iinitial,
            common_new_clock_birth_reference=A*power_modulus(E+Eb,d)*min(Ia,Ib),
            common_new_birth_age=A*Gnew**alpha*(Iage+D('1e-70')),
            unmatched_new_wall_phi=A*Gnew**alpha*(Iunmatched+D('1e-70')),
            geometry_head_darcy=H*abs(Dcoef*(wa*wa/2-h*wa)-Dcoef*(wb*wb/2-h*wb)))
        total=sum(terms.values())+D('1e-65');assert all(v>=0 for v in terms.values())
        endpoint_terms=dict(initial_clock=H*A*power_modulus(E,d+Tstart)*w0/(2*root(base+H-epoch)),
            common_new_clock_birth_reference=H*A*power_modulus(E+Eb,d)*min(Ea,Eb_kernel),
            common_new_birth_age=H*A*Gnew**alpha*(Eage+D('1e-70')),
            unmatched_new_wall_phi=H*A*Gnew**alpha*(Eunmatched+D('1e-70')),
            geometry_head_darcy=terms['geometry_head_darcy'])
        result=dict(from_steps=a['steps'],to_steps=b['steps'],horizon_days=str(H),common_matrix_head_cm=str(h),common_theta=str(theta),
            A=str(A),Dcoef=str(Dcoef),new_material_gap_upper=str(Gnew),
            common_clock_kernel_integral=str(min(Ia,Ib)),
            exact_age_transport_kernel_integral=str(Iage),coarse_age_transport_upper=str(coarse),unmatched_kernel_integral=str(Iunmatched),
            component_amount_bounds_cm={k:str(v) for k,v in terms.items()},total_amount_bound_cm=str(total),
            endpoint_response_component_amount_bounds_cm={k:str(v) for k,v in endpoint_terms.items()},
            endpoint_response_amount_bound_cm=str(sum(endpoint_terms.values())+D('1e-65')),priced_operations=work)
    assert time.monotonic()-started<20;return result
def run():
    try:
        fa='SCIENCE03_HISTORY_PREFIX_FUNCTIONAL_EVIDENCE.zip';pa='SCIENCE03_HISTORY_BIRTH_TRANSPORT_EVIDENCE.zip'
        f=evidence(fa,'qualification.json');p=evidence(pa,'qualification.json');profiles={}
        for opt in ('O0','O2'):
            raw=evidence(fa,'raw/history-prefix-capture/'+opt+'-result.json');fine=raw['runs']['128']['trial']
            state=rows(fine,'PREFIX_STATE')[0];cfg=rows(fine,'PREFIX_CONFIG')[0];own=rows(fine,'PREFIX_OWNER')[0]
            for record in raw['runs'].values():
                assert rows(record['trial'],'PREFIX_CONFIG')[0]==cfg
                o=rows(record['trial'],'PREFIX_OWNER')[0];assert o[:4]==own[:4]
            # Decimal.from_float restores the exact source binary64 inputs.
            state=[str(B(x)) for x in state];cfg=[str(B(x)) for x in cfg];own=[str(B(x)) for x in own]
            measures=f['profiles'][opt]['measures'];hist=p['profiles'][opt]['profiles'];differences=f['profiles'][opt]['differences'];trans=p['profiles'][opt]['comparisons']
            profiles[opt]=[]
            for k,(a,b) in enumerate(zip(hist,hist[1:])):
                future=dict(error=differences[k]['uniform_supremum_upper'],horizon=measures[k]['curve'][-1]['tau'],
                    Tstart_a=measures[k]['curve'][0]['value'],Tstart_b=measures[k+1]['curve'][0]['value'],
                    Tend_a=measures[k]['curve'][-1]['value'],Tend_b=measures[k+1]['curve'][-1]['value'])
                profiles[opt].append(derive(a,b,future,trans[k],state,cfg,own))
        assert profiles['O0']==profiles['O2']
        src=REPO/'src/process/macropore/mod_macropore_material_exchange.f90';text=src.read_text()
        runtime_src=REPO/'src/process/macropore/mod_macropore_growing_history_exchange.f90'
        compiled=next(e for e in raw['build']['objects'] if e.get('original_source',e['source'])=='src/process/macropore/mod_macropore_growing_history_exchange.f90')
        assert sha(runtime_src)==compiled['source_sha256']
        runtime_text=runtime_src.read_text();assert 'phi_term=A*(d+Tcurrent-Tbirth)**alpha' in runtime_text and 'A=gamma*smax/normal**alpha' in runtime_text
        assert 'amount=p%weight_cm*max(phi,darcy)' in text and 'request%common_reference(ic)-p%birth_reference' in text
        r=dict(status='CANDIDATE_FROZEN_ACTIVE_POINT_LAW_AMOUNT_CONTRACT_DERIVED_NATIVE_FLUX_VALIDATION_PENDING',profiles=profiles,
            actual_read_archive_sha256=receipts,compiled_growing_runtime_source_sha256=sha(runtime_src),reference_point_primitive_source_sha256=sha(src),
            reference_point_primitive_in_current198closure=False,
            scope='Restricted constitutive response under fixed geometry/contact, common native128 matrix h/theta, K1/shape1/parallel0.33, each original frozen macro head, no new wet births and no stock evolution. Positive potential law only; not a coupled future, storage-limited or drying/topology proof.',
            next='Validate native actual birth-reference and point-law responses on selected common material coordinates/times with charged profiles and roundoff allowances before considering this as a usable history error criterion. Do not change the temporal metric or promote history compression yet.',
            production_changed=False,model_period_invocations=0,full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_HISTORY_RESPONSE_CONTRACT.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status']);print([(v['from_steps'],v['to_steps'],v['total_amount_bound_cm']) for v in profiles['O0']])
    finally:
        for z in opened.values():z.close()
if __name__=='__main__':run()
