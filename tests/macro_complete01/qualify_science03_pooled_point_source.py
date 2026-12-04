"""Independent physical point/uncertainty boxes and exact legacy ABI audit."""
import itertools,json,time
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from audit_science03_pooled_stock_native import parse
from audit_science03_pooled_reference import Oracle
from qualify_science03_pooled_enclosure import actual
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-point-source'
def load(p):return json.loads(Path(p).read_text())
def rows(text,key):return [l.split() for l in text.splitlines() if l.startswith(key+' ')]
def scalars(row):return [mp.mpf(float(x)) for x in row]
def formula(q):
    wall,sm,alpha,deficit,denom,age,gap,parallel,shape,nominal,K,diam,head=q
    phi=wall*sm*(gap/denom)**alpha/(2*mp.sqrt(age))
    moisture=parallel+(1-parallel)*(1-(deficit/denom)**alpha)
    darcy=8*shape*nominal*K/diam**2*moisture*head
    return phi,darcy,max(phi,darcy)
def check_box(q,errors,native,bounds):
    started=time.monotonic();maximum=[mp.mpf(0)]*3;work=0;indices=[0,3,4,5,6,12]
    for signs in itertools.product((-1,1),repeat=6):
        work+=1;assert work<=20000 and time.monotonic()-started<20
        v=q.copy()
        for i,sigma,sign in zip(indices,errors,signs):v[i]+=sign*sigma
        values=formula(v)
        for j in range(3):
            maximum[j]=max(maximum[j],abs(values[j]-native[j]));assert abs(values[j]-native[j])<=bounds[j],(j,maximum,bounds)
    return dict(corners=work,seconds=time.monotonic()-started,maximum_errors=list(map(str,maximum)),bounds=list(map(str,bounds)))
