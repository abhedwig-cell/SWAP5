"""Independent exact-coordinate hyperbolic window enclosure observations."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-hyperbolic'
def run():
    mp.mp.dps=75;observations={}
    for key in ('profile','p1','p2'):
        r=json.loads(sorted(RAW.glob(key+'-*.json'))[-1].read_text());assert r['status']=='SELECTED_HYPERBOLIC_BEFORE_WINDOW_ENCLOSURE_PASS'
        assert r['combined_work']==r['work']+r['oracle_work']<=20000 and r['seconds']<20
        assert r['panels']<=256 and r['maximum_depth']<=64 and r['range_panels']==0
        assert mp.mpf(r['independent_window_error'])<=mp.mpf(r['allowance'])<=mp.mpf(float(2e-15))
        assert sha(RAW/('source-'+r['script_sha256']+'.py'))==r['script_sha256']==sha(REPO/'tests/macro_complete01/derive_science03_pooled_hyperbolic.py')
        assert all(x['prefix_endpoint_old_birth_proved'] for x in r['eligibility']);observations[key]=r
    result=dict(status='SELECTED_INDEPENDENT_HYPERBOLIC_BEFORE_WINDOW_ENCLOSURE_PASS',observations=observations,
        candidate_work=[observations[k]['work'] for k in ('profile','p1','p2')],native_performance_qualified=False,
        native_implementation=False,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
