"""One independent higher-order spatial discriminator; not an outer proof.

One actual hyperbolic reference context for all queries, never per-panel cap
resets. A physical root coordinate is shared by definition across domains.
All domain-specific constitutive calculations remain distinct and paid.
"""
import json,time,sys
from pathlib import Path
import mpmath as mp
from run_science03 import RECORD,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
from run_science03_pooled_geometry_integral import quad
from science03_hyperbolic_window_context import HyperbolicWindow,m
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'outer-profile-discriminator'
def run(order=28,transform="affine"):
    assert transform in ("affine","beta4")
    order=int(order);assert order in (14,28)
    mp.mp.dps=60;RAW.mkdir(exist_ok=True);i=1
    while (RAW/f'oracle-{i:03d}.json').exists():i+=1
    out=RAW/f'oracle-{i:03d}.json';started=time.monotonic()
    native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);data=parse(input.read_bytes())
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout']
    context=HyperbolicWindow(input.read_bytes(),text);o=context.o;ts,tr,sm,alpha,H,diam,p1,p2,M=o.cfg
    t0,t1,domains=context.raw[-1];span=m(t1-t0);q=m(t1)
    entry=[]
    for A,B,C,D in domains:entry.append(m(t0) if A>=0 else m(t0-(t1-t0)*A/B))
    rootmax=[mp.sqrt(q-e) for e in entry];assert 0<rootmax[1]<rootmax[0]
    # The binary64 native constitutive inputs, with an independent high-
    # precision calculation thereafter. This fixture has no solved heads.
    current_theta=mp.mpf(data['frames'][-2]['time'][3]);deficit=ts-current_theta;moisture=mp.mpf(float(.33))+(1-mp.mpf(float(.33)))*(1-(deficit/(ts-tr))**alpha)
    gamma=mp.sqrt(1-mp.fsum(mp.mpf(x) for x in data['capacity'][:2])/H)
    wall=[4*p1/diam*gamma,4*p2/diam*gamma];bulk=[8*mp.mpf(float(.15))*p/diam**2*moisture for p in (p1,p2)]
    heads=[]
    for d in range(2):
        rem=sum(data['water'][d::2]);gwl=0.
        for j in (1,0):
            c=data['capacity'][2*j+d]
            if rem>=c:rem-=c;gwl+=1.
            else:gwl+=rem/c;break
        heads.append(mp.mpf(gwl-1))
    old_oracle=json.loads((RECORD/'SCIENCE03_POOLED_NATIVE_FACTORED_QUALIFICATION.json').read_text())['oracles']['end']
    # Imported immutable boundary, one paid read. Its scientific role remains
    # the previously independent absolute-reference result, not a new proof.
    o.pay();end_reference=mp.mpf(old_oracle['value'])
    totals={k:[mp.mpf(0),mp.mpf(0)] for k in ('phi','K1','K100')};old={};observations=[]
    o.pay();nodes,weights=mp.gauss_quadrature(order,'legendre')
    failure=None
    def persist():
        r=dict(status='RUNNING' if failure is None else 'REFUSED',reason=failure,work=o.work,seconds=time.monotonic()-started,
            input_sha256=sha(input),record_sha256=sha(record),source_sha256=sha(__file__),context_source_sha256=sha(Path(__file__).with_name('science03_hyperbolic_window_context.py')),
            order=order,transform=transform,observations=observations,old=old,totals={k:list(map(str,v)) for k,v in totals.items()},
            outer_error_certified=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
        out.write_text(json.dumps(r,indent=2)+'\n');return r
    persist()
    try:
        for d,(A,B,C,D) in enumerate(domains):
            o.pay();width=H*max(mp.mpf(0),m(A/C))
            if width==0:continue
            phi=wall[d]*sm*((deficit+end_reference)/(ts-tr))**alpha/(2*mp.sqrt(q))
            totals['phi'][d]=phi*width
            for K in (1,100):
                o.pay();top=bulk[d]*K*(heads[d]-mp.mpf(float(-.2)))
                totals['K'+str(K)][d]=phi*width+(max(0,top-phi)**2-max(0,top-bulk[d]*K*width-phi)**2)/(2*bulk[d]*K)
            old[str(d+1)]=dict(width=str(width),phi_integral=str(phi*width))
        # Two physical-root panels. Shared b=q-R^2 is an explicit input,
        # rather than equality inferred from two rounded inverse maps.
        for lo,hi,active in ((mp.mpf(0),rootmax[1],(0,1)),(rootmax[1],rootmax[0],(0,))):
            o.pay()
            for x,w in zip(nodes,weights):
                if transform=='beta4':
                    o.pay();v=(x+1)/2
                    def g(v):return v**4*(35+v*(-84+v*(70-20*v)))
                    mapped=g(v) if v<=mp.mpf('.5') else 1-g(1-v)
                    derivative=140*v**3*(1-v)**3
                    R=lo+(hi-lo)*mapped;weight=(hi-lo)*derivative*w/2
                else:R=(lo+hi)/2+(hi-lo)*x/2;weight=(hi-lo)*w/2
                born=q-R*R
                before=o.work;reference,error=context.evaluate(born);laws=[]
                for d in active:
                    o.pay();A,B,C,D=map(m,domains[d]);f=(born-m(t0))/span;capacity=C+f*D
                    height=H*(A+f*B)/capacity;derivative=(B*C-A*D)/(span*capacity**2)
                    ph=wall[d]*sm*((deficit+reference)/(ts-tr))**alpha*derivative*H
                    phi_error=wall[d]*sm*alpha*(deficit+reference-error)**(alpha-1)/(ts-tr)**alpha*error*derivative*H
                    totals['phi'][d]+=weight*ph
                    law=dict(domain=d+1,height=str(height),phi=str(ph),phi_inner_error=str(phi_error))
                    for K in (1,100):
                        o.pay();darcy=2*R*derivative*H*bulk[d]*K*(heads[d]-height-mp.mpf(float(-.2)))
                        totals['K'+str(K)][d]+=weight*max(ph,darcy)
                        law['darcy'+str(K)]=str(darcy);law['winner'+str(K)]=1 if ph>darcy else 2
                    laws.append(law)
                observations.append(dict(root=str(R),birth=str(born),reference=str(reference),reference_error=str(error),work=o.work-before,laws=laws));persist()
        r=persist();r['status']='SELECTED_INDEPENDENT_GAUSS'+str(order)+'_DISCRIMINATOR_COMPLETE'
        estimates={k:list(map(quad,rows(native['runs']['phi' if k=='phi' else 'darcy']['stdout'],'PROFILE_ESTIMATE')[0][1:3])) for k in ('phi','K100')}
        r['difference_from_native_gauss14']={k:[str(abs(v-t)) for v,t in zip(totals[k],estimates[k])] for k in estimates}
        r['scope']='Selected node1 original source-derived component only; conditional inner reference bound, independent physical arithmetic and Gauss28 spatial estimates. Difference of orders is a diagnostic, not a validated outer error or full-source admission.'
        assert o.work<=20000 and r['seconds']<20
        out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('status','work','seconds','totals','difference_from_native_gauss14')}))
    except RuntimeError as exc:
        failure=str(exc);r=persist();print(json.dumps({k:r[k] for k in ('status','reason','work','seconds')}))
    (RAW/('source-'+sha(__file__)+'.py')).write_bytes(Path(__file__).read_bytes())
    p=Path(__file__).with_name('science03_hyperbolic_window_context.py');(RAW/('context-'+sha(p)+'.py')).write_bytes(p.read_bytes())
if __name__=='__main__':run(*sys.argv[1:])
