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
ROOT=PREVIOUS.parent;RAW=ROOT/'owned-root-source'
def load(p):return json.loads(Path(p).read_text())
def fm(x):
    z=F(x);return mp.mpf(z.numerator)/z.denominator

def run():
    mp.mp.dps=75;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    oracles={key:load(sorted(RAW.glob('oracle-'+key+'-*.json'))[-1]) for key in ('interior','coordinate-minus','coordinate-plus','entry-domain1')}
    for r in oracles.values():assert r['work']<=20000 and r['seconds']<20 and sha(RAW/('source-'+r['script_sha256']+'.py'))==r['script_sha256']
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
    for opt,r in variants.items():
        for e in r['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for label,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            t=rows(trial['stdout'],'OWNED_ROOT')[0];status,used,paid=map(int,t[1:4])
            if label in ('entry-domain2','tiny','outside','budget','late'):
                expected=dict(**{'entry-domain2':(4,161,8965,'root-reference-window'),'tiny':(3,24,8828,'root-time-bound'),'outside':(0,20,8824,'root-coordinate'),'budget':(2,197,9001,'root-reference-window'),'late':(2,258,9062,'root-point-law')})[label]
                assert (status,used,paid,t[-1])==expected and t[4]=='F' and not rows(trial['stdout'],'OWNED_VALUE');continue
            expected_used=23 if label.startswith('tip') else 2697 if label=='entry-domain1' else 258
            assert (status,used,paid)==(1,expected_used,8804+expected_used+(51 if label=='guards' else 0)) and t[-3:]==['T','T','complete']
            c=list(map(quad,rows(trial['stdout'],'OWNED_COORD')[0][1:]));v=rows(trial['stdout'],'OWNED_VALUE')[0];native=scalars(v[1:4]);bounds=list(map(quad,v[4:7]))
            inc=rows(trial['stdout'],'OWNED_INCREMENT')[0];iv=mp.mpf(float(inc[1]));ie=quad(inc[2])
            truth_data=tip(1 if label=='tip-domain1' else 2) if label.startswith('tip') else oracles['entry-domain1' if label=='entry-domain1' else 'interior']
            tests=[truth_data]+([oracles['coordinate-minus'],oracles['coordinate-plus']] if label=='coordinate' else [])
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
        for folder,old in (('pooled-birth-point-source',prior),('pooled-window-point-source',windows),('pooled-window-point-preservation',absolute)):
            now=load(ROOT/folder/f'{opt}-result.json')
            for e in now['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source'])
            for label,trial in now['runs'].items():assert trial['stdout']==old['variants'][opt]['runs'][label]['stdout'] and trial['returncode']==0 and trial['seconds']<20
            for label in ('cold','late','retry'):assert now[label]['stdout']==old['variants'][opt][label]['stdout'] and now[label]['returncode']==0 and now[label]['seconds']<20
    assert all(variants['O0']['runs'][label]['stdout']==variants['O2']['runs'][label]['stdout'] for label in variants['O0']['runs'])
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_OWNED_ROOT_INTERIOR_TIP_D1_ENTRY_AND_OLD_POLICIES_PASS_WITH_TWO_OPEN_LIMITS_O0_O2',variants=variants,independent_oracles=oracles,observations=observations,
        owner_preparation_work=8804,interior_work=258,interior_total_work=9062,tip_work=23,tip_total_work=8827,
        domain1_entry_work=2697,domain1_entry_total_work=11501,late_limit=9061,late_refusal_work=9062,
        open_limits=['Domain2 entry: reference-window precision refusal4 at8965 total; no partial output.','Tiny positive normalized root1e-200: existing time-bound unsupported3 at8828 total; exact tip is separately proved and available.'],
        old_absolute_generic_window_birth_policies_exact=True,physical_native_words_exact=True,
        scope='Original prescribed two-cell history and controlled hydraulic views. Conditional real128 numerical allowances and independent high-precision reference windows. Newborn source leaf only; entire chart family and outer spatial quadrature NOT qualified.',
        entire_newborn_chart_family_qualified=False,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,
        current198_runtime_integration=False,native_state_layout_changed=False,production_dispatch_changed=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
