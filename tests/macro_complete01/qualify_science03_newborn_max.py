"""One-budget max-potential composition with old-wall history certificate."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'newborn-max'
def load(name):return json.loads((RAW/name).read_text())
def run():
    mp.mp.dps=75;r=load('max-006.json');late=load('max-007.json');retry=load('max-008.json');oracle=load('oracle-002.json');negative=load('nonlocal-001.json');oldcheck=load('old-bound-001.json')
    assert r['status']==retry['status']=='SELECTED_NODE1_COMPLETE_K100_POTENTIAL_FLUX_ENCLOSURE_PASS'
    assert r['source_sha256']==sha(Path(__file__).with_name('derive_science03_newborn_max.py'))
    for name,digest in r['source_dependencies'].items():assert sha(Path(__file__).with_name(name))==digest
    for key in ('domain_values','domain_allowances','allowance','regions','observations','charts','panels','attempts','max_excess_bounds','old_max_proof','old_counter_upper','old_history_proof','work','cap'):assert r[key]==retry[key],key
    assert r['work']==16988 and r['cap']==20000 and r['preparation_work']==2516 and r['partition_work']==10890
    assert r['old_branch_work']==40 and len(r['regions'])==76 and r['partition_attempts']==150 and len(r['observations'])==77
    assert r['partition_work']==2516+12+20+8+5*150+sum(t['fresh_work'] for t in r['observations'])
    assert late['status']=='REFUSED' and late['reason']=='work limit' and late['work']==16988 and late['cap']==16987
    assert 'domain_values' not in late and 'allowance' not in late and 'selected_node1_complete_K100_potential_flux_qualified' not in late
    observations={mp.mpf(t['root']):t for t in r['observations']}
    for d in (1,2):
        regions=sorted((t for t in r['regions'] if t['domain']==d),key=lambda t:mp.mpf(t['left']))
        assert mp.mpf(regions[0]['left'])==0
        assert all(a['right']==b['left'] for a,b in zip(regions,regions[1:]))
        for p in regions:
            a,b=mp.mpf(p['left']),mp.mpf(p['right']);assert a in observations and b in observations and p['depth']<=64
            if p['kind']=='phi':assert mp.mpf(p['phi_lower'])>mp.mpf(p['darcy_upper'])
            elif p['kind']=='darcy':assert mp.mpf(p['darcy_lower'])>mp.mpf(p['phi_upper'])
            else:assert p['kind']=='unresolved' and mp.mpf(p['max_excess_bound'])>0
        excess=sum(mp.mpf(t['max_excess_bound']) for t in regions if t['kind']=='unresolved')
        assert abs(excess-mp.mpf(r['max_excess_bounds'][d-1]))<mp.mpf('1e-70')
    assert sum(map(mp.mpf,r['max_excess_bounds']))<=mp.mpf('1e-17')
    assert len(r['charts'])==2 and r['charts'][1]['active']==[0] and r['charts'][1]['reference_active']==[0,1]
    for ci in range(2):
        panels=sorted((p for p in r['panels'] if p['chart']==ci),key=lambda p:mp.mpf(p['left']))
        assert panels[0]['left']=='0.0' and panels[-1]['right']=='1.0' and all(a['right']==b['left'] for a,b in zip(panels,panels[1:]))
        assert all(p['method']=='analytic_gauss' for p in panels)
        for p in panels:
            proof=p['proof'];assert {t['domain'] for t in proof['birth_proofs']}=={1,2}
            assert all(t['mode']=='regular' and max(mp.mpf(t['a_modulus']),mp.mpf(t['c_modulus']))*mp.mpf(t['birth_span_modulus'])<1 for t in proof['birth_proofs'])
            assert mp.mpf(proof['gap_centre'])>mp.mpf(proof['gap_radius']) and mp.mpf(proof['birth_centre'])>mp.mpf(proof['birth_radius'])
    assert sum(map(mp.mpf,r['domain_allowances']))==mp.mpf(r['allowance'])<mp.mpf('2e-15')
    for d in range(2):
        value=mp.mpf(r['darcy_values'][d])+sum(mp.mpf(t['domain_values'][d]) for t in r['panels'])
        error=mp.mpf(r['darcy_errors'][d])+mp.mpf(r['max_excess_bounds'][d])+sum(mp.mpf(t['domain_errors'][d]) for t in r['panels'])
        assert abs(value-mp.mpf(r['newborn_values'][d]))<mp.mpf('1e-70')
        assert abs(error-mp.mpf(r['newborn_allowances'][d]))<mp.mpf('1e-70')
    assert r['stored_common_reference']==0 and not r['exact_current_reference_published']
    for h in r['old_history_proof']:
        v=[[mp.mpf(x) for x in p] for p in h['endpoints']]
        assert v[0][0]==v[0][1]==v[1][0]==v[2][1]==v[3][0]
        assert v[1][1]==v[2][0]==v[3][1] and mp.mpf(h['maximum_support'])<=1
    for old in r['old_max_proof']:
        assert mp.mpf(old['phi_upper'])<mp.mpf(old['darcy_lower'])
        d=old['domain']-1;assert abs(mp.mpf(r['domain_values'][d])-mp.mpf(r['newborn_values'][d])-mp.mpf(old['value']))<mp.mpf('1e-70')
    assert oracle['status']=='INDEPENDENT_HYPERBOLIC_GAUSS28_HEIGHT_DARCY_CROSSCHECK_PASS' and oracle['work']==16964 and len(oracle['points'])==112
    assert not oracle['fresh_full_source_budget_qualified'] and len(oracle['imported_proof_roles'])==3
    for d in range(2):assert abs(mp.mpf(oracle['values'][d])-mp.mpf(r['domain_values'][d]))<=mp.mpf(oracle['allowances'][d])+mp.mpf(r['domain_allowances'][d])
    assert negative['status']=='DARCY_WINNER_REFERENCE_PRODUCTION_OMISSION_REJECTED' and mp.mpf(negative['difference'])>mp.mpf('1e-3')
    assert mp.mpf(oldcheck['value'])+mp.mpf(oldcheck['estimated_error'])<mp.mpf(r['old_counter_upper'])
    assert not oldcheck['used_for_source_preparation'] and not oldcheck['reference_published']
    assert all(t['seconds']<20 for t in (r,late,retry,oracle,negative,oldcheck))
    result=dict(status='SELECTED_NODE1_COMPLETE_K100_POTENTIAL_FLUX_CONDITIONAL_ENCLOSURE_PASS',selected=r,late=late,recovery=retry,independent_oracle=oracle,nonlocal_negative_control=negative,history_verification_estimate=oldcheck,
        domain_values=r['domain_values'],domain_allowances=r['domain_allowances'],combined_allowance=r['allowance'],work=16988,
        selected_node1_complete_K100_potential_flux_qualified=True,exact_current_reference_published=False,
        scope='Original prescribed two-cell history, selected node1 both domains, controlledK100. All current wet wall covered: newborn max partition and bounded phi/analyticDarcy plus old-wall Darcy dominance from a paid conservative episode-history certificate. Potential flux only, not water amount/stock admission or reference commit.',
        arithmetic='Conditional guarded high-precision analytic/ideal-Gauss proof, not formal IEEE proof.',
        full_physical_source_qualified=False,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,source_amount_qualified=False,water_inventory_qualified=False,
        native_implementation=False,current198_runtime_integration=False,native_state_layout_changed=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print(result['work'],result['combined_allowance'])
if __name__=='__main__':run()
