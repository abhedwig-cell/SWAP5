"""Selected owned root coordinates: physical bounds, exact old policies, open limits."""
import json
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_enclosure import actual
from qualify_science03_pooled_point_source import rows,scalars
from run_science03_pooled_geometry_integral import quad
from qualify_science03_root_age_density import weighted
from audit_science03_pooled_stock_native import parse
ROOT=PREVIOUS.parent;RAW=ROOT/'native-hyperbolic'
def load(p):return json.loads(Path(p).read_text())
def fm(x):
    z=F(x);return mp.mpf(z.numerator)/z.denominator

def run():
    mp.mp.dps=75;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    owned=json.loads(actual('SCIENCE03_OWNED_ROOT_EVIDENCE.zip','qualification.json'))
    independent=json.loads(actual('SCIENCE03_POOLED_HYPERBOLIC_EVIDENCE.zip','qualification.json'))
    oracles=owned['independent_oracles']
    prior=json.loads(actual('SCIENCE03_POOLED_BIRTH_POINT_EVIDENCE.zip','qualification.json'))
    windows=json.loads(actual('SCIENCE03_POOLED_WINDOW_POINT_EVIDENCE.zip','qualification.json'))
    absolute=json.loads(actual('SCIENCE03_POOLED_POINT_SOURCE_EVIDENCE.zip','qualification.json'))
    data=parse(Path(variants['O0']['input']).read_bytes());group=data['frames'][-2:];observations=[]
    qbase=scalars(rows(prior['variants']['O0']['runs']['phi']['stdout'],'POINT_LAW')[0][1:])
    def tip(domain):
        d=domain-1;t0,t1=map(F.from_float,group[0]['time'][:2]);span=t1-t0
        A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
        E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d]);C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
        entry=t0 if A>=0 else t0-span*A/B
        return dict(domain=domain,root='0',birth=str(fm(t1)),increment='0',height=str(fm((A+B)/(C+D))),root_scale=str(mp.sqrt(fm(t1-entry))),derivative=str(fm((B*C-A*D)/(span*(C+D)**2))))
    c=list(map(quad,rows(variants['O0']['runs']['near-tip']['stdout'],'OWNED_COORD')[0][1:]));u=c[10]
    t0,t1=map(F.from_float,group[0]['time'][:2]);span=t1-t0;d=0
    A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
    E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d]);C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
    born=fm(t1)-u*u*fm(span);fraction=(born-fm(t0))/fm(span)
    observed=independent['observations']['profile'];uncertainty=mp.mpf(observed['independent_window_error'])+mp.mpf('1e-60')
    near=dict(domain=1,birth=str(born),root=str(u*mp.sqrt(fm(span))),root_scale=str(mp.sqrt(fm(span))),
        height=str((fm(A)+fraction*fm(B))/(fm(C)+fraction*fm(D))),derivative=str(fm(B*C-A*D)/(fm(span)*(fm(C)+fraction*fm(D))**2)),
        increment=observed['value'],label='near-tip')
    for opt,r in variants.items():
        for e in r['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for label,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            t=rows(trial['stdout'],'OWNED_ROOT')[0];status,used,paid=map(int,t[1:4])
            if label in ('entry-domain2','tiny','outside','budget','late'):
                expected=dict(**{'entry-domain2':(4,161,8965,'root-reference-window'),'tiny':(3,24,8828,'root-time-bound'),'outside':(0,20,8824,'root-coordinate'),'budget':(2,197,9001,'root-reference-window'),'late':(2,226,9030,'root-point-law')})[label]
                assert (status,used,paid,t[-1])==expected and t[4]=='F' and not rows(trial['stdout'],'OWNED_VALUE');continue
            expected_used=23 if label.startswith('tip') else 2697 if label=='entry-domain1' else 418 if label=='near-tip' else 226
            assert (status,used,paid)==(1,expected_used,8804+expected_used+(51 if label=='guards' else 0)) and t[-3:]==['T','T','complete']
            c=list(map(quad,rows(trial['stdout'],'OWNED_COORD')[0][1:]));v=rows(trial['stdout'],'OWNED_VALUE')[0];native=scalars(v[1:4]);bounds=list(map(quad,v[4:7]))
            inc=rows(trial['stdout'],'OWNED_INCREMENT')[0];iv=mp.mpf(float(inc[1]));ie=quad(inc[2])
            truth_data=tip(1 if label=='tip-domain1' else 2) if label.startswith('tip') else near if label=='near-tip' else oracles['entry-domain1' if label=='entry-domain1' else 'interior']
            tests=[truth_data]+([oracles['coordinate-minus'],oracles['coordinate-plus']] if label=='coordinate' else [])
            if label=='near-tip':tests=[dict(near,increment=str(mp.mpf(near['increment'])+sign*uncertainty)) for sign in (-1,1)]
            for oracle in tests:
                for centre,radius,key in ((c[0],c[1],'height'),(c[2],c[3],'birth'),(c[4],c[5],'root'),(c[6],c[7],'derivative'),(c[8],c[9],'root_scale')):
                    assert abs(centre-mp.mpf(oracle[key]))<=radius,(label,key,centre,oracle[key],radius)
                increment=mp.mpf(oracle['increment']);assert abs(iv-increment)<=ie
                q=qbase.copy();domain=oracle['domain'];q[0]=4*q[9]/q[11]*mp.sqrt(1-sum(map(mp.mpf,group[0]['capacity_end'])))
                q[3]=mp.mpf(float(.405))-mp.mpf(group[0]['time'][3]);q[4]=mp.mpf(float(.405))-mp.mpf(float(.055))
                q[6]=q[3]+increment;q[10]=mp.mpf(100 if label=='darcy' else 1)
                q[12]=(mp.mpf(1) if domain==1 else mp.mpf(float(.5)))-mp.mpf(oracle['height'])-mp.mpf(float(-.2))
                truth=[x*mp.mpf(oracle['root_scale']) for x in weighted(q,mp.mpf(oracle['root']),mp.mpf(oracle['derivative']))]
                diff=[abs(a-b) for a,b in zip(native,truth)];assert all(a<=b for a,b in zip(diff,bounds)),(label,diff,bounds)
                observations.append(dict(opt=opt,label=label,coordinate_case=oracle.get('label','tip'),errors=list(map(str,diff)),bounds=list(map(str,bounds)),work=paid))
            if label.startswith('tip'):assert c[2]==4 and c[3]==c[4]==c[5]==0 and iv==ie==native[1]==0
        for label in ('phi-cold','budget-cold','late-cold'):assert r['runs'][label]['stdout']==r['runs']['phi']['stdout']
        for p in Path(r['folder']).rglob('own-component.bin'):assert p.read_bytes()==Path(r['input']).read_bytes()
        for label in ('tip','tip-domain1','entry-domain1','entry-domain2','tiny','outside'):
            assert r['runs'][label]['stdout']==owned['variants'][opt]['runs'][label]['stdout']
    assert all(variants['O0']['runs'][label]['stdout']==variants['O2']['runs'][label]['stdout'] for label in variants['O0']['runs'])
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    window=json.loads(actual('SCIENCE03_POOLED_REFERENCE_WINDOW_EVIDENCE.zip','qualification.json'))
    p2=window['independent_identities']['0p2'];d=1;x=F.from_float(.2)
    t0,t1=map(F.from_float,group[0]['time'][:2]);span=t1-t0
    A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
    E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d]);C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
    fraction=(x*C-A)/(B-x*D);born=fm(p2['window_begin_exact']);root=mp.sqrt(fm(t1)-born)
    scale=mp.sqrt(fm(span*(1+A/B)));derivative=fm((B*C-A*D)/(span*(C+fraction*D)**2))
    for opt in variants:
        extra=load(RAW/('point02-'+opt)/'result.json');trial=extra['trial'];assert trial['returncode']==0 and trial['seconds']<20
        assert extra['executable_sha256']==variants[opt]['executable_sha256']==sha(extra['executable'])
        assert rows(trial['stdout'],'OWNED_ROOT')[0][1:4]==['1','258','9062']
        c=list(map(quad,rows(trial['stdout'],'OWNED_COORD')[0][1:]));assert abs(c[0]-mp.mpf(float(.2)))<=c[1] and abs(c[2]-born)<=c[3]
        inc=rows(trial['stdout'],'OWNED_INCREMENT')[0];assert abs(mp.mpf(float(inc[1]))-mp.mpf(p2['value']))<=quad(inc[2])
        q=qbase.copy();q[0]=4*q[9]/q[11]*mp.sqrt(1-sum(map(mp.mpf,group[0]['capacity_end'])))
        q[3]=mp.mpf(float(.405))-mp.mpf(group[0]['time'][3]);q[4]=mp.mpf(float(.405))-mp.mpf(float(.055))
        q[6]=q[3]+mp.mpf(p2['value']);q[12]=mp.mpf(float(.5))-mp.mpf(float(.2))-mp.mpf(float(-.2))
        truth=[v*scale for v in weighted(q,root,derivative)];v=rows(trial['stdout'],'OWNED_VALUE')[0];native=scalars(v[1:4]);bounds=list(map(quad,v[4:7]))
        assert all(abs(a-b)<=c for a,b,c in zip(native,truth,bounds))
        assert (RAW/('point02-'+opt)/'own-component.bin').read_bytes()==Path(variants[opt]['input']).read_bytes()
    assert load(RAW/'point02-O0/result.json')['trial']['stdout']==load(RAW/'point02-O2/result.json')['trial']['stdout']
    helper_observations=[];functions=(mp.exp,mp.sinh,mp.cosh,mp.asinh)
    for opt in variants:
        h=load(RAW/('helpers-'+opt)/'result.json');assert h['run']['returncode']==0 and h['run']['seconds']<20
        assert sha(h['source'])==h['source_sha256'] and sha(h['object'])==h['object_sha256']
        for t in rows(h['run']['stdout'],'HYPERBOLIC_DISC'):
            i,j=map(int,t[1:3]);valid=t[3]=='T';c,r,v,e=map(quad,t[4:8])
            expected=not(i==8 or i==6 and j<=3 or i==7 and j==4);assert valid==expected
            if not valid:assert v==e==0;continue
            maximum=mp.mpf(0)
            for k in range(32):
                point=c+r*mp.exp(2j*mp.pi*k/32);error=abs(functions[j-1](point)-v);maximum=max(maximum,error);assert error<=e
            helper_observations.append(dict(opt=opt,case=i,function=j,circle_points=32,maximum_error=str(maximum),bound=str(e)))
    assert load(RAW/'helpers-O0/result.json')['run']['stdout']==load(RAW/'helpers-O2/result.json')['run']['stdout']
    result=dict(status='SELECTED_NATIVE_HYPERBOLIC_SOURCE_AND_GUARDED_DISCS_PASS_O0_O2',variants=variants,observations=observations,
        independent_oracles=oracles,near_tip_oracle=near,near_tip_oracle_uncertainty=str(uncertainty),helper_observations=helper_observations,
        owner_preparation_work=8804,interior_work=226,interior_total_work=9030,near_tip_reference_work=389,old_near_tip_reference_work=1445,height02_reference_work=229,height02_total_work=9062,
        tip_total_work=8827,domain1_entry_total_work=11501,late_limit=9029,late_refusal_work=9030,
        exact_tip_entry_and_two_open_censors_preserved=True,
        scope='Original prescribed two-cell history; conditional real128 hyperbolic/constitutive/geometry/Jacobian/word enclosures and independent source truth. Not formal IEEE proof, entire chart family or full outer spatial qualification.',
        whole_source_available=False,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,
        current198_runtime_integration=False,native_state_layout_changed=False,production_dispatch_changed=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
