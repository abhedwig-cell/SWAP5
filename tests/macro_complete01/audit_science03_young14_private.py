"""Honest private seed-extension disposition: correct inherited primitive, work refusal."""
import json
from pathlib import Path
from decimal import Decimal as D
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'young14-private'

def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        p=load(RAW/(opt+'-result.json'));u=load(ROOT/'young14-source-unit'/(opt+'-result.json'))
        assert p['public_module_bytes_exact'] and p['trial']['returncode']==u['trial']['returncode']==0
        assert p['trial']['seconds']<20 and u['trial']['seconds']<20
        source=next(l.split() for l in p['trial']['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE'))
        assert source[1:4]==['20001','2','work-limit']
        su=next(l.split() for l in u['trial']['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_UNIT'))
        assert su[1:]==['F','2','20001','69','0','past-support-integral']
        assert p['initial_owner_sha256']==p['result_owner_sha256']=='8eda4be5be7454733283b88507f505a86c3263e2b07c74274afc08bad927aae3'
        folder=Path(p['folder']);unit_folder=Path(u['folder'])
        assert p['capture_sha256']==u['component_owner_sha256']==sha(unit_folder/'source-owner.bin')
        old=load(ROOT/'young14-diagnostic'/(opt+'-result.json'))
        vals=next(l.split()[6:] for l in old['trial']['stderr'].splitlines() if l.startswith('GROWING_YOUNG_INPUT'))
        captured=list(map(float,p['captured_parameters'].split()));assert captured==list(map(float,[vals[i] for i in (0,1,24,25,26)]))
        assert (folder/'step014-before.bin').read_bytes()==(folder/'step014-after.bin').read_bytes()==(folder/'refusal-owner.bin').read_bytes()
        rate=next(l.split()[1:] for l in u['trial']['stdout'].splitlines() if l.startswith('STATIC_SEED_SOURCE_VALUES'))
        oracle=load(ROOT/'young14-old-guard/audit.json')['profiles'][opt]
        B=lambda x:D.from_float(float(x))
        assert abs(B(rate[1])-D(oracle['inherited_excess_rate']))<B(rate[4])+D('1e-20')
        profiles[opt]=dict(capture_sha256=p['capture_sha256'],parameters=p['captured_parameters'],
            source_unit=su[1:],partial_source_values=rate,full_owner_sha256=p['initial_owner_sha256'])
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_STATIC_INITIAL_SEED_EXTENSION_EXACT_CAPTURE_AND_PRIMITIVE_PASS_BOTH_BUDGET_REFUSALS_RETAINED',profiles=profiles,
        scope='Private body only, same exact original own64step14context. Existing fallback extended only to non-growing first frame with nonzero initialS0, and inherited sqrt-age derivative added/charged in every old clock bound. Fresh birth/rule/cut/source error/physical gates unchanged; singular positive-seed anchor refuses. No production/source default/state/codec change.',
        result='Actual inherited excess6.8941355912684e-8cm/dayagrees independent primitive. Whole physical proposal still correctly refuses20001after2completed sources. A separately selected source-only component at the exact captured nonlinear candidate also refuses20001after69rawbirthqueries; candidate component and physical accepted owner unchanged. Neither partial initial value nor a separate component budget is used to accept/retry/pool the rejected host proposal. No complete source orstep14success claimed.',
        next='Implement only the new independent conservative24support Darcy-envelope contract after preserving this true negative. Precompute actual chronological clock derivative envelopes including seed, matrix deficit and native/reference/time error allowances. Still fully integrate2genuine active supports and keep every original budget/gate. Qualify fixed source oracle and full logical attempt before broader selection.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
