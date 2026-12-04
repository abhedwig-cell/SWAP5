"""Selected guarded-series proof, actual counters and independent controls."""
import json,sys
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'current-group-series'
def run():
    mp.mp.dps=75;r=json.loads((RAW/'selected-003.json').read_text());c=json.loads((RAW/'controls-002.json').read_text())
    assert r['status']=='SELECTED_CURRENT_GROUP_SERIES_AND_STABLE_TINY_WINDOW_PASS'
    assert r['component_sha256']==sha(Path(__file__).with_name('science03_current_group_series.py'))
    assert r['context_sha256']==sha(Path(__file__).with_name('science03_hyperbolic_window_context.py'))
    assert c['component_sha256']==r['component_sha256'] and c['input_sha256']==r['input_sha256']
    assert r['preparation_work']==5592 and len(r['cases'])==33 and r['work']==16486 and r['seconds']<20
    assert r['fresh_oracle_work']==5036 and r['cases'][-1]['total_work']+5036==r['work']
    assert 8+1+(1+8+1+2+3*39+2*40+3*861)+(1+8+2+3*39+2*40+3*861)==5592
    for p in r['proof']:
        a,cc,g,rho,Lq,norm=map(mp.mpf,(p[k] for k in ('a','c','g','rho','Lq','norm')))
        assert min(a,cc,g,rho,Lq)>0 and max(a,cc,g)*rho<1 and Lq<rho and norm>1
    previous=r['preparation_work']
    for t in r['cases']:
        delta,v,e=map(mp.mpf,(t[k] for k in ('delta','value','allowance')))
        assert 0<=delta<=1 and 0<=e<=mp.mpf(float(2e-15))
        expected_work=1 if t['label']=='zero' else 182
        assert t['query_work']==expected_work and t['total_work']==previous+1+expected_work;previous=t['total_work']
        if 'truth' in t:assert abs(v-mp.mpf(t['truth']))<=e+mp.mpf(t['truth_error'])+mp.mpf('1e-30')
    tiny=next(t for t in r['cases'] if t['label']=='tiny-literal-root')
    assert tiny['rounded_birth_equals_query'] and 0<mp.mpf(tiny['allowance'])<mp.mpf(tiny['value'])
    assert abs(mp.mpf(r['cases'][-1]['value'])-mp.mpf(r['fresh_entry_oracle']['value']))<=mp.mpf(r['cases'][-1]['allowance'])+mp.mpf(r['fresh_entry_oracle']['estimated_error'])
    controls={t['label']:t for t in c['controls']}
    for label,cap in (('last-coefficient',5591),('last-query-piece',5774)):
        t=controls[label];assert t['work']==cap+1 and t['cap']==cap and t['no_value_returned'] and t['failed_context_refused']
    assert controls['direct']['value']==controls['fresh-recovery']['value']==r['cases'][0]['value']
    assert controls['direct']['allowance']==controls['fresh-recovery']['allowance']==r['cases'][0]['allowance']
    t=controls['independent-binomial-beta-coefficients'];assert t['work']==6672 and len(t['checks'])==18
    assert all(mp.mpf(v['difference'])<=mp.mpf(v['allowance']) for v in t['checks'])
    t=controls['independent-root-age-production-limit'];assert t['work']==7465
    assert mp.mpf(t['difference'])<=mp.mpf(t['series_tiny_allowance'])/mp.mpf('1e-400')+mp.mpf(t['production_quadrature_estimate'])
    assert all(t['seconds']<20 and t['work']<=20001 for t in c['controls'])
    result=dict(status='SELECTED_CURRENT_GROUP_SERIES_ANALYTIC_TAIL_AND_REAL_REFUSAL_RECOVERY_PASS',selected=r,controls=c,
        literal_source_input_sha256=r['input_sha256'],coefficient_order=40,coefficient_preparation_work=5592,selected_windows=33,
        total_selected_plus_fresh_oracle_work=16486,standalone_tiny_limit_control_work=7465,
        arithmetic='Conditional guarded mpmath75decimal/analytic Cauchy tail and ideal Gauss14 remainder, not formal IEEE proof.',
        scope='Original source-derived prescribed two-cell history, node1 common reference, both domains, current growing group only. Original uncorrected birth S0 and uniform old birth0 retained. Direct current-production oracle confirms positive tiny window. Native O0/O2 values are inherited observations to compare against, not an implementation of this new series.',
        native_implementation=False,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,source_amount_qualified=False,
        current198_runtime_integration=False,native_state_layout_changed=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
