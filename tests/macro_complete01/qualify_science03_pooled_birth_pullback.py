"""Selected independent birth-time chart contract, not native admission."""
import json
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-birth-pullback'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=75;observations=[]
    for key in ('0p1','0p2'):
        records=sorted(RAW.glob('height-'+key+'-*.json'));assert records
        for path in records:
            r=load(path);assert r['status']=='SELECTED_POSITIVE_BIRTH_TIME_ROOT_AGE_PULLBACK_ENCLOSURE_PASS'
            assert r['work']<=20000 and r['seconds']<20 and r['panels']<=256 and r['maximum_depth']<=64
            assert r['range_panels']==0 and mp.mpf(r['independent_window_error'])<=mp.mpf(r['allowance'])<=mp.mpf(float(2e-15))
            assert not r['old_history_averaged'] and not r['native_implementation']
            assert sha(RAW/('source-'+r['script_sha256']+'.py'))==r['script_sha256']
            assert all(F(e['kappa'])>0 and F(e['old_width'])>=0 and e['prefix_endpoint_old_birth_proved'] for e in r['eligibility'])
            observations.append(dict(path=str(path),sha256=sha(path),result=r))
        assert records and load(records[-1])['script_sha256']==sha(REPO/'tests/macro_complete01/derive_science03_pooled_birth_pullback.py')
        assert F(load(records[-1])['eligibility'][1]['entry'])==F('43234556422756759/11529215046068469')
    imports=RAW/'imports';imports.mkdir(exist_ok=True)
    for name in ('derive_science03_pooled_outer_enclosure.py','audit_science03_pooled_reference.py','audit_science03_pooled_stock_native.py',
        'run_science03.py','run_science03_cold_material.py'):
        p=REPO/'tests/macro_complete01'/name;(imports/name).write_bytes(p.read_bytes())
    owner=ROOT/'pooled-reference-publication/O0-result.json';input=Path(load(owner)['input'])
    assert sha(input)==observations[-1]['result']['input_sha256'];(RAW/'selected-input.bin').write_bytes(input.read_bytes())
    record=ROOT/'pooled-reference/O0-result.json';(RAW/'original-reference-owner.json').write_bytes(record.read_bytes())
    result=dict(status='SELECTED_INDEPENDENT_POSITIVE_BIRTH_TIME_ROOT_AGE_ENCLOSURE_CONTRACT_PASS',observations=observations,
        final_source_sha256=sha(REPO/'tests/macro_complete01/derive_science03_pooled_birth_pullback.py'),
        scope='Original selected last raw group and proved uniform old support; exact rational nonlocal coefficients and entry/exit identities, conditional high-precision discs/ideal positive Gauss14 bounds. No native arithmetic/work or general-history claim.',
        selected_work=[144,162],selected_panels=[7,8],maximum_depth=2,native_implementation=False,
        full_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
