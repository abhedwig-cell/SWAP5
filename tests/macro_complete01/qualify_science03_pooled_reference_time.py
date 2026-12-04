"""Exact point clock, independent time perturbation and native budget audit."""
import json,time
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from audit_science03_pooled_stock_native import parse
from audit_science03_pooled_reference import Oracle
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_enclosure import actual
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-reference-time'
def load(p):return json.loads(Path(p).read_text())
def rows(text,key):return [l.split() for l in text.splitlines() if l.startswith(key+' ')]
def m(x):return mp.mpf(x.numerator)/x.denominator if isinstance(x,F) else mp.mpf(x)
def run():
    mp.mp.dps=75;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    r=variants['O0'];parsed=parse(Path(r['input']).read_bytes());group=parsed['frames'][-2:];d=1
    A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
    E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d])
    C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
    t0,t1=map(F.from_float,group[0]['time'][:2]);span=t1-t0;x=F.from_float(.1)
    born=t0+span*(x*C-A)/(B-x*D)
    t=rows(r['trial']['stdout'],'POINT_CLOCK')[0];q,radius,slope,shift=map(quad,t[1:5])
    assert abs(m(born)-q)<=radius and list(map(int,t[5:]))==[2,8,6]
    prior=json.loads(actual('SCIENCE03_POOLED_NATIVE_FACTORED_EVIDENCE.zip','qualification.json'))
    assert quad(prior['oracles']['birth']['query'])==q
    centre_truth=mp.mpf(prior['oracles']['birth']['value'])
    original=load(ROOT/'pooled-reference/O0-result.json')['runs']['calibrated-8']['stdout']
    def lipschitz(query,radius):
        o=Oracle(original);ts,tr,sm,alpha,H,diam,p1,p2,M=o.cfg;f=o.groups[-1][0]
        total=mp.mpf(0);span=f['t1']-f['t0'];qminus=query-radius
        for d in range(2):
            a0=sum(z['w0'][d] for z in o.groups[-1])-o.groups[-1][1]['c0'][d]
            a1=sum(z['w1'][d] for z in o.groups[-1])-o.groups[-1][1]['c1'][d]
            b=a1-a0;c=f['c0'][d];delta=f['c1'][d]-c
            cmin=min(c+(query+s*radius-f['t0'])/span*delta for s in (-1,1))
            total+=4*(p1,p2)[d]*sm*H/(diam*M)*(1/(2*mp.sqrt(qminus-f['t0']))+mp.sqrt((abs(b)+abs(delta))/(span*cmin)))
        return total
    assert slope>=lipschitz(q,radius) and shift>=slope*radius
    oracle=Oracle(original);truth,estimated=oracle.full(m(born))
    exact_oracle=dict(query_exact=str(born),value=str(truth),estimated_error=str(estimated),work=oracle.work,seconds=time.monotonic()-oracle.started)
    assert oracle.work<=20000 and exact_oracle['seconds']<20
    tb=rows(r['trial']['stdout'],'PAIR_BIRTH')[0];value=mp.mpf(float(tb[1]));allowance=mp.mpf(float(tb[2]))+shift
    assert abs(value-truth)<=allowance<=mp.mpf(float(2e-15))
    controls=[]
    coarse=rows(r['controls']['stdout'],'TIME_CONTROL')[0];cq,cr,cl,ce=map(quad,coarse[1:])
    assert cq==q and cl>=lipschitz(cq,cr) and ce>=cl*cr
    for kind,rad,L,err in (('actual-birth-radius',radius,slope,shift),('finite-radius-control',cr,cl,ce)):
        o=Oracle(original);values=[];estimates=[]
        for sign in (-1,1):
            v,e=o.full(q+sign*rad);values.append(v);estimates.append(e)
        maximum=max(abs(v-centre_truth) for v in values)
        assert values[0]<=centre_truth<=values[1] and maximum<=err
        elapsed=time.monotonic()-o.started;assert o.work<=20000 and elapsed<20
        controls.append(dict(kind=kind,radius=str(rad),slope=str(L),native_shift_allowance=str(err),observed_maximum_shift=str(maximum),
            values=list(map(str,values)),oracle_estimates=list(map(str,estimates)),work=o.work,seconds=elapsed))
    for opt,r in variants.items():
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for name in ('trial','cold','late_refusal','retry','controls'):assert r[name]['returncode']==0 and r[name]['seconds']<20
        assert r['trial']['stdout']==r['cold']['stdout']==r['retry']['stdout']
        full=rows(r['trial']['stdout'],'PAIR_RESULT')[0];assert full[1:5]==['20000','18949','3','1'] and full[-1]=='T'
        refused=rows(r['late_refusal']['stdout'],'PAIR_RESULT')[0]
        assert refused[1:5]==['18948','18949','3','2'] and refused[-1]=='F' and mp.mpf(refused[5])==mp.mpf(refused[6])==0
        assert 'TIME_CLOCK_SEAM_BUDGET_DRY_BEGIN_ZERO_SHIFT_AND_SPAN_CONTROLS_PASS' in r['controls']['stdout']
        a=rows(r['controls']['stdout'],'TIME_CONTROL')[0];b=rows(r['controls']['stdout'],'TIME_SCALED_CONTROL')[0]
        aq,ar,al,ae=map(quad,a[1:]);bq,br,bl,be=map(quad,b[1:]);assert bq==2*aq and br==2*ar
        assert abs(bl-al/mp.sqrt(2))<mp.mpf('1e-27') and abs(be-ae*mp.sqrt(2))<mp.mpf('1e-27')
        original_bytes=Path(r['input']).read_bytes();folder=Path(r['folder'])
        for name in ('warm/own-component.bin','cold/own-component.bin','late-refusal/own-component.bin','late-refusal/retry/own-component.bin','controls/own-component.bin'):
            assert (folder/name).read_bytes()==original_bytes
        scaled=parse((folder/'controls/scaled-input.bin').read_bytes())
        assert scaled['water']==parsed['water'] and scaled['capacity']==parsed['capacity']
        for f0,f1 in zip(parsed['frames'],scaled['frames']):
            assert f1['time'][:2]==[2*v for v in f0['time'][:2]] and f1['time'][2:]==f0['time'][2:]
            assert all(f0[k]==f1[k] for k in f0 if k!='time')
    assert all(variants['O0'][key]['stdout']==variants['O2'][key]['stdout'] for key in ('trial','cold','late_refusal','retry','controls'))
    imports=RAW/'imports';imports.mkdir(exist_ok=True)
    for name in ('audit_science03_pooled_reference.py','audit_science03_pooled_stock_native.py','run_science03.py',
        'run_science03_cold_material.py','run_science03_geometry.py','run_science03_pooled_geometry_integral.py'):
        p=REPO/'tests/macro_complete01'/name;(imports/name).write_bytes(p.read_bytes())
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_ACTUAL_POINT_CLOCK_AND_NATIVE_REFERENCE_TIME_ERROR_SINGLE_CAP_PASS_O0_O2',variants=variants,
        exact_birth_clock=str(born),native_birth_centre=str(q),native_birth_radius=str(radius),clock_error=str(abs(q-m(born))),
        native_time_slope_bound=str(slope),native_time_shift_allowance=str(shift),independent_physical_birth_oracle=exact_oracle,
        physical_birth_reference_error=str(abs(value-truth)),physical_birth_reference_allowance=str(allowance),time_perturbation_controls=controls,
        total_selected_source_work=18949,remaining_source_headroom=1051,clock_work=8,time_bound_work=6,
        late_limit=18948,late_refusal_work=18949,native_O0_O2_exact=True,native_owner_all_words_exact=True,
        scope='Actual selected point birth uncertainty and full-cell time propagation, combined with both current cell references and the physical selected birth reference on one immutable source-derived candidate. Manufactured factor2 time scaling is a dimensional control, not an original period.',
        arithmetic='Conditional real128/libquadmath guarded intervals and analytic production modulus, independent exact Fraction/native words/high-precision primitive controls; not formal IEEE proof.',
        whole_pointwise_flux_qualified=False,whole_coupled_source_qualified=False,schema3_FMR_restart_admitted=False,
        current198_runtime_integration=False,native_state_layout_changed=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
