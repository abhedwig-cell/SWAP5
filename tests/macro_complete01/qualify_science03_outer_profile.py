"""Independent spatial discrimination and whole-real-interval max coverage."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import RECORD,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
from run_science03_pooled_geometry_integral import quad
from science03_hyperbolic_window_context import HyperbolicWindow,m
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'outer-profile-discriminator'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=60;profiles=[load(RAW/f'oracle-{i:03d}.json') for i in (1,2,3)];branch=load(RAW/'branches-002.json')
    native=load(PREVIOUS.parent/'cached-positive-profile/O0-result.json');record=PREVIOUS.parent/'pooled-reference/O0-result.json'
    ctx=HyperbolicWindow(Path(native['input']).read_bytes(),load(record)['runs']['calibrated-8']['stdout']);ts,tr,sm,alpha,H,diam,p1,p2,M=ctx.o.cfg
    data=parse(Path(native['input']).read_bytes());t0,q,domains=ctx.raw[-1];span=m(q-t0);q=m(q)
    deficit=ts-mp.mpf(data['frames'][-2]['time'][3]);moisture=mp.mpf(float(.33))+(1-mp.mpf(float(.33)))*(1-(deficit/(ts-tr))**alpha)
    gamma=mp.sqrt(1-mp.fsum(mp.mpf(x) for x in data['capacity'][:2])/H);wall=[4*p/diam*gamma for p in (p1,p2)]
    bulk=[8*mp.mpf(float(.15))*p/diam**2*moisture for p in (p1,p2)];heads=[]
    for d in range(2):
        rem=sum(data['water'][d::2]);gwl=0.
        for j in (1,0):
            c=data['capacity'][2*j+d]
            if rem>=c:rem-=c;gwl+=1.
            else:gwl+=rem/c;break
        heads.append(mp.mpf(gwl-1))
    for i,r in enumerate(profiles):
        assert r['status']=='SELECTED_INDEPENDENT_GAUSS'+str(r['order'])+'_DISCRIMINATOR_COMPLETE'
        assert r['work']+12<=20000 and r['seconds']<20
        assert r['input_sha256']==sha(native['input']) and r['record_sha256']==sha(record)
        assert len(r['observations'])==2*r['order'] and all(0<=mp.mpf(t['reference_error'])<=mp.mpf(float(2e-15)) for t in r['observations'])
        assert all(mp.mpf(t['birth'])>=3 and mp.mpf(t['birth'])<4 for t in r['observations'])
        assert all(l['winner1']==1 for t in r['observations'] for l in t['laws'])
        assert r['totals']['phi']==r['totals']['K1']
        assert (RAW/('source-'+r['source_sha256']+'.py')).exists() and sha(RAW/('source-'+r['source_sha256']+'.py'))==r['source_sha256']
    independent14=profiles[1];details=rows(native['runs']['phi']['stdout'],'PROFILE_DETAIL')
    for j,t in enumerate(independent14['observations']):
        n=details[j];assert abs(mp.mpf(t['root'])-quad(n[4]))<mp.mpf('1e-30')
        assert abs(mp.mpf(t['reference'])-quad(n[6]))<=mp.mpf(t['reference_error'])+quad(n[7])+mp.mpf('1e-30')
    assert all(mp.mpf(v)<mp.mpf('2e-17') for vals in independent14['difference_from_native_gauss14'].values() for v in vals)
    assert all(mp.mpf(v)>mp.mpf('1e-9') for v in profiles[0]['difference_from_native_gauss14']['phi'])
    assert max(map(mp.mpf,profiles[0]['difference_from_native_gauss14']['K100']))>mp.mpf('1e-4')
    # Audit every real subinterval and exact coverage, not only a plotted root.
    observations={mp.mpf(t['root']):t for t in branch['observations']};margin=mp.mpf(branch['margin']);excess=mp.mpf(0)
    regions=branch['completed']+branch['pending'];attempts=2*len(regions)-2
    assert 20+5*attempts+sum(t['fresh_work'] for t in branch['observations'])==branch['work']==12869
    assert branch['seconds']<20 and len(regions)<=256 and max(t['depth'] for t in regions)<=64
    for d in range(2):
        A,B,C,D=map(m,domains[d]);kappa=B*C-A*D;assert kappa>0 and min(C,C+D)>0
        entry=m(t0) if A>=0 else m(t0)-span*A/B;rootmax=mp.sqrt(q-entry)
        pieces=sorted((t for t in regions if t['domain']==d+1),key=lambda t:mp.mpf(t['left']))
        assert mp.mpf(pieces[0]['left'])==0 and abs(mp.mpf(pieces[-1]['right'])-rootmax)<mp.mpf('1e-58')
        for left,right in zip(pieces,pieces[1:]):assert left['right']==right['left']
        def phi(R,sign):
            t=observations[R];v=mp.mpf(t['reference'])+sign*mp.mpf(t['reference_error'])
            return wall[d]*sm*((deficit+v)/(ts-tr))**alpha+sign*margin
        def darcy(R):
            f=(q-R*R-m(t0))/span;z=H*(A+f*B)/(C+f*D)
            head=heads[d]-z-mp.mpf(float(-.2));assert head>0
            return 2*R*bulk[d]*100*head
        for t in pieces:
            a,b=mp.mpf(t['left']),mp.mpf(t['right']);pa=phi(a,-1);pb=phi(b,1);da=darcy(a)-margin;db=darcy(b)+margin
            for key,actual in (('phi_lower',pa),('phi_upper',pb),('darcy_lower',da),('darcy_upper',db)):
                assert abs(mp.mpf(t[key])-actual)<mp.mpf('1e-55')
            if t['kind']=='phi':assert pa>db
            elif t['kind']=='darcy':assert da>pb
            else:
                assert t['kind']=='unresolved'
                Ca=C+(q-a*a-m(t0))/span*D;Cb=C+(q-b*b-m(t0))/span*D
                bound=(b-a)*H*kappa/(span*min(Ca,Cb)**2)*max(0,db-pa)+margin*(b-a)
                assert abs(bound-mp.mpf(t['max_excess_bound']))<mp.mpf('1e-55');excess+=bound
    assert abs(excess-mp.mpf(branch['total_max_excess_bound']))<mp.mpf('1e-55') and excess<=mp.mpf('1e-17')
    assert not branch['complete_flux_quadrature_qualified'] and not branch['global_maximum_crossing_count_proven']
    # Kernel text is exactly the qualified hyperbolic derivation after one
    # indentation level; only the reusable context/setup and return differ.
    original=(Path(__file__).with_name('derive_science03_pooled_hyperbolic.py')).read_text()
    body=original[original.index('    b=m(begin);q=m(q)'):original.index('    result=dict(label=label')]
    expected=''.join('    '+line+'\n' for line in body.splitlines())
    assert expected in Path(__file__).with_name('science03_hyperbolic_window_context.py').read_text()
    result=dict(status='SELECTED_OUTER_RULE_DISCRIMINATED_AND_K100_REAL_MAX_PARTITION_BOUND_PASS',profiles=profiles,branch=branch,
        independent_gauss14_native_agreement='Below2e-17 in all aggregate comparisons; all28 literal source-window queries independently checked within summed enclosures.',
        independent_profile_context_work=[p['work'] for p in profiles],independent_profile_external_setup_reads=12,
        independent_profile_reconstructed_total_work=[p['work']+12 for p in profiles],
        accounting='Original independent profile receipts count the reusable reference/material trace only. Twelve physical setup reads are explicitly reconstructed here; no whole-route native performance qualification is inferred. All reconstructed totals remain below20000. The subsequent branch route charges those12 reads before execution and enforces a single cap.',
        max_partition_intervals=len(regions),certified_phi_or_darcy_regions=len(branch['completed']),unresolved_regions=len(branch['pending']),
        max_selection_excess_bound=str(excess),scope='Selected node1 current newborn support only. Uniform old support max integral has a separate analytic prototype. Conditional high-precision guarded bounds, not formal IEEE proof or native implementation.',
        complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,source_amount_qualified=False,water_inventory_qualified=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('max-selection excess',excess)
if __name__=='__main__':run()
