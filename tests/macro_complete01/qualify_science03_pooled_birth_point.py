"""Three owned points, paid unsupported fallback, and exact old policies."""
import json
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_enclosure import actual
from qualify_science03_pooled_point_source import rows,scalars,formula,check_box
from run_science03_pooled_geometry_integral import quad
from audit_science03_pooled_stock_native import parse
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-birth-point-source'
def load(p):return json.loads(Path(p).read_text())
def birth(r):
    x=F(r['window_begin_exact']);return mp.mpf(x.numerator)/x.denominator

def run():
    mp.mp.dps=75;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    window=json.loads(actual('SCIENCE03_POOLED_REFERENCE_WINDOW_EVIDENCE.zip','qualification.json'))
    incumbent=json.loads(actual('SCIENCE03_POOLED_WINDOW_POINT_EVIDENCE.zip','qualification.json'))
    absolute=json.loads(actual('SCIENCE03_POOLED_POINT_SOURCE_EVIDENCE.zip','qualification.json'))
    refs=window['independent_identities'];tn=mp.mpf(refs['0p1']['absolute_end'])
    third=load(sorted(RAW.glob('identity-d2-0p3-*.json'))[-1]);fallback=load(sorted(RAW.glob('identity-d1-0p3-*.json'))[-1])
    for r in (third,fallback):
        assert r['status']=='SELECTED_SAME_PREFIX_POSITIVE_TIME_WINDOW_IDENTITY_PASS' and r['work']<=20000 and r['seconds']<20
        assert mp.mpf(r['identity_error'])<mp.mpf('1e-45') and mp.mpf(r['wrong_clock_reset_error'])>mp.mpf('.001')
        assert sha(RAW/('source-'+r['source_sha256']+'.py'))==r['source_sha256']
    data=parse(Path(variants['O0']['input']).read_bytes());total=sum(map(mp.mpf,data['frames'][-2]['capacity_end']))
    theta=mp.mpf(data['frames'][-2]['time'][3]);ts=mp.mpf(float(.405));tr=mp.mpf(float(.055))
    observations=[];boxes=[]
    def physical(q,height,increment,born,domain=2):
        z=q.copy();z[0]=4*q[9]/q[11]*mp.sqrt(1-total);z[3]=ts-theta;z[4]=ts-tr;z[5]=4-born;z[6]=ts-theta+increment
        z[12]=(mp.mpf(1) if domain==1 else mp.mpf(float(.5)))-height-mp.mpf(float(-.2));return formula(z)
    for opt,r in variants.items():
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for mode,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            t=rows(trial['stdout'],'POINT_OWNER_RESULT')[0];old=mode=='old-material';fb=mode=='fallback'
            expected_used=29 if old else 3920 if fb else 263
            expected_total=8833 if old else 12724 if fb else 9118 if mode=='guards' else 9067
            assert t[1:4]==list(map(str,(1,expected_used,expected_total))) and t[-3:]==['T','T','complete']
            work=rows(trial['stdout'],'BIRTH_WORK')[0][1:]
            assert work==(['0','0'] if old else ['13','3873'] if fb else ['229','0'])
            p=rows(trial['stdout'],'POINT_POTENTIAL')[0];native=scalars(p[1:4]);bounds=list(map(quad,p[4:7]));q=scalars(rows(trial['stdout'],'POINT_LAW')[0][1:])
            errors=list(map(quad,rows(trial['stdout'],'POINT_ERRORS')[0][1:]));box=check_box(q,errors,native,bounds);box.update(opt=opt,mode=mode);boxes.append(box)
            assert int(p[7])==(2 if mode=='darcy' else 1)
            ref=fallback if fb else refs['0p1'];increment=tn if old else mp.mpf(ref['value']);born=mp.mpf(0) if old else birth(ref)
            truth=physical(q,mp.mpf(float(.3 if fb else .1)),increment,born,1 if old or fb else 2)
            diff=[abs(a-b) for a,b in zip(native,truth)];assert all(a<=b for a,b in zip(diff,bounds))
            observations.append(dict(opt=opt,mode=mode,point='first',errors=list(map(str,diff)),bounds=list(map(str,bounds)),work=expected_total))
            inc=rows(trial['stdout'],'POINT_INCREMENT')[0];assert abs(mp.mpf(float(inc[1]))-increment)<=quad(inc[2])
            reference=rows(trial['stdout'],'POINT_REFERENCE')[0];assert abs(mp.mpf(float(reference[2]))-(tn-increment))<=quad(reference[4])<=mp.mpf(float(2e-15))
            second=rows(trial['stdout'],'WINDOW_SECOND')[0];expected_second=9128 if old else 13019 if fb else 9413 if mode=='guards' else 9362
            assert second[1:3]==list(map(str,(295,expected_second)))
            n2=scalars(second[3:6]);e2=list(map(quad,second[6:9]));truth=physical(q,mp.mpf(float(.2)),mp.mpf(refs['0p2']['value']),birth(refs['0p2']))
            diff=[abs(a-b) for a,b in zip(n2,truth)];assert all(a<=b for a,b in zip(diff,e2))
            if not old:
                t3=rows(trial['stdout'],'BIRTH_THIRD')[0];assert t3[1:3]==list(map(str,(359,expected_second+359)))
                n3=scalars(t3[3:6]);e3=list(map(quad,t3[6:9]));truth=physical(q,mp.mpf(float(.3)),mp.mpf(third['value']),birth(third))
                diff=[abs(a-b) for a,b in zip(n3,truth)];assert all(a<=b for a,b in zip(diff,e3))
                observations.append(dict(opt=opt,mode=mode,point='third',errors=list(map(str,diff)),bounds=list(map(str,e3)),work=expected_second+359))
            if mode=='coordinate':
                for e in absolute['coordinate_endpoints']:
                    truth=physical(q,mp.mpf(e['height']),tn-mp.mpf(e['reference']),mp.mpf(e['birth']))
                    assert all(abs(a-b)<=c for a,b,c in zip(native,truth,bounds))
        for key in ('cold','late','retry'):assert r[key]['returncode']==0 and r[key]['seconds']<20
        assert r['cold']['stdout']==r['retry']['stdout']==r['runs']['phi']['stdout']
        late=rows(r['late']['stdout'],'POINT_OWNER_RESULT')[0];assert late[1:4]==['2','263','9067'] and late[-3:]==['F','F','point-law']
        assert not rows(r['late']['stdout'],'POINT_POTENTIAL')
        for p in Path(r['folder']).rglob('own-component.bin'):assert p.read_bytes()==Path(r['input']).read_bytes()
        for folder,prior in (('pooled-window-point-preservation',absolute),('pooled-window-point-source',incumbent)):
            legacy=load(ROOT/folder/f'{opt}-result.json')
            for e in legacy['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source'])
            for key,trial in legacy['runs'].items():assert trial['stdout']==prior['variants'][opt]['runs'][key]['stdout'] and trial['returncode']==0 and trial['seconds']<20
            for key in ('cold','late','retry'):assert legacy[key]['stdout']==prior['variants'][opt][key]['stdout'] and legacy[key]['returncode']==0 and legacy[key]['seconds']<20
            for p in Path(legacy['folder']).rglob('own-component.bin'):assert p.read_bytes()==Path(r['input']).read_bytes()
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_BIRTH_POINT_OWNER_THREE_POINTS_PAID_FALLBACK_OLD_POLICIES_EXACT_PASS_O0_O2',variants=variants,
        independent_third=third,independent_fallback=fallback,observations=observations,independent_boxes=boxes,
        owner_preparation_work=8804,point_work=[263,295,359],three_point_total_work=9721,old_material_point_work=29,
        fallback_chart_work=13,fallback_generic_work=3873,fallback_first_total_work=12724,late_limit=9066,late_refusal_work=9067,
        old_absolute_and_window_policies_exact=True,physical_native_words_exact=True,
        scope='Original prescribed two-cell history and controlled hydraulic views; individual positive point densities, conditional real128 bounds. No complete spatial flux integral, source amount, row, solved field step or formal IEEE proof.',
        numerical_policy='New explicit birth constructor. Only UNSUPPORTED charts may use generic window with same remaining budget. Work, panel and precision refusal never restart or reset a proposal.',
        complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,current198_runtime_integration=False,
        native_state_layout_changed=False,production_dispatch_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