def run():
    mp.mp.dps=75;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    prior=json.loads(actual('SCIENCE03_POOLED_REFERENCE_TIME_EVIDENCE.zip','qualification.json'))
    reference=json.loads(actual('SCIENCE03_POOLED_NATIVE_FACTORED_EVIDENCE.zip','qualification.json'))
    tn=mp.mpf(reference['oracles']['end']['value']);tb=mp.mpf(prior['independent_physical_birth_oracle']['value'])
    exact_born=F(prior['exact_birth_clock']);born=mp.mpf(exact_born.numerator)/exact_born.denominator
    data=parse(Path(variants['O0']['input']).read_bytes());group=data['frames'][-2:]
    capacity=list(map(mp.mpf,group[0]['capacity_end']));theta=mp.mpf(group[0]['time'][3]);ts=mp.mpf(float(.405));tr=mp.mpf(float(.055))
    physical=[];boxes=[];preservation={}
    def physical_q(q,x,activation,birth_reference):
        v=q.copy();v[0]=4*q[9]/q[11]*mp.sqrt(1-sum(capacity));v[3]=ts-theta;v[4]=ts-tr
        v[5]=4-activation;v[6]=ts-theta+tn-birth_reference
        # Declared native hydraulic head .5 and matrix head -.2 in this
        # source-derived column, not an Andelst hydraulic calibration.
        v[12]=mp.mpf(float(.5))-x-mp.mpf(float(-.2))
        return v
    for opt,r in variants.items():
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for mode,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            t=rows(trial['stdout'],'POINT_OWNER_RESULT')[0]
            assert t[1:3]==['1','10182'] and int(t[3])==(19037 if mode=='guards' else 18986) and t[-3:]==['T','T','complete']
            if mode!='switch':assert rows(trial['stdout'],'POINT_SECOND_REFUSED')[0][1:]==['20001','reference-birth']
            potentials=rows(trial['stdout'],'POINT_POTENTIAL')[0];native=scalars(potentials[1:4]);bounds=list(map(quad,potentials[4:7]))
            assert int(potentials[7])==(2 if mode=='darcy' else 1)
            q=scalars(rows(trial['stdout'],'POINT_LAW')[0][1:]);errors=list(map(quad,rows(trial['stdout'],'POINT_ERRORS')[0][1:]))
            assert len(q)==13 and len(errors)==6
            box=check_box(q,errors,native,bounds);box.update(opt=opt,mode=mode);boxes.append(box)
            if mode!='coordinate':
                truth=formula(physical_q(q,mp.mpf(float(.1)),born,tb))
                differences=[abs(a-b) for a,b in zip(native,truth)];assert all(a<=b for a,b in zip(differences,bounds))
                physical.append(dict(opt=opt,mode=mode,values=list(map(str,truth)),errors=list(map(str,differences)),bounds=list(map(str,bounds))))
            if mode=='switch':
                sw=rows(trial['stdout'],'POINT_SWITCH')[0];assert sw[-2:]==['0','18989']
                qs=q.copy();qs[10]=mp.mpf(float(sw[1]));sn=scalars(sw[2:5]);sb=list(map(quad,sw[5:8]))
                b=check_box(qs,errors,sn,sb);b.update(opt=opt,mode='uncertain-switch-arithmetic-only');boxes.append(b)
            assert (Path(r['folder'])/mode/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
        for key in ('cold','late','retry'):assert r[key]['returncode']==0 and r[key]['seconds']<20
        assert r['cold']['stdout']==r['retry']['stdout']==r['runs']['phi']['stdout']
        late=rows(r['late']['stdout'],'POINT_OWNER_RESULT')[0]
        assert late[1:4]==['2','10182','18986'] and late[-3:]==['F','F','point-law']
        assert not rows(r['late']['stdout'],'POINT_POTENTIAL') and not rows(r['late']['stdout'],'POINT_REFERENCE')
        for path in ('cold/own-component.bin','late/own-component.bin','late/retry/own-component.bin'):
            assert (Path(r['folder'])/path).read_bytes()==Path(r['input']).read_bytes()
        old=load(ROOT/'material-point-law'/f'{opt}-result.json');preservation[opt]=old
        assert old['existing_public_type_bodies_exact'] and old['all198_sources_objects_unchanged'] and old['old_consumer_linked_new_core_exact']
        outputs=[v['trial']['stdout'] for v in old['runs'].values()];assert outputs[0]==outputs[1]==outputs[2]
        for trial in old['runs'].values():assert trial['trial']['returncode']==0 and trial['trial']['seconds']<20
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    # Actual uncertain coordinate endpoints: one independent two-query route.
    trial=variants['O0']['runs']['coordinate'];q=scalars(rows(trial['stdout'],'POINT_LAW')[0][1:]);p=rows(trial['stdout'],'POINT_POTENTIAL')[0]
    native=scalars(p[1:4]);bounds=list(map(quad,p[4:7]));clock=rows(trial['stdout'],'POINT_REFERENCE')[0];bc,br=map(quad,clock[5:7])
    o=Oracle(load(ROOT/'pooled-reference/O0-result.json')['runs']['calibrated-8']['stdout']);coordinate=[]
    d=1;A=sum(mp.mpf(f['water_begin'][d]) for f in group)-mp.mpf(group[1]['capacity_begin'][d]);E=sum(mp.mpf(f['water_end'][d]) for f in group)-mp.mpf(group[1]['capacity_end'][d])
    C=mp.mpf(group[0]['capacity_begin'][d]);D=mp.mpf(group[0]['capacity_end'][d])-C;B=E-A
    t0,t1=map(mp.mpf,group[0]['time'][:2]);radius=quad('5e-17')
    for sign in (-1,1):
        x=mp.mpf(float(.1))+sign*radius;b=t0+(t1-t0)*(x*C-A)/(B-x*D)
        assert abs(b-bc)<=br
        value,estimate=o.full(b);truth=formula(physical_q(q,x,b,value));differences=[abs(a-z) for a,z in zip(native,truth)]
        assert all(a<=z for a,z in zip(differences,bounds))
        coordinate.append(dict(height=str(x),birth=str(b),reference=str(value),reference_estimate=str(estimate),physical_errors=list(map(str,differences))))
    assert o.work<=20000 and time.monotonic()-o.started<20
    imports=RAW/'imports';imports.mkdir(exist_ok=True)
    for name in ('audit_science03_pooled_reference.py','audit_science03_pooled_stock_native.py','run_science03.py',
        'run_science03_cold_material.py','run_science03_geometry.py','run_science03_pooled_geometry_integral.py'):
        p=REPO/'tests/macro_complete01'/name;(imports/name).write_bytes(p.read_bytes())
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    old_input=Path(preservation['O0']['input']);(ROOT/'material-point-law/selected-geometry-input.bin').write_bytes(old_input.read_bytes())
    result=dict(status='SELECTED_OPAQUE_SAME_OWNER_BOUNDED_POSITIVE_POINT_SOURCE_AND_LEGACY_ABI_PASS_O0_O2',variants=variants,
        independent_physical_potentials=physical,independent_uncertainty_boxes=boxes,coordinate_endpoints=coordinate,
        coordinate_oracle_work=o.work,coordinate_oracle_seconds=time.monotonic()-o.started,incumbent_point_law_preservation=preservation,
        owner_preparation_work=8804,point_query_work=10182,total_selected_source_work=18986,foreign_owner_checks_paid=51,
        late_limit=18985,late_refusal_work=18986,next_distinct_point_refuses_at=20001,
        physical_point_density_units='1/day; not a water amount/balance or dimensionless reference tolerance',
        scope='Original prescribed two-cell candidate history, controlled hydraulic coefficients. Both pointwise winners and an uncertain-switch arithmetic box pass; the owner rejects foreign state/configuration/physical views and ignores caller clock arrays. No original field trajectory or whole spatial quadrature claim.',
        arithmetic='Conditional real128/libquadmath enclosures including real64 leaf centre error, physical clock and source-reference intervals. Not formal IEEE proof.',
        full_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,schema3_FMR_restart_admitted=False,
        native_state_layout_changed=False,production_dispatch_changed=False,current198_runtime_integration=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
