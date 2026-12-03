"""Explicit preparation completion, with automatic locator kept unchanged."""
import json
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from audit_science03_current_reference_integrated20 import files
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'incremental-context20'
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        unit=load(RAW/(opt+'-result.json'));scalar=load(ROOT/'incremental-roots20'/(opt+'-result.json'))
        for result in (unit,scalar):assert result['native']['returncode']==0 and result['native']['seconds']<20
        assert 'INCREMENTAL_ROOTS_UNIT_PASS          20         351         366' in scalar['native']['stdout']
        assert 'INCREMENTAL_CONTEXT_PASS          634        5531        6068       14535' in unit['native']['stdout']
        assert unit['source_checkpoint_sha256']=='d4b980ba5e60e8c2e0b453a2cb4f8299574c9035300714a7342c8954df41f811'
        controls={}
        for new,old in [('incremental-hold19','restored-locator19'),('incremental-hold20','restored-locator20')]:
            r=load(ROOT/new/(opt+'-result.json'));base=load(ROOT/old/(opt+'-result.json'))
            assert files(r['folder'])==files(base['folder'])
            assert inventory(r['runs'])==inventory(base['runs'])
            for a,b in zip(r['runs'],base['runs']):assert a['returncode']==b['returncode'] and a['stdout']==b['stdout'] and a['seconds']<20
            controls[new]=dict(files=files(r['folder']),inventory=inventory(r['runs']),final_sha256=r.get('final_sha256'))
        profiles[opt]=dict(scalar_stdout=scalar['native']['stdout'],context_stdout=unit['native']['stdout'],controls=controls)
    assert profiles['O0']==profiles['O2']
    result=dict(status='EXPLICIT_INCREMENTAL_SOURCE_COMPLETION_UNIT_AND_DEFAULT16_32_PRESERVATION_QUALIFIED_AUTOMATIC_USE_DISABLED',profiles=profiles,
        scope='Actual production scalar positive-root preparation20 plus completion351 equals directfull366 plus5freshrevisits. All21 point/value/error and stablemean/error tuples exact; raw endpoint derivative sums reused exactly, including original outward envelopes. Exact/onebelow/zero budgets, atomic seed retention, full-cache completion refusal. Original complete sixthowner context634+5531 equals full6068 plus97freshrevisits; full receipt binding and three birth reference/error tuples exact. Whole contextunit14535work. O0checked/trapped/O2exact; no physical flux cached and no accepted state/schema/codec/default change.',
        limitations='Completion is an explicit source preparation API, not selected by automatic locator. No new physical full-source flux, coupled automatic staging or temporal/history/event convergence qualification follows. Original16endpoint and uniform32sixaccepts/seventhrefusal, native/ownreader/stdout/inventory/work remain exact with fresh194sourceABI. Negative discarded automatic candidate remains separate. Originalday66/root/canonical/full481/cold/independentapplication gates remain open.',
        next='Select incremental completion in a separately qualified automatic locator candidate, retaining all initial bound and completion work, physical source guards, both fresh same-state/source/mass gates and20000/64/256/20seconds limits. First require original16endpoint preservation; reject regressions without raising budgets. No broad campaign.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
