"""Preserve the fixed-budget whole-source censor; never promote partial flux."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
from run_science03_pooled_geometry_integral import quad
ROOT=PREVIOUS.parent;RAW=ROOT/'positive-source-profile'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=65;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')};observations=[]
    for opt,r in variants.items():
        for e in r['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for label,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            prep=rows(trial['stdout'],'PROFILE_PREP')[0];assert prep[1:4]==['19','8804','8823']
            result=rows(trial['stdout'],'PROFILE_RESULT')[0];budget=label=='budget'
            assert result[1:]==(['F','7','7','14001','14000'] if budget else ['F','30','30','20001','20000'])
            assert not rows(trial['stdout'],'PROFILE_ESTIMATE') and not rows(trial['stdout'],'PROFILE_GEOMETRY')
            points=rows(trial['stdout'],'PROFILE_POINT');details=rows(trial['stdout'],'PROFILE_DETAIL')
            assert len(points)==(6 if budget else 29) and len(details)==len(points)-1
            previous=8852
            for i,t in enumerate(points):
                assert int(t[1])==i+2 and int(t[7])==previous+int(t[6]);previous=int(t[7])
                assert int(t[7])<=int(result[-1])+1
                if i<len(points)-1:assert t[5]=='1' and t[8]=='T' and t[-1]=='complete' and quad(t[10])>0
                else:assert t[5]=='2' and t[8]=='F' and quad(t[10])==0 and t[-1]=='root-reference-window'
            assert previous==int(result[-2])
            assert details[0][1:4]==['2','1445','0']
            first_root=quad(details[0][4]);delta=4-quad(details[0][5]);assert abs(delta-first_root**2)<mp.mpf('1e-30')
            assert all(t[3]=='0' and 0<quad(t[7])<=mp.mpf(float(2e-15)) for t in details)
            if not budget:
                assert points[-2][1:8]==['29','1','2','14','1','194','19570']
                assert points[-1][1:8]==['30','2','3','1','2','431','20001']
                assert sum(int(t[2]) for t in details)==9960
            observations.append(dict(opt=opt,label=label,complete=False,work=int(result[-2]),cap=int(result[-1]),visited=int(result[2]),seconds=trial['seconds'],first_near_tip_root=str(first_root),first_near_tip_age=str(delta),first_reference_work=1445,last_successful_work=int(points[-2][7])))
        assert r['runs']['phi-cold']['stdout']==r['runs']['budget-cold']['stdout']==r['runs']['phi']['stdout']
        assert rows(r['runs']['phi']['stdout'],'PROFILE_DETAIL')==rows(r['runs']['darcy']['stdout'],'PROFILE_DETAIL')
        for p in Path(r['folder']).rglob('own-component.bin'):assert p.read_bytes()==Path(r['input']).read_bytes()
    assert all(variants['O0']['runs'][label]['stdout']==variants['O2']['runs'][label]['stdout'] for label in variants['O0']['runs'])
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_WHOLE_POSITIVE_PROFILE_CENSORED_BY_FIXED_SOURCE_BUDGET_O0_O2',variants=variants,observations=observations,
        external_actual_metadata_work=19,owner_preparation_work=8804,old_uniform_point_work=29,
        successful_newborn_points=28,failed_query=30,last_domain1_success_work=19570,refused_work=20001,
        successful_domain1_reference_visits=9960,first_near_tip_reference_work=1445,
        recovery='Native source component bytes remain original; cold and fresh recovery exactly reproduce the same direct20000cap censor. No solved physical step or coupled rollback claim.',
        next_hypothesis='Before-window root chart carries sqrt(r*r+delta), whose complex branch points approach the real axis as delta=q-b shrinks. Derive and independently enclose r=sqrt(delta)*sinh(v), roots sqrt(delta)*sinh(v)/cosh(v), exact difference sqrt(delta)*exp(-v), and its actual positive Jacobian before a native candidate. No age epsilon, history mean or cap change.',
        complete_flux_quadrature_qualified=False,whole_source_available=False,source_amount_qualified=False,water_inventory_qualified=False,
        entire_newborn_chart_family_qualified=False,whole_coupled_source_qualified=False,current198_runtime_integration=False,
        native_state_layout_changed=False,production_dispatch_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
