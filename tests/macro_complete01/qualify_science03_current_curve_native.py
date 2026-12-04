"""Actual native curve, one-owner sessions, independent history and rate gates."""
import json,time,subprocess,math
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_point_source import rows
from science03_current_group_recurrence import CurrentGroupRecurrence
from science03_native_curve_session import NativeCurveSession
from science03_original_node_oracle import OriginalNodeOracle
RAW=PREVIOUS.parent/'current-curve-native'

def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip();variants={}
    for opt in ('O0','O2'):
        unit=load(RAW/f'{opt}-result.json');bridge=load(RAW/f'{opt}-bridge.json');variants[opt]=dict(unit=unit,bridge=bridge)
        assert bridge['basis_unit']==unit and sha(bridge['library'])==bridge['library_sha256']
        assert sha(bridge['source'])==bridge['source_sha256']==sha(REPO/bridge['original_source'])
        assert sha(bridge['object'])==bridge['object_sha256'] and bridge['compile']['returncode']==bridge['link']['returncode']==0
        for field in ('input','executable','link_response'):assert sha(unit[field])==unit[field+'_sha256']
        for s in unit['sources']:
            assert sha(REPO/s['original_source'])==s['source_sha256']==sha(s['source']) and sha(s['object'])==s['object_sha256']
            assert s['compile']['returncode']==0 and s['compile']['seconds']<20
            data=subprocess.check_output(['git','show',head+':'+s['original_source']],cwd=REPO)
            assert data.replace(b'\r\n',b'\n')==Path(s['source']).read_bytes().replace(b'\r\n',b'\n')
        for e in unit['build']['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        assert unit['trial']['stdout']==unit['cold']['stdout'] and all(unit[k]['returncode']==0 and unit[k]['seconds']<20 for k in ('link','trial','cold'))
        assert rows(unit['trial']['stdout'],'CURVE_PREP')[0][1:]==['1','2876','34','28']
        assert rows(unit['trial']['stdout'],'CURVE_CONTROLS_PASS')[0][1]=='9520'
    assert variants['O0']['unit']['trial']['stdout']==variants['O2']['unit']['trial']['stdout']
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=load(record)['runs']['calibrated-8']['stdout'];input=Path(variants['O0']['unit']['input']);sessions={};checks=[]
    for opt in ('O0','O2'):
        started=time.monotonic();s=CurrentGroupRecurrence(input.read_bytes(),text);oracle_work=0
        def charge(n=1):
            for _ in range(n):s.o.pay()
            assert time.monotonic()-started<20
        with NativeCurveSession(RAW/f'{opt}-bridge.json',20000-s.o.work) as native:
            charge(native.creation['work']);assert native.creation['orders']==[34,28]
            for t in rows(variants[opt]['unit']['trial']['stdout'],'CURVE_POINT'):
                delta=quad(t[3]);r=native.query(delta,20000-s.o.work);charge(r['work']);assert r['status']==1
                expected,reference_error=s.evaluate_delta(delta);value,error=map(mp.mpf,(r['value'],r['allowance']))
                assert abs(value-expected)<=error+reference_error
                if opt=='O0':checks.append(dict(delta=str(delta),value=str(value),allowance=str(error),fixedN40_value=str(expected),fixedN40_error=str(reference_error),difference=str(abs(value-expected))))
            r=native.bound(mp.mpf('.1'),mp.mpf('.05'),20000-s.o.work);charge(r['work']);assert r['status']==1;modulus=mp.mpf(r['value'])
            # Independent untruncated Abel birth integral on a complex circle.
            samples=[]
            ts,tr,sm,alpha,H,diam,p1,p2,M=s.cfg
            for k in range(8):
                delta=mp.mpf('.1')+mp.mpf('.05')*mp.exp(2j*mp.pi*k/8);t=s.q-delta;rate=0
                for d in s.new:
                    L=t-d['E']
                    def f(u):
                        nonlocal oracle_work
                        oracle_work+=1;charge()
                        return (1-d['a'].c*L*(1-u*u))**alpha/(1-d['c'].c*L*(1-u*u))**2
                    rate+=d['K'].c*mp.sqrt(L)*mp.sqrt(1+d['g'].c*L)*mp.quad(f,[0,1],maxdegree=6)
                rate+=sum(s.old)*mp.sqrt(1-(s.capacity0+s.capacity_slope*(t-s.t0))/H)/(2*mp.sqrt(t))
                assert abs(rate)<modulus;samples.append(dict(angle=k,absolute_rate=str(abs(rate))))
            refused=native.bound(mp.mpf('.24'),mp.mpf('.02'),20000-s.o.work);charge(refused['work']);assert refused['status']==3 and mp.mpf(refused['value'])==0
            traces=native.trace
        assert s.o.work<=20000 and time.monotonic()-started<20
        sessions[opt]=dict(trace=traces,whole_paid_work=s.o.work,oracle_integrand_work=oracle_work,seconds=time.monotonic()-started,rate_modulus=str(modulus),complex_samples=samples)
    assert sessions['O0']['trace']==sessions['O2']['trace']
    # Each fresh full-height/history route includes its own paid native prep.
    original_routes=[]
    for delta in (mp.mpf('.1'),mp.mpf(1)):
        started=time.monotonic()
        with NativeCurveSession(RAW/'O0-bridge.json') as native:
            r=native.query(delta,20000-native.spent);assert r['status']==1
            a=OriginalNodeOracle(text,1,mp.mpf(.98));b=OriginalNodeOracle(text,1,mp.mpf(.98))
            v1,e1=a.full(mp.mpf(4));v0,e0=b.full(mp.mpf(4)-delta);expected=v1-v0
            value,error=map(mp.mpf,(r['value'],r['allowance']));assert abs(value-expected)<=error+e1+e0
            work=native.spent+a.work+b.work;assert work<=20000 and time.monotonic()-started<20
            original_routes.append(dict(delta=str(delta),native=r,independent_value=str(expected),independent_estimated_error=str(e1+e0),difference=str(abs(value-expected)),whole_paid_work=work,seconds=time.monotonic()-started))
    # Actual C-ABI refusal blocks this owner; recovery constructs a fresh one.
    with NativeCurveSession(RAW/'O0-bridge.json',2875) as failed:
        assert failed.creation['status']==2 and failed.creation['work']==2876 and not failed.handle.value
        failed_creation=failed.creation
    with NativeCurveSession(RAW/'O0-bridge.json') as fresh:
        late=fresh.query(mp.mpf('.1'),83);assert late['status']==2 and late['work']==84 and fresh.failed
        refused_trace=fresh.trace
    with NativeCurveSession(RAW/'O0-bridge.json') as recovered:
        recovered_value=recovered.query(mp.mpf('.1'),20000-recovered.spent);assert recovered_value['status']==1
        recovery_trace=recovered.trace
    result=dict(status='TYPED_NATIVE_CURRENT_CURVE_ADAPTIVE_ORDER_AND_SHARED_OWNER_PASS_O0_O2',implementation=head,variants=variants,point_checks=checks,sessions=sessions,independent_original_routes=original_routes,
        failed_creation=failed_creation,failed_query_owner=refused_trace,fresh_recovery=recovery_trace,
        source_record_sha256=sha(record),source_dependencies={p:sha(Path(__file__).with_name(p)) for p in ('science03_native_curve_session.py','science03_original_node_oracle.py','science03_current_group_recurrence.py')},
        preparation_work=2876,orders=[34,28],ordinary_query_work=84,full_span_query_work=20,native_control_work=9520,
        scope='Actual original immutable typed node1 source. Guarded adaptive Euler-ODE coefficients and cached primitive queries, literal1e-400, source/delta uncertainty, native zero/entry/full controls, genuine prep/query refusal and fresh recovery; conditional untruncated analytic complex-rate envelope and independent samples. Test-only opaque caller-owned DLL sessions charge actual native work without reset. Actual native input words remain unchanged. No native flux or amounts/publication/application claim follows.',
        arithmetic='Conditional real128/libquadmath discs, Cauchy primitive tails and ideal-Gauss guards; independent original-column analytic-age/tanh-sinh numerical checks, not formal IEEE proof.',
        native_curve_qualified=True,native_potential_implemented=False,native_reference_published=False,whole_coupled_source_qualified=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],{o:sessions[o]['whole_paid_work'] for o in sessions})
if __name__=='__main__':run()
