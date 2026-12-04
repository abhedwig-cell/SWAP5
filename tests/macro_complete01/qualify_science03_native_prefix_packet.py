"""One actual source ledger, fresh native prefix and real final refusals."""
import json,math
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'native-prefix-packet'

def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;variants={}
    base=load(PREVIOUS.parent/'potential-reference/combined-010.json')
    for opt in ('O0','O2'):
        records=[load(RAW/opt/f'combined-{i:03d}.json') for i in range(1,5)]
        good,late,native_late,retry=records
        assert good['status']==retry['status']=='SELECTED_NODE1_POTENTIAL_AND_ACCURATE_REFERENCE_PREPARED_PASS'
        assert good['work']==retry['work']==18385 and good['cap']==20000
        numeric=('domain_values','domain_allowances','allowance','prepared_current_reference','prepared_current_reference_allowance','current_reference_centre',
            'current_window_value','current_window_allowance','regions','charts','panels','attempts','work')
        for key in numeric:assert good[key]==retry[key],key
        for key in ('domain_values','domain_allowances','allowance','current_window_value','current_window_allowance','regions','charts','panels','attempts'):
            assert good[key]==base[key],key
        prefix=good['prefix_reference'];assert prefix['native'] and prefix['work']==1391
        native=load(prefix['record']);assert sha(prefix['record'])==prefix['record_sha256']
        assert sha(native['source'])==native['source_sha256']==sha(Path(__file__).with_name('derive_science03_native_prefix_packet.py'))
        assert native['status']==1 and native['work']==1391 and native['original_words_unchanged']
        assert good['work']==base['work']-base['prefix_reference']['work']+1391
        minimum=mp.mpf(prefix['allowance'])+mp.mpf(good['current_window_allowance'])+abs(mp.mpf(good['prepared_current_reference'])-mp.mpf(good['current_reference_centre']))
        guarded=minimum+mp.mpf('1e-35')*(1+abs(mp.mpf(good['current_reference_centre'])))
        allowance=mp.mpf(good['prepared_current_reference_allowance'])
        assert mp.mpf(math.nextafter(float(allowance),-math.inf))<guarded<=allowance<=mp.mpf('2e-15')
        assert late['status']=='REFUSED' and late['reason']=='work limit' and late['cap']==18384 and late['work']==18385
        assert native_late['status']=='REFUSED' and native_late['reason']=='work limit' and native_late['cap']==18378 and native_late['work']==18379
        for refused in (late,native_late):assert 'prepared_current_reference' not in refused and 'domain_values' not in refused
        nref=load(RAW/opt/f'native-{opt}-003/result.json')
        assert nref['status']==2 and nref['work']==1391 and nref['value']==nref['allowance']=='0.0' and nref['query']=='0.0'
        assert all(r['seconds']<20 for r in records)
        variants[opt]=dict(direct=good,final_refusal=late,native_refusal=native_late,recovery=retry)
    for key in numeric:assert variants['O0']['direct'][key]==variants['O2']['direct'][key],key
    result=dict(status='FRESH_NATIVE_PREFIX_SHARED_SOURCE_BUDGET_PASS_O0_O2',variants=variants,work=18385,native_prefix_work=1391,
        scope='Actual fresh native selected node1 prefix, composed with existing high-precision K100 potential/current-window driver under one20000visit proposal ledger. All source/partition outputs unchanged, real native1390cap and aggregate18384cap refusal, fresh exact recovery. This is a hybrid prepared certificate gate; the complete potential/current-window operator is not claimed native.',
        native_selected_prefix_integrated=True,native_reference_published=False,all_node_prefix_qualified=False,
        coupled_amounts_qualified=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['work'])
if __name__=='__main__':run()
