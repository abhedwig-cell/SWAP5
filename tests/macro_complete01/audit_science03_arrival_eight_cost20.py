"""Read-only cost classification of the original eighth arrival and declared half."""
import json
from collections import Counter
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'incremental-integrated20'
def load(p):return json.loads(Path(p).read_text())
def rows(r):return [l.split() for l in r['stderr'].splitlines() if l.lstrip().startswith('ARRIVAL8_')]
def profile(r):
    t=rows(r);begin=1+7*2**-20
    result={}
    for tag in ('ARRIVAL8_COMPLETE','ARRIVAL8_GROWN_SOURCE','ARRIVAL8_SOURCE'):
        result[tag]=[a for a in t if a[0]==tag and float(a[1])==begin]
    for tag in ('ARRIVAL8_FRAME','ARRIVAL8_DOMINANCE','ARRIVAL8_CROSSING','ARRIVAL8_CUT'):
        result[tag]=[a for a in t if a[0]==tag]
    references={}
    for a in t:
        if a[0]=='ARRIVAL8_OLD_REFERENCE':references.setdefault(a[1],[]).append(a)
    result['references']={day:dict(queries=len(v),work=sum(int(a[6]) for a in v),
        frame_counts={str(k):n for k,n in Counter((a[2],a[3]) for a in v).items()},rows=v) for day,v in references.items()}
    return result
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-arrival-eight-cost.json'));base=load(RAW/(opt+'-result.json'));retry=load(RAW/'eighth-retry'/(opt+'-result.json'))
        assert r['diagnostics_only'] and r['public_modules_exact']
        for actual,old in zip(r['runs']+r['retry_runs'],base['runs']+retry['runs']):
            assert actual['stdout']==old['stdout'] and actual['returncode']==old['returncode'] and actual['seconds']<20
        full=profile(r['runs'][0]);restored=profile(r['runs'][1]);half=profile(r['retry_runs'][1])
        assert full==restored
        full_retry=profile(r['retry_runs'][0])
        for tag in ('ARRIVAL8_COMPLETE','ARRIVAL8_GROWN_SOURCE','ARRIVAL8_SOURCE'):
            assert full_retry[tag][:len(full[tag])]==full[tag]
        assert full['ARRIVAL8_COMPLETE'][0][3:]==['6337','7452','T']
        assert full['ARRIVAL8_GROWN_SOURCE'][0][3:]==['5946','13398','T','1','none']
        assert full['ARRIVAL8_SOURCE'][-1][3:]==['6377','19999','F','2','grown-past-zero-crossing']
        assert [(a['queries'],a['work']) for a in full['references'].values()]==[(36,4600),(48,5725)]
        assert half['ARRIVAL8_COMPLETE'][0][3:]==['6239','7354','T']
        assert half['ARRIVAL8_GROWN_SOURCE'][0][3:]==['9131','16485','T','1','none']
        assert half['ARRIVAL8_SOURCE'][-1][3:]==['3294','19999','F','2','grown-past-zero-crossing']
        assert [(a['queries'],a['work']) for a in half['references'].values()]==[(62,7631),(27,2934)]
        assert all(int(a[3])<=64 for p in (full,half) for a in p['ARRIVAL8_CUT'])
        profiles[opt]=dict(full=full,half=half)
    assert profiles['O0']==profiles['O2']
    result=dict(status='EIGHTH_ARRIVAL_SOURCE_WORK_DOMINATED_BY_REPEATED_CHRONOLOGICAL_BIRTH_REFERENCE_QUERIES',profiles=profiles,
        observation='Same original S7 owner. Full arrival first completes context6337 at7452aggregate and actual endsource5946 at13398. Next boundary-day query source6377 exhausts19999; caller preserves final20001refusal. Old-source birth-reference queries alone cost4600 then5725, over36 and48calls; last is genuinely partial6work. Initial source13of14 grown temporal supports satisfy cheap whole-support Darcy bound; remaining newest support needs original crossing/quadrature. Next query has two unresolved supports. This is chronological frame selection, not grid nodes or a new physics branch.',
        half='The one declared half completes context6239 at7354, then actual endsource9131 at16485. Next boundary query3294 exhausts19999; old-reference costs7631 then2934 across62 and27calls, last genuinely partial57. All original native/stdout/status/work and complete owner bytes preserved by diagnostic executable; O0/O2exact, four native invocations each below20seconds. No further retry was selected.',
        contract='Failed Darcy upper proof is UNKNOWN for that support, not permission to drop its positive part. Original crossing/clock/uncertainty/quadrature and fresh finalsource/mass/native gates remain mandatory. No source caching, extra query, budget reset/raise or physical/state/default change in diagnostics. Current evidence does not establish rootabsence, stagnation or a Jacobian defect.',
        next='Capture existing birth-reference value/error and valid source tuples for the same selected requests, without extra queries. Compare original positive chronological source algebra and independent highprecision reconstruction before deriving one bounded interval-reference preparation contract. Extend the existing immutable birth plan only if its source-error propagation and actual totalwork are qualified; no unmeasured memo/solver patches or broader contexts.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'arrival-eight-cost-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
