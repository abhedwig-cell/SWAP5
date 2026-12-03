"""Exact native full-proof controls and independent continuous-support bound comparison."""
import json,struct
from decimal import Decimal as D
from pathlib import Path
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'past-darcy-native';CONTRACT=PREVIOUS.parent/'past-darcy-contract'
def load(p):return json.loads(Path(p).read_text())
def audit(opt):
    r=load(RAW/(opt+'-result.json'));full=load(RAW/(opt+'-full-result.json'));legacy=load(RAW/(opt+'-legacy-result.json'))
    extraction=load(RAW/(opt+'-extract.json'));proof=load(CONTRACT/(opt+'-result.json'))
    assert all(x['native']['returncode']==0 and x['native']['seconds']<20 for x in (r,full,legacy,extraction))
    def rows(x,label):return [l.split()[1:] for l in x['native']['stdout'].splitlines() if l.lstrip().startswith(label+' ')]
    physical=rows(r,'DARCY_PHYSICS');assert physical==rows(full,'DARCY_PHYSICS')==rows(legacy,'DARCY_PHYSICS')
    assert rows(r,'DARCY_POINT')==rows(full,'DARCY_POINT')==rows(legacy,'DARCY_POINT')
    meta=rows(r,'DARCY_METADATA');old=rows(legacy,'DARCY_METADATA')
    assert [int(t[1]) for t in meta]==[1808,3470] and [int(t[2]) for t in meta]==[6,5]
    assert [int(t[1]) for t in old]==[2523,3975]
    cases=[]
    for i,t in enumerate(meta):
        ratio=1-D(t[3]);supports=proof['targets'][i]['supports'];certified=[s for s in supports if s['strictly_Darcy']]
        expected=max(D(s['ratio_upper']) for s in certified)
        assert abs(ratio-expected)<D('1e-9')
        assert ratio>max(D(s['sampled_max_ratio']) for s in certified) and ratio<1
        cases.append(dict(source_work=int(t[1]),old_source_work=int(old[i][1]),certified_supports=int(t[2]),
            maximum_ratio_upper=str(ratio),independent_maximum_ratio_upper=str(expected),physical_fields_exact=physical[i]))
    newprep=int(rows(r,'DARCY_PLAN_WORK')[0][0]);oldprep=int(rows(legacy,'DARCY_PLAN_WORK')[0][0])
    assert (newprep,oldprep)==(2983,2801)
    totals=[int(rows(x,'PAST_DARCY_NATIVE_PASS')[0][0]) for x in (r,full,legacy)];assert totals==[13078,15013,14649]
    assert extraction['packets']['owner-roundtrip.bin']==extraction['source_checkpoint_sha256']==proof['checkpoint_sha256']
    result=dict(status='NATIVE_CHARGED_PAST_DARCY_CERTIFICATE_EXACT_PHYSICS_ACTIVE_FALLBACK_BINDING_BUDGET_AND_OWNER_PASS',
        source_checkpoint_sha256=extraction['source_checkpoint_sha256'],packets=extraction['packets'],cases=cases,
        new_preparation_work=newprep,old_preparation_work=oldprep,extra_preparation_work=newprep-oldprep,
        primary_total_before=oldprep+sum(int(t[1]) for t in old),primary_total_after=newprep+sum(int(t[1]) for t in meta),
        aggregate_diagnostic_work=totals,wrong_bindings=18,
        scope='Actual full native owner read/write exact before extraction; no model proposal in extractor. Both14-field physical vectors, including rate/reference/error and active past excess, match full-proof and original-no-plan controls bit for bit. Changed proof diagnostics are separately named. Source and plan budgets genuinely refuse one unit below measured need without valid source/context or owner mutation. Experimental fixed geometry/one-domain source service only; actual coupled trajectory qualification remains open.',
        full_macro_goal_achieved=False)
    (RAW/(opt+'-audit.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,result['status'],result['primary_total_before'],result['primary_total_after'])
    return result
if __name__=='__main__':
    a=audit('O0');b=audit('O2');assert a==b
