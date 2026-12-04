"""Preserve a failed coordinate-only bound and the exact missing age factors."""
import json,shutil
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-transform-contract'
def load(p):return json.loads(Path(p).read_text())
def run():
    observations=[]
    for kind in ('end','birth'):
        records=sorted(RAW.glob(kind+'-*.json'));assert records
        for p in records:
            r=load(p);assert r['status']=='REFUSED' and r['reason']=='panel limit' and r['panels']==256
            assert r['work']<=20000 and r['seconds']<20 and not r['native_cost_qualified'] and 'value' not in r
            source=RAW/('source-'+r['script_sha256']+'.py');assert sha(source)==r['script_sha256']
            observations.append(dict(path=str(p),sha256=sha(p),result=r))
    factors=load(RAW/'root-factors.json');assert len(factors['cases'])==16 and factors['work']<=20000 and factors['seconds']<20
    assert factors['script_sha256']==sha(REPO/'tests/macro_complete01/derive_science03_pooled_root_factors.py')
    assert all(c['exact_rational_factor'] and c['side']=='hi' and c['multiplicity']==1 and
        c['factored_disc_supported'] and not c['unfactored_disc_supported'] for c in factors['cases'])
    imports=RAW/'imports';imports.mkdir(exist_ok=True)
    for name in ('derive_science03_pooled_outer_enclosure.py','audit_science03_pooled_reference.py','audit_science03_pooled_stock_native.py',
        'run_science03.py','run_science03_cold_material.py'):
        p=REPO/'tests/macro_complete01'/name;(imports/name).write_bytes(p.read_bytes())
    native=ROOT/'pooled-reference/O0-result.json';(RAW/'original-reference-owner.json').write_bytes(native.read_bytes())
    publication=ROOT/'pooled-reference-publication/O0-result.json';(RAW/'publication-owner.json').write_bytes(publication.read_bytes())
    p=Path(load(publication)['input']);assert sha(p)==factors['input_sha256'];(RAW/'selected-input.bin').write_bytes(p.read_bytes())
    result=dict(status='COORDINATE_ONLY_ENCLOSURE_REFUSED_EXACT_ENDPOINT_AGE_FACTOR_CONTRACT_IDENTIFIED',
        source_base='37e58cc374',coordinate_only_observations=observations,exact_factor_controls=factors,
        mpmath_version=mp.__version__,input_sha256=sha(p),
        diagnosis='A real-centred disc for the independently evaluated square-root age loses the exact transformed endpoint factor. All16same-input age cases refuse that unfactored disc but support the explicitly factored analytic continuation. Complete factored-integral/native proof remains pending.',
        admitted_scope='Exact Fraction divisibility at selected native binary64 inputs and conditional complex-disc controls. Samples check algebra/enclosures, not the proof. Only simple upper endpoint factors are observed.',
        not_admitted='Coordinate-only transformed quadrature does not meet the unchanged256panel gate. No full reference/flux/candidate acceptance, native speed/cost or root-existence conclusion follows.',
        native_factor_implementation=False,complete_factored_spatial_enclosure_qualified=False,production_changed=False,
        original_model_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
