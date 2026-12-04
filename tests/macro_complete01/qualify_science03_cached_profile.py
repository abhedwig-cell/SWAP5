"""Selected-cell complete query cost, not complete flux-error admission."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha,RECORD
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
from run_science03_pooled_geometry_integral import quad
RAW=PREVIOUS.parent/'cached-positive-profile'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=65;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')};late={o:load(RAW/f'{o}-late.json') for o in variants};observations=[]
    prior=load(RECORD/'SCIENCE03_HYPERBOLIC_PROFILE_QUALIFICATION.json')
    for opt,r in variants.items():
        assert sha(r['executable'])==r['executable_sha256'] and sha(r['input'])==r['input_sha256']
        for e in r['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for label,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            if label=='uncached':
                assert trial['stdout']==prior['variants'][opt]['runs']['phi']['stdout'];continue
            budget=label=='budget';result=rows(trial['stdout'],'PROFILE_RESULT')[0]
            assert rows(trial['stdout'],'PROFILE_PREP')[0][1:4]==['19','8807','8826']
            assert result[1:]==(['F','19','19','14001','14000'] if budget else ['T','43','0','16953','20000'])
            points=rows(trial['stdout'],'PROFILE_POINT');details=rows(trial['stdout'],'PROFILE_DETAIL');cache=rows(trial['stdout'],'PROFILE_CACHE')
            assert len(points)==(18 if budget else 42) and len(details)==len(cache)==len(points)-(1 if budget else 0)
            previous=8855
            for i,t in enumerate(points):
                assert int(t[1])==i+2 and int(t[7])==previous+int(t[6]);previous=int(t[7])
                if budget and i==len(points)-1:assert t[5]=='2' and t[8]=='F' and quad(t[10])==0 and t[-1]=='root-reference-window'
                else:assert t[5]=='1' and t[8]=='T' and t[-1]=='complete' and quad(t[10])>0
            assert previous==int(result[-2])
            assert all(t[3]=='0' and 0<quad(t[7])<=mp.mpf(float(2e-15)) for t in details)
            hits=sum(t[-1]=='T' for t in cache);assert hits==(0 if budget else 14)
            if not budget:
                assert all(t[-1]=='T' for t in cache[-14:]) and all(t[2]=='0' for t in details[-14:])
                assert len(rows(trial['stdout'],'PROFILE_ESTIMATE'))==len(rows(trial['stdout'],'PROFILE_GEOMETRY'))==1
                geom=list(map(quad,rows(trial['stdout'],'PROFILE_GEOMETRY')[0][1:]))
                assert all(abs(geom[i]-geom[i+2])<mp.mpf('1e-20') for i in range(2))
                # Inner point bounds cannot certify the unsampled outer remainder.
                assert abs(geom[1]-geom[3])>geom[5]
            else:assert not rows(trial['stdout'],'PROFILE_ESTIMATE') and not rows(trial['stdout'],'PROFILE_GEOMETRY')
            observations.append(dict(opt=opt,label=label,work=int(result[-2]),cap=int(result[-1]),queries=int(result[2]),cache_hits=hits,seconds=trial['seconds']))
        assert r['runs']['phi-cold']['stdout']==r['runs']['budget-cold']['stdout']==r['runs']['phi']['stdout']
        assert rows(r['runs']['phi']['stdout'],'PROFILE_DETAIL')==rows(r['runs']['darcy']['stdout'],'PROFILE_DETAIL')
        l=late[opt];assert l['executable_sha256']==r['executable_sha256'] and l['input_sha256']==r['input_sha256']
        assert rows(l['trial']['stdout'],'PROFILE_RESULT')[0][1:]==['F','43','43','16953','16952']
        assert rows(l['trial']['stdout'],'PROFILE_POINT')[-1][-1]=='root-point-law'
        assert not rows(l['trial']['stdout'],'PROFILE_ESTIMATE')
        assert l['recovery']['stdout']==r['runs']['phi']['stdout']
        assert all(t['returncode']==0 and t['seconds']<20 for t in (l['trial'],l['recovery']))
        for p in Path(r['folder']).rglob('own-component.bin'):assert p.read_bytes()==Path(r['input']).read_bytes()
    assert all(variants['O0']['runs'][label]['stdout']==variants['O2']['runs'][label]['stdout'] for label in variants['O0']['runs'])
    assert all(late['O0'][label]['stdout']==late['O2'][label]['stdout'] for label in ('trial','recovery'))
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_NODE1_ALL43_MATERIAL_QUERIES_WITHIN_SINGLE_CAP_PASS_O0_O2',variants=variants,late=late,observations=observations,
        scope='Prescribed original source-derived two-cell history; node1 only, both domains. Controlled K1/K100 hydraulic views. Three-panel positive Gauss14 cost/coverage prototype; no solved field trajectory.',
        external_actual_metadata_work=19,owner_preparation_work=8807,old_uniform_point_work=29,total_work=16953,cap=20000,cache_hits=14,
        selected_cell_all_material_queries_available=True,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,
        source_amount_qualified=False,water_inventory_qualified=False,current198_runtime_integration=False,native_state_layout_changed=False,
        production_dispatch_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False,
        next_gate='Bound outer spatial integration including max switches and one-sided birth seams; point-error sums and small coverage discrepancy are not a quadrature remainder. Then typed owned source/amount/both rows/inventory and coupled/native gates.',
        recovery='Real last-leaf cap16952 refusal at16953 preserves native bytes; fresh own-component recovery exactly equals direct cap20000. Computational refusal/recovery only, not a physical coupled step rollback.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
