"""Actual native curve feedback, unchanged source partition and one real cap."""
import json,math
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'native-curve-packet'

def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;variants={};baseline=load(PREVIOUS.parent/'native-prefix-packet/O0/combined-004.json')
    numeric=('domain_values','domain_allowances','allowance','prepared_current_reference','prepared_current_reference_allowance','current_reference_centre',
        'current_window_value','current_window_allowance','regions','charts','panels','attempts','work')
    for opt in ('O0','O2'):
        paths=sorted((RAW/opt).glob('combined-*.json'))[-3:];good,late,retry=map(load,paths)
        assert good['status']==retry['status']=='SELECTED_NODE1_POTENTIAL_AND_ACCURATE_REFERENCE_PREPARED_PASS'
        assert good['work']==retry['work']==16533 and good['cap']==20000
        for key in numeric:assert good[key]==retry[key],key
        assert late['status']=='REFUSED' and late['reason']=='work limit' and late['work']==16533 and late['cap']==16532
        assert 'prepared_current_reference' not in late and 'domain_values' not in late
        assert good['real_reference_curve_computed_in_native'] and good['python_coefficient_generation_omitted']
        for r in (good,late,retry):
            assert r['seconds']<20
            native=r['native_curve_sessions'];assert len(native)==1;native=native[0]
            assert native['creation']['work']==2876 and native['creation']['orders']==[34,28]
            assert native['native_work']==sum(q['work'] for q in native['trace']) and native['whole_work']==r['work']
            assert all(q['status']==1 for q in native['trace'])
            for key in ('native_curve_wrapper','native_curve_session_source'):
                assert sha(r[key]['source'])==r[key]['source_sha256']
            assert sha(r['native_curve_bridge']['record'])==r['native_curve_bridge']['record_sha256']
        for d in range(2):
            difference=abs(mp.mpf(good['domain_values'][d])-mp.mpf(baseline['domain_values'][d]))
            assert difference<=mp.mpf(good['domain_allowances'][d])+mp.mpf(baseline['domain_allowances'][d])
        # Identical actual max partition/support, not just close final flux.
        keys=('domain','left','right','depth','kind')
        assert [[p[k] for k in keys] for p in good['regions']]==[[p[k] for k in keys] for p in baseline['regions']]
        assert good['chosen_phi']==baseline['chosen_phi'] and good['charts']==baseline['charts']
        assert good['prepared_current_reference']==baseline['prepared_current_reference']
        prefix=good['prefix_reference'];actual=mp.mpf(good['current_reference_centre']);word=mp.mpf(good['prepared_current_reference'])
        minimum=mp.mpf(prefix['allowance'])+mp.mpf(good['current_window_allowance'])+abs(word-actual)
        guarded=minimum+mp.mpf('1e-35')*(1+abs(actual));allowance=mp.mpf(good['prepared_current_reference_allowance'])
        assert mp.mpf(math.nextafter(float(allowance),-math.inf))<guarded<=allowance<=mp.mpf('2e-15')
        variants[opt]=dict(paths=list(map(str,paths)),direct=good,refusal=late,recovery=retry)
    for key in numeric:assert variants['O0']['direct'][key]==variants['O2']['direct'][key],key
    result=dict(status='ACTUAL_NATIVE_CURVE_SOURCE_FEEDBACK_ONE_BUDGET_PASS_O0_O2',variants=variants,work=16533,limit=20000,refused_limit=16532,
        baseline_work=18385,saved_visits=1852,native_curve_preparation_work=2876,native_orders=[34,28],
        scope='Original selected node1 complete K100 potential and accurate current reference, unchanged max partition/support and physical formula. All actual real curve preparation/queries are native, charged once in the same source owner; original high-precision support/contour/partition/integration remains. Native prefix also fresh/paid. Real final-write refusal and fresh exact recovery; no partial source/reference packet. Not a complete native flux or stock-admitted amount.',
        native_curve_feedback_qualified=True,complete_native_potential=False,native_reference_published=False,whole_coupled_source_qualified=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['work'])
if __name__=='__main__':run()
