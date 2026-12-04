"""Selected positive time-window proof and exact full-prefix/point preservation."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_enclosure import actual
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-reference-window'
def load(p):return json.loads(Path(p).read_text())
def row(text,key):return next(l.split() for l in text.splitlines() if l.startswith(key+' '))
def run():
    mp.mp.dps=75;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')};observations=[]
    previous=json.loads(actual('SCIENCE03_POOLED_NATIVE_FACTORED_EVIDENCE.zip','qualification.json'))
    old_point=json.loads(actual('SCIENCE03_POOLED_POINT_SOURCE_EVIDENCE.zip','qualification.json'))
    identities={k:load(sorted(RAW.glob('identity-'+k+'-*.json'))[-1]) for k in ('0p1','0p2')}
    for r in identities.values():
        assert r['status']=='SELECTED_SAME_PREFIX_POSITIVE_TIME_WINDOW_IDENTITY_PASS' and r['work']<=20000 and r['seconds']<20
        assert mp.mpf(r['identity_error'])<mp.mpf('1e-45') and mp.mpf(r['wrong_clock_reset_error'])>mp.mpf('1e-3')
        assert sha(RAW/('source-'+r['source_sha256']+'.py'))==r['source_sha256']
    absolute_end=mp.mpf(previous['oracles']['end']['value'])
    absolute_begin=mp.mpf(json.loads(load(ROOT/'pooled-reference/oracle-calibrated-2.json')['stdout'])['value'])
    for opt,r in variants.items():
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        for label,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            t=row(trial['stdout'],'WINDOW_NATIVE');query=row(trial['stdout'],'WINDOW_QUERY')
            value=mp.mpf(float(t[4]));error=mp.mpf(float(t[5]));shift=quad(query[3])
            status,used,paid,panels,ranges,depth,uses=map(int,t[6:13])
            if label.startswith('height') or label.endswith('-retry'):
                key='0p2' if label.startswith('height02') else '0p1';truth=mp.mpf(identities[key]['value'])
                assert abs(value-truth)<=error+shift<=mp.mpf(float(2e-15))
                assert status==1 and paid<=20000 and t[-2:]==['T','T'] and ranges==0 and depth<=64 and panels<=256
                observations.append(dict(opt=opt,label=label,value=str(value),allowance=str(error+shift),difference=str(abs(value-truth)),work=paid,source_work=used,panels=panels))
            elif label in ('absolute','full-window'):
                assert abs(value-absolute_end)<=error and paid==6799 and used==6670 and status==1
                assert t[4:]==row(r['runs']['absolute']['stdout'],'WINDOW_NATIVE')[4:]
            elif label=='zero-window':assert value==error==0 and status==1 and used==1 and paid==130
            elif label=='reverse-window':assert value==error==0 and status==0 and used==0 and paid==129
            elif label=='seam-window':assert abs(value-(absolute_end-absolute_begin))<=error and status==1 and paid==5501
            elif label=='work-refusal':assert value==error==0 and status==2 and paid==1001
            elif label=='panel-refusal':assert value==error==0 and status==5 and panels==8
            else:raise AssertionError(label)
        for label in ('height01','height02'):assert r['runs'][label]['stdout']==r['runs'][label+'-cold']['stdout']
        for label in ('work-refusal','panel-refusal'):assert r['runs'][label+'-retry']['stdout']==r['runs']['height01']['stdout']
        p=load(ROOT/'pooled-window-point-preservation'/f'{opt}-result.json');old=old_point['variants'][opt]
        assert p['runs']['phi']['stdout']==old['runs']['phi']['stdout']
        for label in ('cold','late','retry'):assert p[label]['stdout']==old[label]['stdout'] and p[label]['returncode']==0
        for label in ('height01','height02','absolute','full-window','zero-window','reverse-window','seam-window','work-refusal','panel-refusal'):
            assert (Path(r['folder'])/label/'own-component.bin').read_bytes()==Path(r['input']).read_bytes()
    assert all(variants['O0']['runs'][label]['stdout']==variants['O2']['runs'][label]['stdout'] for label in variants['O0']['runs'])
    imports=RAW/'imports';imports.mkdir(exist_ok=True)
    for name in ('audit_science03_pooled_reference.py','audit_science03_pooled_stock_native.py','run_science03.py','run_science03_cold_material.py','run_science03_pooled_geometry_integral.py'):
        p=REPO/'tests/macro_complete01'/name;(imports/name).write_bytes(p.read_bytes())
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_NATIVE_POSITIVE_REFERENCE_WINDOW_AND_EXACT_FULL_PREFIX_POINT_PRESERVATION_PASS_O0_O2',
        variants=variants,observations=observations,independent_identities=identities,
        incumbent_point_preservation={o:load(ROOT/'pooled-window-point-preservation'/f'{o}-result.json') for o in variants},
        selected_source_work=[5136,5264],selected_total_work=[5279,5407],seam_window_work=5501,
        chronology_birth_and_S0_preserved=True,actual_original_binary64_heights=True,
        full_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,current198_runtime_integration=False,
        production_dispatch_changed=False,native_state_layout_changed=False,original_periods_launched=0,
        scope='Same prescribed two-cell history; independent positive clipped production versus absolute reference differences, zero/reverse and original-time-seam windows. Conditional real128 spatial enclosure; no formal IEEE or full flux claim.',
        original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
