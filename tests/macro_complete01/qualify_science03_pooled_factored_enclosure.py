"""Bind selected conditional full-integral evidence to exact native inputs."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-factored-enclosure'
def load(p):return json.loads(Path(p).read_text())
def run():
    mp.mp.dps=60;observations=[];latest={};refusals=[]
    for kind in ('end','birth'):
        for p in sorted(RAW.glob(kind+'-*.json')):
            r=load(p);assert sha(RAW/('source-'+r['script_sha256']+'.py'))==r['script_sha256']
            assert r['seconds']<20 and r['work']<=20000 and not r['native_cost_qualified']
            if r['status']=='REFUSED':
                assert 'value' not in r and 'allowance' not in r
                if r['reason']=='work limit':assert r['work']==r['work_limit']+1==1001
                else:assert r['reason']=='panel limit' and r['panels']==r['panel_limit']==32
                refusals.append(r)
            else:
                assert r['status']=='SELECTED_FACTORED_TRANSFORMED_ENCLOSURE_PASS'
                assert mp.mpf(r['independent_error'])<=mp.mpf(r['allowance'])<=mp.mpf(float(2e-15))
                assert r['proof_work']+r['verification_work']==r['work'] and r['panels']<=256 and r['maximum_depth']<=64
                assert r['range_panels']==0
                latest[kind]=r
            observations.append(dict(path=str(p),sha256=sha(p),result=r))
    assert len(refusals)==2 and set(latest)=={'end','birth'}
    for r in latest.values():
        assert r['script_sha256']==sha(REPO/'tests/macro_complete01/derive_science03_pooled_factored_enclosure.py')
        assert r['native_input_and_observed_path_exact']
    assert latest['end']['proof_work']==6049 and latest['birth']['proof_work']==11563
    publication=ROOT/'pooled-reference-publication/O0-result.json';input=Path(load(publication)['input'])
    assert all(r['input_sha256']==sha(input) for r in latest.values())
    (RAW/'selected-input.bin').write_bytes(input.read_bytes());(RAW/'publication-owner.json').write_bytes(publication.read_bytes())
    owner=ROOT/'pooled-reference/O0-result.json';(RAW/'original-reference-owner.json').write_bytes(owner.read_bytes())
    imports=RAW/'imports';imports.mkdir(exist_ok=True)
    for name in ('derive_science03_pooled_root_factors.py','derive_science03_pooled_transformed_enclosure.py',
        'derive_science03_pooled_outer_enclosure.py','audit_science03_pooled_reference.py','audit_science03_pooled_stock_native.py',
        'run_science03.py','run_science03_cold_material.py'):
        p=REPO/'tests/macro_complete01'/name;(imports/name).write_bytes(p.read_bytes())
    result=dict(status='SELECTED_COMPLETE_FACTORED_TRANSFORMED_REFERENCE_CONTRACT_PASS',source_base='d917c9f9e2fde96f262e7da703d48429965839df',
        observations=observations,selected_queries=latest,refusal_controls=2,mpmath_version=mp.__version__,
        scope='Original selected source-derived two-domain upper cell at end4 and one actual domain2 material birth. Exact rational topology and endpoint factors; conditional high-precision discs and ideal positive Gauss14 remainder. Independent analytic-age/tanh-sinh oracle agrees. No native arithmetic or complete profile/source cost claim.',
        budgets='Each selected query owns one unreset20000/20s counter including independent verification. Their costs cannot be pooled or reused as a whole coupled source certificate.',
        next='Implement paid native structural factor eligibility with boundary provenance and guarded coefficient errors, preserving fallback when identity is unproved; qualify same queries O0/O2 and whole-profile cost before composing exchange.',
        complete_selected_conditional_spatial_enclosure=True,native_factor_implementation=False,native_cost_qualified=False,
        whole_coupled_source_qualified=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',
        scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
