"""Correlated positive window composition, sequential budget and old policy."""
import json
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from audit_science03_pooled_stock_native import parse
from qualify_science03_pooled_enclosure import actual
from qualify_science03_pooled_point_source import rows,scalars,formula,check_box
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-window-point-source'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    old=json.loads(actual('SCIENCE03_POOLED_POINT_SOURCE_EVIDENCE.zip','qualification.json'))
    window=json.loads(actual('SCIENCE03_POOLED_REFERENCE_WINDOW_EVIDENCE.zip','qualification.json'))
    refs=window['independent_identities'];tn=mp.mpf(refs['0p1']['absolute_end']);data=parse(Path(variants['O0']['input']).read_bytes())
    theta=mp.mpf(data['frames'][-2]['time'][3]);ts=mp.mpf(float(.405));tr=mp.mpf(float(.055))
    total=sum(map(mp.mpf,data['frames'][-2]['capacity_end']));observations=[];boxes=[]
    def physical(q,height,increment,birth,domain=2):
        z=q.copy();z[0]=4*q[9]/q[11]*mp.sqrt(1-total);z[3]=ts-theta;z[4]=ts-tr;z[5]=4-birth;z[6]=ts-theta+increment
        z[12]=(mp.mpf(1) if domain==1 else mp.mpf(float(.5)))-height-mp.mpf(float(-.2))
        return formula(z)
    for opt,r in variants.items():
        for key in ('height01','height02'):
            h=quad(rows(window['variants'][opt]['runs'][key]['stdout'],'WINDOW_HEIGHT')[0][1])
            assert h==mp.mpf(float(.1 if key=='height01' else .2))
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for mode,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            t=rows(trial['stdout'],'POINT_OWNER_RESULT')[0];oldmat=mode=='old-material'
            assert t[1:3]==(['1','29'] if oldmat else ['1','5170']) and t[-3:]==['T','T','complete']
            assert int(t[3])==(8833 if oldmat else 14025 if mode=='guards' else 13974)
            p=rows(trial['stdout'],'POINT_POTENTIAL')[0];native=scalars(p[1:4]);bounds=list(map(quad,p[4:7]));q=scalars(rows(trial['stdout'],'POINT_LAW')[0][1:])
            errors=list(map(quad,rows(trial['stdout'],'POINT_ERRORS')[0][1:]));b=check_box(q,errors,native,bounds);b.update(opt=opt,mode=mode);boxes.append(b)
            assert int(p[7])==(2 if mode=='darcy' else 1)
            truth=physical(q,mp.mpf(float(.1)),tn if oldmat else mp.mpf(refs['0p1']['value']),
                mp.mpf(0) if oldmat else mp.mpf(F(refs['0p1']['window_begin_exact']).numerator)/F(refs['0p1']['window_begin_exact']).denominator,
                1 if oldmat else 2)
            diffs=[abs(a-b) for a,b in zip(native,truth)];assert all(a<=b for a,b in zip(diffs,bounds))
            observations.append(dict(opt=opt,mode=mode,point='first',errors=list(map(str,diffs)),bounds=list(map(str,bounds))))
            inc=rows(trial['stdout'],'POINT_INCREMENT')[0];ic=mp.mpf(float(inc[1]));ir=quad(inc[2])
            assert abs(ic-(tn if oldmat else mp.mpf(refs['0p1']['value'])))<=ir
            reference=rows(trial['stdout'],'POINT_REFERENCE')[0];bc=mp.mpf(float(reference[2]));br=quad(reference[4])
            assert abs(bc-(0 if oldmat else mp.mpf(refs['0p1']['absolute_begin'])))<=br<=mp.mpf(float(2e-15))
            second=rows(trial['stdout'],'WINDOW_SECOND')[0];assert second[1]=='5298'
            assert int(second[2])==(14131 if oldmat else 19323 if mode=='guards' else 19272)
            n2=scalars(second[3:6]);e2=list(map(quad,second[6:9]));exact=F(refs['0p2']['window_begin_exact'])
            truth=physical(q,mp.mpf(float(.2)),mp.mpf(refs['0p2']['value']),mp.mpf(exact.numerator)/exact.denominator)
            diff=[abs(a-b) for a,b in zip(n2,truth)];assert all(a<=b for a,b in zip(diff,e2))
            observations.append(dict(opt=opt,mode=mode,point='second',errors=list(map(str,diff)),bounds=list(map(str,e2))))
            if not oldmat:assert rows(trial['stdout'],'WINDOW_THIRD_REFUSED')[0][1:]==['20001','reference-window']
            if mode=='coordinate':
                for endpoint in old['coordinate_endpoints']:
                    x=mp.mpf(endpoint['height']);birth=mp.mpf(endpoint['birth']);increment=tn-mp.mpf(endpoint['reference'])
                    truth=physical(q,x,increment,birth);assert all(abs(a-b)<=c for a,b,c in zip(native,truth,bounds))
            assert (Path(r['folder'])/mode/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
        for key in ('cold','late','retry'):assert r[key]['returncode']==0 and r[key]['seconds']<20
        assert r['cold']['stdout']==r['retry']['stdout']==r['runs']['phi']['stdout']
        late=rows(r['late']['stdout'],'POINT_OWNER_RESULT')[0];assert late[1:4]==['2','5170','13974'] and late[-3:]==['F','F','point-law']
        assert not rows(r['late']['stdout'],'POINT_POTENTIAL')
        for path in ('cold/own-component.bin','late/own-component.bin','late/retry/own-component.bin'):
            assert (Path(r['folder'])/path).read_bytes()==Path(r['input']).read_bytes()
        legacy=load(ROOT/'pooled-window-point-preservation'/f'{opt}-result.json')
        assert legacy['runs']['phi']['stdout']==old['variants'][opt]['runs']['phi']['stdout']
        for key in ('cold','late','retry'):assert legacy[key]['stdout']==old['variants'][opt][key]['stdout']
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_CORRELATED_WINDOW_TWO_DISTINCT_POINTS_SINGLE_CAP_AND_ABSOLUTE_POLICY_PRESERVATION_PASS_O0_O2',
        variants=variants,observations=observations,independent_boxes=boxes,owner_preparation_work=8804,first_point_work=5170,
        second_point_work=5298,two_point_total_work=19272,old_material_point_work=29,late_limit=13973,late_refusal_work=13974,
        third_distinct_point_refuses_at=20001,
        scope='Original prescribed two-cell history and controlled hydraulic views. Two exact distinct point densities under one cap, retained common-clock correlation and true chronology, source-owned references only. No spatial quadrature/water-balance or field trajectory claim.',
        numerical_policy='Explicit window constructor; existing absolute constructor retained exactly. Ephemeral numerical owner/report requires fresh compilation; physical/native state and existing198 ABI unchanged.',
        complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,schema3_FMR_restart_admitted=False,
        native_state_layout_changed=False,production_dispatch_changed=False,current198_runtime_integration=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
