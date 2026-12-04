"""Audit selected whole newborn-wall source enclosures and preserved censors."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'smooth-outer'
def load(name):return json.loads((RAW/name).read_text())
def run():
    mp.mp.dps=75;r=load('outer-009.json');retry=load('outer-011.json');late=load('outer-010.json');contours=load('contours-002.json');rec=load('recurrence-002.json')
    assert r['status']==retry['status']=='SELECTED_NEWBORN_SORPTIVITY_OUTER_ENCLOSURE_PASS'
    assert r['source_sha256']==sha(Path(__file__).with_name('derive_science03_smooth_outer.py'))
    assert r['polynomial_sha256']==sha(Path(__file__).with_name('science03_current_group_polynomial.py'))
    assert r['recurrence_sha256']==sha(Path(__file__).with_name('science03_current_group_recurrence.py'))
    for key in ('value','allowance','domain_values','domain_allowances','attempts','panels','K1_global_dominance','work','cap'):assert r[key]==retry[key],key
    assert contours['input_sha256']==rec['input_sha256']==r['input_sha256']
    assert contours['record_sha256']==rec['record_sha256']==r['record_sha256']
    assert contours['base_sha256']==rec['base_sha256']==sha(Path(__file__).with_name('science03_current_group_series.py'))
    assert r['work']==18019 and r['preparation_work']==2516 and r['cap']==20000
    assert r['work']==r['preparation_work']+44+sum(t['work'] for t in r['attempts'])
    assert all(t['seconds']<20 for t in (r,retry,late,contours,rec))
    assert len(r['panels'])==12 and len(r['attempts'])==22
    for chart in (0,1):
        panels=sorted((p for p in r['panels'] if p['chart']==chart),key=lambda p:mp.mpf(p['left']))
        assert panels[0]['left']=='0.0' and panels[-1]['right']=='1.0'
        assert all(a['right']==b['left'] for a,b in zip(panels,panels[1:]))
    for p in r['panels']:
        assert p['method']=='analytic_gauss' and p['depth']<=64
        proof=p['proof'];assert mp.mpf(proof['gap_centre'])>mp.mpf(proof['gap_radius'])>=0
        assert mp.mpf(proof['birth_centre'])>mp.mpf(proof['birth_radius'])
        assert mp.mpf(proof['Gamma_centre'])>mp.mpf(proof['Gamma_radius'])
        assert mp.mpf(proof['real_window_lower'])<=mp.mpf(proof['real_window_upper'])
        for b in proof['birth_proofs']:
            assert b['mode'] in ('regular','endpoint')
            assert max(mp.mpf(b['a_modulus']),mp.mpf(b['c_modulus']))*mp.mpf(b['birth_span_modulus'])<1
        width=mp.mpf(p['right'])-mp.mpf(p['left']);norm=mp.mpf(proof['modulus'])
        expected=4*width*norm*mp.mpf(4)**(-28)/(1-mp.mpf('.25'))
        assert abs(mp.mpf(p['outer_error'])-expected)<mp.mpf('1e-70')
        assert mp.mpf(p['error'])>=mp.mpf(p['outer_error'])+mp.mpf(p['inner_error'])
        assert abs(sum(map(mp.mpf,p['domain_values']))-mp.mpf(p['value']))<mp.mpf('1e-70')
        assert all(mp.mpf(e)>=0 for e in p['domain_errors'])
    for d in range(2):
        assert abs(sum(mp.mpf(p['domain_values'][d]) for p in r['panels'])-mp.mpf(r['domain_values'][d]))<mp.mpf('1e-70')
        assert abs(sum(mp.mpf(p['domain_errors'][d]) for p in r['panels'])-mp.mpf(r['domain_allowances'][d]))<mp.mpf('1e-70')
    certified=sum(map(mp.mpf,r['domain_allowances']));assert certified<mp.mpf('2e-15')
    assert all(mp.mpf(t['phi_unscaled_lower'])>mp.mpf(t['darcy_unscaled_upper']) for t in r['K1_global_dominance'])
    assert r['selected_newborn_K1_flux_qualified'] and not r['full_physical_source_qualified']
    assert late['status']=='REFUSED' and late['reason']=='work limit' and late['work']==18019 and late['cap']==18018
    assert 'value' not in late and 'domain_values' not in late and 'selected_newborn_K1_flux_qualified' not in late
    for i in (1,2,3):
        n=load(f'outer-{i:03d}.json');assert n['status']=='REFUSED' and n['reason']=='work limit' and n['work']==20001
        assert 'value' not in n and n['seconds']<20
    assert contours['status']=='ALL48_SELECTED_COMPLEX_BOUNDARY_IMPLEMENTATION_CONTROLS_PASS' and len(contours['samples'])==48 and contours['work']==7197
    for t in contours['samples']:
        assert mp.mpf(t['gap_distance'])<=mp.mpf(t['gap_radius'])+mp.mpf('1e-30')
        assert all(mp.mpf(v['absolute_value'])<=mp.mpf(v['norm_bound'])+mp.mpf(v['numeric_enclosure_error']) for v in t['values'])
    assert rec['recurrence_preparation']==2516 and rec['combined_work']==11035 and len(rec['coefficient_checks'])==82 and len(rec['windows'])==33
    assert all(mp.mpf(t['difference'])<=mp.mpf(t['allowance']) for t in rec['coefficient_checks'])
    # The original convolution route remains exactly equal after factoring its
    # unchanged coefficient builder into a virtual arithmetic helper method.
    old=json.loads((PREVIOUS.parent/'current-group-series/selected-003.json').read_text());now=json.loads((PREVIOUS.parent/'current-group-series/selected-004.json').read_text())
    for key in ('cases','proof','work','preparation_work','fresh_entry_oracle','fresh_entry_difference'):assert old[key]==now[key]
    prior=json.loads((PREVIOUS.parent/'outer-profile-discriminator/oracle-003.json').read_text())
    differences=[]
    for d in range(2):
        prior_new=mp.mpf(prior['totals']['phi'][d])-mp.mpf(prior['old'].get(str(d+1),{}).get('phi_integral','0'))
        difference=abs(prior_new-mp.mpf(r['domain_values'][d]));assert difference<=mp.mpf(r['domain_allowances'][d]);differences.append(str(difference))
    source_identity={}
    for opt in ('O0','O2'):
        build=json.loads((PREVIOUS.parent/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text())
        for e in build['objects']:assert sha(REPO/e['source'])==e['source_sha256']
        source_identity[opt]=dict(original198_source_hashes_exact=True)
    result=dict(status='SELECTED_NODE1_BOTH_NEWBORN_WALLS_CONDITIONAL_K1_FULL_FLUX_ENCLOSURE_PASS',selected=r,late=late,recovery=retry,
        coefficient_controls=rec,contour_controls=contours,incumbent_source_identity=source_identity,
        domain_values=r['domain_values'],domain_allowances=r['domain_allowances'],certified_sum_allowance=str(certified),work=18019,
        prior_different_coordinate_estimate_differences=differences,
        comparison_scope='Prior beta4/Gauss28 numerical estimates lie inside the new enclosures; they remain estimates, not an oracle furnishing this analytic remainder.',
        scope='Original prescribed two-cell history; node1, both CURRENT NEWBORN supports only; controlled K1 hydraulic view. Whole-wall max dominance is proved. Old physical wall flux, full two-cell coupled source, source amounts and balances excluded.',
        arithmetic='Conditional guarded mpmath75decimal/analytic-disc/Abel/Gauss contract. Not formal IEEE proof or native implementation.',
        selected_newborn_K1_flux_qualified=True,complete_flux_quadrature_qualified=False,full_physical_source_qualified=False,whole_coupled_source_qualified=False,
        source_amount_qualified=False,water_inventory_qualified=False,native_implementation=False,current198_runtime_integration=False,
        native_state_layout_changed=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('certified domain sum allowance',certified)
if __name__=='__main__':run()
