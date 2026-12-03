"""Preserve actual bounded-source progress and genuine shared-budget refusal."""
import json
from pathlib import Path
from decimal import Decimal as D
from run_science03_cold_material import PREVIOUS
from run_science03 import sha
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-young-box'
def load(p):return json.loads(Path(p).read_text())
def selected(text):return [l for l in text.splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL','ARRIVAL15_YOUNG_BOX'))]
def run():
    oracle=load(ROOT/'arrival15-diagnostic/audit.json');profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));diag=load(ROOT/'arrival15-work-diagnostic'/(opt+'-result.json'))
        assert r['public_module_bytes_exact'] and diag['public_module_bytes_exact']
        assert selected(r['trial']['stdout'])==selected(diag['trial']['stdout'])
        assert r['initial_owner_sha256']==r['result_owner_sha256']==diag['result_owner_sha256']
        assert 'FMR_SOURCE        20001           0 grown-past-darcy-bound' in r['trial']['stdout']
        assert ' F F F ' in r['trial']['stdout']
        for p in Path(r['folder']).glob('*.bin'):assert p.read_bytes()==(Path(diag['folder'])/p.name).read_bytes()
        boxes=[l.split() for l in r['trial']['stdout'].splitlines() if l.lstrip().startswith('ARRIVAL15_YOUNG_BOX')]
        assert len(boxes)==3
        for row,proof in zip(boxes[:2],oracle['profiles'][opt]['cases']):
            mid,error=map(lambda s:D.from_float(float(s)),row[4:6]);lower,upper=map(D,proof['proposed_young_interval'])
            arithmetic=D(1024)*D(2)**-52*max(abs(lower),abs(upper))
            assert mid-error-arithmetic<=lower<=upper<=mid+error+arithmetic
            assert mid-error<=D(proof['actual_full_young_rule_rate'])<=mid+error
        lines=[l.split() for l in diag['trial']['stdout'].splitlines()]
        prefix=next(l for l in lines if l[0]=='ARRIVAL15_WORK_PREFIX_BUILT');assert prefix[1:]==['T','1466']
        def after(tag):return int(next(l[-1] for l in lines if l[0]=='ARRIVAL15_WORK_'+tag+'_AFTER'))
        cache=after('CACHE_COMPLETE');ref=after('BIRTH_REFERENCE_PLAN');deriv=after('BIRTH_DERIVATIVE_PLAN')
        assert (cache,ref,deriv)==(10243,10526,13832)
        calls=[l for l in lines if l[0]=='ARRIVAL15_WORK_SOURCE'];assert len(calls)==4
        assert [int(l[-1]) for l in calls]==[3985,2682,1521,281]
        days=[D.from_float(float(l[1])) for l in calls]
        assert days[2]-days[3]==D(2)**-52
        profiles[opt]=dict(native_owner_sha256=r['initial_owner_sha256'],seconds=r['trial']['seconds'],
            private_sources_completed=3,original_sources_completed=1,boxes=[l[1:] for l in boxes],
            physical_work=20001,stage='grown-past-darcy-bound',no_candidate=True,accepted_owner_unchanged=True,
            prefix_raw_exact_roots_work=1466,compressed_cache_completion_work=cache,birth_reference_plan_work=ref-cache,
            birth_derivative_plan_work=deriv-ref,source_local_remaining=[int(l[-1]) for l in calls],
            last_adjacent_days=list(map(str,days[2:])),public_module_bytes_exact=True)
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    result=dict(status='PRIVATE_YOUNG_INTERVAL_PROGRESS_TRUE_REFUSAL_AND_COST_DECOMPOSITION_QUALIFIED',profiles=profiles,
        scope='No production arrival change. First2newyoung intervals independently qualified from actual native owner/full8/24rules; third is native contract execution only, not a complete host/root/continuation certificate. No15commit.',
        next_contract='Investigate completing physical birth plans while retaining the already validated exact positive-root prefix instead of paying10243unused compression work up front. Existing roots-only cache already supplies point/mean/error/clock-bound methods and charged exact queries; constructor assigns the original exact-root error allowances. Require explicit numerical-policy selection, unchanged defaults, strong opaque owner/config/horizon binding, all work paid, fallback/refusal within remainder, strict signed adjacent root/source receipt/stock gates. Prove and privately qualify before integration; do not silently broaden bound-only source capability.',
        contract_notes='Prefix constructor1466already validates raw history and exact positive roots. Existing context is deliberately bound-only until birth plans exist; retaining prefix representation must not waive absent birth plans. Cold/native codecs need no added accepted field. Default policy0/compressed pathway must remain unchanged.',
        oracle_budget_note='The first oracle implementation repeated already evaluated means and correctly refused at20001independent operations. The qualified oracle reuses each independent mean exactly once per fixed node,12401total; no cap raise/reset/pooling and no rerun of native model routes.',
        full_macro_goal_achieved=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
