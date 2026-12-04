"""Selected native birth/root-age chart; compare preserved independent truth."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha,RECORD
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_enclosure import actual
from run_science03_pooled_geometry_integral import quad
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-native-birth-window'
def load(p):return json.loads(Path(p).read_text())
def row(t,key):return next(l.split() for l in t.splitlines() if l.startswith(key+' '))
def run():
    mp.mp.dps=75
    previous=json.loads(actual('SCIENCE03_POOLED_REFERENCE_WINDOW_EVIDENCE.zip','qualification.json'))
    independent=json.loads(actual('SCIENCE03_POOLED_BIRTH_PULLBACK_EVIDENCE.zip','qualification.json'))
    variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')};observations=[]
    for opt,r in variants.items():
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source'])
            assert sha(e['object'])==e['object_sha256'] and e['compile']['returncode']==0
        for label,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            t=row(trial['stdout'],'WINDOW_NATIVE');query=row(trial['stdout'],'WINDOW_QUERY')
            value=mp.mpf(float(t[4]));error=mp.mpf(float(t[5]));shift=quad(query[3])
            status,used,paid,panels,ranges,depth,uses=map(int,t[6:13])
            if label.startswith('height') or label.endswith('-retry'):
                second=label.startswith('height02');truth=mp.mpf(previous['independent_identities']['0p2' if second else '0p1']['value'])
                assert abs(value-truth)<=error+shift<=mp.mpf(float(2e-15))
                assert (status,used,paid,panels,ranges,depth)==((1,261,404,8,0,2) if second else (1,229,372,7,0,2))
                assert t[-2:]==['T','T']
                observations.append(dict(opt=opt,label=label,value=str(value),allowance=str(error+shift),difference=str(abs(value-truth)),source_work=used,total_work=paid,panels=panels,seconds=trial['seconds']))
            elif label=='absolute':assert trial['stdout']==previous['variants'][opt]['runs']['absolute']['stdout']
            elif label=='zero-window':assert value==error==0 and (status,used,paid)==(1,1,130)
            elif label=='reverse-window':assert value==error==0 and (status,used,paid)==(0,0,129)
            elif label in ('full-window','seam-window'):assert value==error==0 and (status,used,paid)==(3,0,129)
            elif label=='missing':assert value==error==0 and (status,used,paid)==(3,0,111)
            elif label=='work-refusal':assert value==error==0 and (status,paid)==(2,201)
            elif label=='late-refusal':assert value==error==0 and (status,used,paid)==(2,229,372) and panels==6
            elif label=='panel-refusal':assert value==error==0 and status==5 and panels==4
            else:raise AssertionError(label)
        for label in ('height01','height02'):assert r['runs'][label]['stdout']==r['runs'][label+'-cold']['stdout']
        for label in ('work-refusal','panel-refusal','late-refusal'):assert r['runs'][label+'-retry']['stdout']==r['runs']['height01']['stdout']
        for label,trial in r['generic']['runs'].items():
            key=dict(height01='height01',seam='seam-window',full='full-window')[label]
            assert trial['returncode']==0 and trial['seconds']<20 and trial['stdout']==previous['variants'][opt]['runs'][key]['stdout']
        for p in Path(r['folder']).rglob('own-component.bin'):assert p.read_bytes()==Path(r['input']).read_bytes()
    assert all(variants['O0']['runs'][label]['stdout']==variants['O2']['runs'][label]['stdout'] for label in variants['O0']['runs'])
    # The analytic quadrature constants are unchanged from the existing route.
    source=(REPO/'src/process/macropore/mod_macropore_pooled_reference_birth_window.f90').read_text()
    generic=(REPO/'src/process/macropore/mod_macropore_pooled_reference_factored.f90').read_text()
    def constants(s):return s[s.index('  real(real128),parameter::gx'):s.index('contains\n')]
    assert constants(source)==constants(generic)
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    result=dict(status='SELECTED_NATIVE_POSITIVE_BIRTH_WINDOW_PASS_O0_O2',variants=variants,observations=observations,
        independent_contract=independent['status'],selected_source_work=[229,261],selected_total_work=[372,404],
        selected_panels=[7,8],maximum_depth=2,late_limit=371,late_refusal_work=372,generic_route_exact=True,
        eligibility='Current group only, guarded growing front, end front <=1 proved by paid endpoint column support, entry strictly before b, uniform old support proved by exact original binary64 products at every prior endpoint.',
        old_history_averaged=False,physical_native_words_exact=True,automatic_dispatch=False,
        scope='Prescribed original source-derived two-cell history; conditional real128/libquadmath disc and ideal Gauss enclosure, not formal IEEE proof or solved field trajectory.',
        whole_coupled_source_qualified=False,complete_flux_quadrature_qualified=False,current198_runtime_integration=False,
        native_state_layout_changed=False,production_dispatch_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
