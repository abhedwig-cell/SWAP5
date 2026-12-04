"""Fresh prefix and accurate current reference remain inside one source cap."""
import json,math
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'prefix-reversal';COMBINED=PREVIOUS.parent/'potential-reference'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;p=load(RAW/'prefix-004.json');c=load(RAW/'controls-001.json');r=load(COMBINED/'combined-005.json');late=load(COMBINED/'combined-006.json');retry=load(COMBINED/'combined-007.json')
    assert p['status']=='PREFIX_REVERSAL_AND_FRESH_ORIGINAL_ORACLE_PASS' and p['prefix']['work']==1016 and p['work']==7348
    assert p['component_sha256']==c['component_sha256']==sha(Path(__file__).with_name('science03_prefix_reversal.py'))
    prefix=r['prefix_reference'];assert prefix['matched_source_endpoints']==16 and prefix['exact_original_reversal_checks']==16
    assert prefix['kernel_order']==12 and len(prefix['kernel_coefficients'])==13 and len(prefix['panels'])==2
    assert prefix['zero_duration_kernel_centre']==prefix['zero_duration_kernel_radius']=='0.0'
    assert mp.mpf(prefix['allowance'])<mp.mpf('2e-15') and prefix['work']==1016
    assert mp.mpf(p['difference'])<=mp.mpf(prefix['allowance'])+mp.mpf(p['oracle']['estimated_error'])
    for t in prefix['panels']:
        width=mp.mpf(t['right'])-mp.mpf(t['left']);expected=4*width*mp.mpf(t['modulus'])*mp.mpf(4)**(-28)/(1-mp.mpf('.25'))
        assert abs(mp.mpf(t['outer_error'])-expected)<mp.mpf('1e-70')
        assert mp.mpf(t['allowance'])>=mp.mpf(t['outer_error'])+mp.mpf(t['inner_error'])
    assert c['status']=='EXACT_REVERSAL_BIRTH_S0_AND_ZERO_DURATION_CONTROLS_PASS' and c['combined_control_work']==6124
    assert c['identity_negative_rejection']=='original geometry not reversed'
    assert sha(RAW/'identity-negative-input.bin')==c['identity_negative_sha256']!=c['input_sha256']
    assert 0<mp.mpf(c['tiny_kernel_error'])<mp.mpf(c['tiny_kernel']) and mp.mpf(c['sorptivity_difference'])>mp.mpf('1e-3')
    assert r['status']==retry['status']=='SELECTED_NODE1_POTENTIAL_AND_ACCURATE_REFERENCE_PREPARED_PASS'
    assert r['source_sha256']==sha(Path(__file__).with_name('derive_science03_potential_reference.py'))
    for name,digest in r['source_dependencies'].items():assert sha(Path(__file__).with_name(name))==digest
    for key in ('domain_values','domain_allowances','allowance','prepared_current_reference','prepared_current_reference_allowance','prefix_reference','current_window_value','current_window_allowance','regions','charts','panels','attempts','work'):assert r[key]==retry[key],key
    assert r['work']==18010 and r['cap']==20000 and r['old_branch_work']==40
    baseline=load(PREVIOUS.parent/'newborn-max/max-006.json')
    assert r['work']==baseline['work']+prefix['work']+6
    for key in ('domain_values','domain_allowances','allowance','regions','charts','panels','attempts'):assert r[key]==baseline[key]
    actual=mp.mpf(prefix['value'])+mp.mpf(r['current_window_value']);word=mp.mpf(r['prepared_current_reference'])
    minimum=mp.mpf(prefix['allowance'])+mp.mpf(r['current_window_allowance'])+abs(word-actual)
    allowance=mp.mpf(r['prepared_current_reference_allowance']);assert allowance>=minimum and allowance<=mp.mpf(float(2e-15))
    # The next smaller real64 word must be below the exact computed ceiling.
    guarded=minimum+mp.mpf('1e-35')*(1+abs(actual))
    assert mp.mpf(math.nextafter(r['prepared_current_reference_allowance'],-math.inf))<guarded<=allowance
    oracle=load(PREVIOUS.parent/'newborn-max/old-bound-001.json')
    assert abs(word-mp.mpf(oracle['value']))<=allowance+mp.mpf(oracle['estimated_error'])
    assert r['selected_node1_accurate_reference_prepared'] and not r['exact_current_reference_published']
    assert late['status']=='REFUSED' and late['reason']=='work limit' and late['work']==18010 and late['cap']==18009
    assert 'prepared_current_reference' not in late and 'domain_values' not in late
    assert all(t['seconds']<20 for t in (p,c,r,late,retry))
    for n in (1,2):assert load(RAW/f'prefix-{n:03d}.json')['status']=='REFUSED'
    result=dict(status='SELECTED_NODE1_POTENTIAL_AND_ACCURATE_REFERENCE_ONE_BUDGET_PASS',prefix=p,controls=c,selected=r,late=late,recovery=retry,
        reference_word=r['prepared_current_reference'],reference_allowance=r['prepared_current_reference_allowance'],work=18010,prefix_work=1016,
        selected_node1_potential_and_accurate_reference_prepared=True,exact_current_reference_published=False,
        scope='Original prescribed two-cell history; selected node1 only. Current potential flux and actual dimensionless current reference share the paid immutable source owner. No native state word is changed; all-node publication, water amounts and coupled balances remain open.',
        arithmetic='Conditional guarded high-precision analytic/ideal-Gauss proof, not formal IEEE proof.',
        native_implementation=False,whole_coupled_source_qualified=False,source_amount_qualified=False,water_inventory_qualified=False,current198_runtime_integration=False,
        native_state_layout_changed=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['work'],result['reference_allowance'])
if __name__=='__main__':run()
