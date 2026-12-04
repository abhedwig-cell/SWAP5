"""Actual native interval certificates, original-source checks and no flux claim."""
import json,time,subprocess
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_point_source import rows
from qualify_science03_pooled_enclosure import actual
from science03_current_group_recurrence import CurrentGroupRecurrence
from science03_hyperbolic_window_context import m
RAW=PREVIOUS.parent/'native-potential-partition'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    certified=json.loads(actual('SCIENCE03_CURRENT_CURVE_NATIVE_EVIDENCE.zip','raw/native-curve-packet/audit.json'))['variants']['O0']['direct']
    partitions={}
    for opt,r in variants.items():
        assert sha(r['input'])==r['input_sha256']=='15303af57cc704f899b58a796184f9be6281a47497e2a16215dbd13e0e346674'
        for field in ('executable','link_response'):assert sha(r[field])==r[field+'_sha256']
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
            assert e['compile']['returncode']==0 and e['compile']['seconds']<20
            data=subprocess.check_output(['git','show',head+':'+e['original_source']],cwd=REPO)
            assert data.replace(b'\r\n',b'\n')==Path(e['source']).read_bytes().replace(b'\r\n',b'\n')
        for e in r['build']['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        assert r['link']['returncode']==0 and r['link']['seconds']<20 and r['total_work']==16335
        for label,t in r['runs'].items():
            assert t['returncode']==0 and t['seconds']<20
            assert (Path(r['folder'])/label/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
            out=t['stdout'];total='16420' if label=='guards' else '16335'
            assert rows(out,'PARTITION_RESULT')[0][1:]==(['2','9560',total,'150','F','max-partition'] if label=='late' else ['1','9560',total,'150','T','partition-complete'])
            assert rows(out,'PARTITION_WORK')[0][1:]==['77','6234','632','223','234']
            if label=='late':assert not rows(out,'REGION') and not rows(out,'PARTITION_BOUND')
        assert r['runs']['fresh']['stdout']==r['runs']['direct']['stdout']
        native=[]
        for t in rows(r['runs']['direct']['stdout'],'REGION'):
            native.append(dict(domain=int(t[1]),depth=int(t[2]),kind=int(t[3]),values=list(map(quad,t[4:]))))
        assert len(native)==76 and max(x['depth'] for x in native)<=64
        native.sort(key=lambda x:(x['domain'],x['values'][0]))
        prior=sorted(certified['regions'],key=lambda x:(x['domain'],mp.mpf(x['left'])))
        assert len(prior)==len(native)
        for p,q in zip(native,prior,strict=True):
            assert p['domain']==q['domain'] and p['depth']==q['depth'] and p['kind']=={'unresolved':0,'phi':1,'darcy':2}[q['kind']]
            a,b,ra,rb,rr,pl,pu,dl,du,ex=p['values']
            assert abs(ra-mp.mpf(q['left']))<=rr and abs(rb-mp.mpf(q['right']))<=rr
            assert 0<=a<b<=1 and ex>=0 and pl<=pu and dl<=du
            if p['kind']==1:assert pl>du
            if p['kind']==2:assert dl>pu
        for d in (1,2):
            group=[x for x in native if x['domain']==d]
            assert group[0]['values'][0]==0 and group[-1]['values'][1]==1
            assert all(a['values'][1]==b['values'][0] for a,b in zip(group,group[1:]))
        bounds=list(map(quad,rows(r['runs']['direct']['stdout'],'PARTITION_BOUND')[0][2:]))
        assert sum(bounds)<=mp.mpf('1e-17')
        partitions[opt]=native
        compatibility=load(RAW/f'{opt}-compatibility.json');assert compatibility['all_native_output_identical']
        for k,t in compatibility['new']['runs'].items():assert t['stdout']==compatibility['old']['runs'][k]['stdout'] and t['seconds']<20 and t['returncode']==0
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    started=time.monotonic();r=variants['O0'];source=PREVIOUS.parent/'pooled-reference/O0-result.json'
    text=load(source)['runs']['calibrated-8']['stdout'];s=CurrentGroupRecurrence(Path(r['input']).read_bytes(),text,20000-r['total_work'])
    # One original-source oracle shares the complete actual native route's
    # budget; no free fresh coefficient context for every selected interval.
    for _ in range(20):s.o.pay()
    ts,tr,sm,alpha,H,diam,p1,p2,M=s.cfg;deficit=ts-s.o.groups[-1][0]['th1']
    gamma=mp.sqrt(1-sum(s.o.groups[-1][0]['c1'])/H)
    moisture=mp.mpf(float(.33))+(1-mp.mpf(float(.33)))*(1-(deficit/(ts-tr))**alpha)
    checks=[]
    for d in (0,1):
        for kind in (0,1,2):
            p=next(x for x in partitions['O0'] if x['domain']==d+1 and x['kind']==kind)
            a,b,ra,rb,rr,pl,pu,dl,du,ex=p['values'];u=(a+b)/2
            R=mp.sqrt(s.new[d]['Lq'])*u;s.o.pay();value,error=s.evaluate_delta(R*R)
            A,B,C,D=map(m,s.context.raw[-1][2][d]);born=s.q-R*R;f=(born-s.t0)/s.span
            z=H*(A+B*f)/(C+D*f);Fd=H*(B*C-A*D)/(s.span*(C+D*f)**2)
            wall=4*(p1,p2)[d]/diam*gamma
            phi=wall*sm*((deficit+value)/(ts-tr))**alpha
            bulk=8*mp.mpf(float(.15))*(p1,p2)[d]*100/diam**2*moisture
            darcy=2*R*bulk*((mp.mpf(1),mp.mpf('.5'))[d]-z-mp.mpf(float(-.2)))
            s.o.pay()
            # Widen only this independent numerical comparison by its own
            # stated series/reference allowance, never the native certificate.
            phi_error=wall*sm*alpha*(deficit+value-error)**(alpha-1)/(ts-tr)**alpha*error
            assert pl-phi_error<=phi<=pu+phi_error and dl<=darcy<=du
            if kind==1:assert phi>darcy
            if kind==2:assert darcy>phi
            if kind==0:assert (rb-ra)*Fd*max(mp.mpf(0),darcy-phi)<=ex
            checks.append(dict(domain=d+1,kind=kind,root=str(R),phi=str(phi),darcy=str(darcy),phi_reference_allowance=str(phi_error)))
    work=r['total_work']+s.o.work;seconds=time.monotonic()-started;assert work<=20000 and seconds<20
    result=dict(status='SELECTED_NATIVE_MAX_PARTITION_PASS_O0_O2_OUTER_INTEGRATION_OPEN',implementation=head,variants=variants,
        original_bounded_partition_equal=True,regions=76,attempts=150,preparation_work=6775,partition_work=9560,total_work=16335,guarded_work=16420,late_limit=16334,
        curve_calls=77,curve_work=6234,cache_probes=632,cache_hits=223,active_region_scans=234,
        independent_original_point_checks=checks,whole_native_and_independent_oracle_work=work,independent_oracle_seconds=seconds,source_record_sha256=sha(source),
        precursor='First native partition scanned certified regions repeatedly, total18863. It is not the final price: consolidation/bound scan/result copy are separately priced in the final implementation. Initial Fortran name collision is retained as a compile-negative precursor.',
        scope='Original selected curve-enabled source owner, both current clocks reconstructed, node1 both domains, actual K100 hydraulic request. Typed stock/capacity geometry, positive front/head/Abel monotonicity, conservative interval dominance and unresolved excess. Exact native/default policy outputs and own cold recovery. One20000counter,256regions,64depth,20seconds per selected route. Conditional real128 analytic guards; not formal IEEE proof.',
        native_partition_qualified=True,complete_native_potential=False,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,source_amount_qualified=False,water_inventory_qualified=False,native_reference_published=False,physical_step_committed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False,
        next_action='Reuse this native partition and its paid endpoint observations inside one native analytic potential evaluation; add old-support/linear Darcy integrals and branch-safe Phi outer remainders without a fresh cap. Actual remaining3665visits cannot be assumed sufficient; implement and measure the complete proposal before admission. Preserve amount/both-row/inventory/coupled/native/canonical/application gates.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],work)
if __name__=='__main__':run()
