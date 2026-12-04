"""Bind the small native arithmetic closure; no physical factor receipt."""
import json
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-native-endpoint-root'
def load(p):return json.loads(Path(p).read_text())
def run():
    variants={opt:load(RAW/f'{opt}-result.json') for opt in ('O0','O2')}
    assert variants['O0']['trial']['stdout']==variants['O2']['trial']['stdout']
    assert variants['O0']['audit']['cases']==variants['O2']['audit']['cases']
    for opt,r in variants.items():
        assert r['trial']['returncode']==0 and r['trial']['seconds']<20
        assert r['audit']['work']==512 and r['audit']['seconds']<20
        assert not r['audit']['physical_factor_eligibility_implemented']
        assert len(r['fresh_objects'])==3
        for row in r['fresh_objects']:
            assert row['compile']['returncode']==0 and sha(row['source'])==row['source_sha256'] and sha(row['object'])==row['object_sha256']
            assert sha(REPO/('src/process/macropore' if Path(row['source']).name.startswith('mod_') else 'tests/macro_complete01')/Path(row['source']).name)==row['source_sha256']
        assert sha(r['executable'])==r['executable_sha256']
    p=Path(variants['O0']['input']);assert sha(p)==variants['O0']['input_sha256']==variants['O2']['input_sha256']
    (RAW/'selected-input.bin').write_bytes(p.read_bytes())
    original=ROOT/'pooled-transform-contract/root-factors.json';(RAW/'original-exact-factors.json').write_bytes(original.read_bytes())
    imports=RAW/'imports';imports.mkdir(exist_ok=True)
    for name in ('derive_science03_pooled_root_factors.py','audit_science03_pooled_stock_native.py','run_science03.py',
        'run_science03_cold_material.py','run_science03_geometry.py','run_science03_pooled_geometry_integral.py',
        'derive_science03_pooled_outer_enclosure.py','audit_science03_pooled_reference.py'):
        p=REPO/'tests/macro_complete01'/name;(imports/name).write_bytes(p.read_bytes())
    result=dict(status='SELECTED_NATIVE_ENDPOINT_ROOT_ARITHMETIC_O0_O2_PASS',source_base='c5cdc396db',variants=variants,
        native_stdout_exact=True,selected_exact_factor_cases=16,complex_controls_per_variant=512,invalid_multiplicity_and_pole_controls_per_variant=32,
        scope='Actual real128 arithmetic expression for the16previous exact simple upper endpoint factors. All native discs contain independent complex continuation controls; finite shared endpoint-time identities checked exactly from native binary64 inputs. No physical factor eligibility, transformed quadrature or coupled budget receipt.',
        unchanged='Prior disc module, reference/context/enclosure/publication modules, current198 production runtime and all native state formats unchanged. No old component or model period was repeated.',
        physical_factor_eligibility_implemented=False,complete_native_integral_qualified=False,whole_coupled_source_qualified=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
