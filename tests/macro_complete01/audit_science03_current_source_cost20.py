"""Measured sixth-proposal cost and the one predeclared smaller retry refusal."""
import json
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'current-reference-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        base=load(RAW/(opt+'-result.json'));r=load(RAW/(opt+'-current-final-cost.json'));first=load(RAW/(opt+'-current-source-cost.json'))
        for diag in (r,first):
            assert diag['public_modules_exact'] and diag['diagnostics_only']
            for run,old in zip(diag['runs'],base['runs']):assert run['stdout']==old['stdout'] and run['returncode']==old['returncode']!=0 and run['seconds']<20
        logs=[l.split() for l in r['runs'][0]['stderr'].splitlines()];begin=1+5*2**-20;end=1+6*2**-20
        source=[t for t in logs if t and t[0]=='ORDINARY_SOURCE' and float(t[1])==end]
        builders=[t for t in logs if t and t[0]=='CURRENT_CANDIDATE_BINDING' and float(t[1])==end]
        clock=[t for t in logs if t and t[0]=='CURRENT_SOURCE_REFERENCE' and float(t[2])==end]
        memo=[t for t in logs if t and t[0]=='ORDINARY_PAST_BATCH' and float(t[2])==end]
        cuts=[t for t in logs if t and t[0]=='ORDINARY_STAGE' and float(t[2])==end and t[-1]=='young-cut']
        final=[t for t in logs if t and t[0]=='CURRENT_FINAL_SOURCE_GATE']
        assert len(source)==len(builders)==len(clock)==len(memo)==len(cuts)==14
        assert [int(t[5]) for t in source]==[1290]+[800]*12+[249]
        assert all(t[7:9]==['T','1'] for t in source[:-1]) and source[-1][7:9]==['F','2']
        assert all(t[2:4]==['190','101'] and t[-1]=='T' for t in builders)
        assert all(t[4:8]==['T','31','31','31'] for t in clock)
        assert memo[0][4:]==['516','T','1','0','10'] and all(t[4:]==['26','T','1','10','0'] for t in memo[1:])
        young=[int(t[5])-int(c[4]) for t,c in zip(source,cuts)];assert young==[643]*13+[92]
        assert source[-1][3:5]==source[-2][3:5] and source[-1][-3:]==['6','4','13']
        assert len(final)==15 and all(t[5:7]==['1','1'] for t in final)
        assert not any(float(t[1])==begin and float(t[2])==end for t in final)
        profiles[opt]=dict(candidate_queries=builders,source_calls=source,current_reference_binding=clock,past_batches=memo,
            young_cut_work=young,postsolve_final_gate_markers=final,total_current_reference_work=1414,total_candidate_work=2660,
            total_GP_work=11139,total_young_cut_work=8451,complete_GP_calls=13,failed_GP_calls=1,failed_provider_work=14575,
            stage_before_young_cut=[int(t[4]) for t in cuts],model_seconds=[x['seconds'] for d in (r,first) for x in d['runs']])
    for k in profiles['O0']:
        if k!='model_seconds':assert profiles['O0'][k]==profiles['O2'][k],k
    result=dict(status='CURRENT_REFERENCE_HANDOFF_ACTIVE_SIXTH_FAILURE_INSIDE_NATIVE_SOLVE_BEFORE_EXTERNAL_FINAL_SOURCE_GATE',profiles=profiles,
        observation='Same original fifthacceptedowner/sixthfullproposal.14candidatebuilds valid190each,rawcurrentreference101each still freshlypaid inbuilder. All14GPclockqueries consume exactmatchingreceipt at31bindingwork, no duplicate rawGPcurrentquery. Pastmemo first516then13valid26workhits.13GPsourceevaluations succeed1290then12x800,14threfusesat249work inyoungcut after6birthqueries/3cutiterations; provider14575exceedsremaininglimit14574byone.13completeyoungcutintegrations643workeach; finalpartial92. Lastsuccessandfailedcall have identical pressure/theta and no interveningnewJacobiancounter; rate6/jac4/source13atfailure.',
        classification='The private externalpostsolve final-source-gate marker executes15times for the15completed full/fine intervals, always only aftermatrixstatusSW_SOLVE_CONVERGED. It never executes for sixthfullproposal. Therefore this refusal is inside the native solver invocation, before the separate mandatory finalsame-state/inventory/source-uncertaintygate. This excludes attributing the14thcall to that external gate. It does not identify whether the internal repeated-point call is line search, a residual or an internalfinalcheck; do not infer stagnation, rootnonexistence, convergence or dispensability from equal rounded heads.',
        invariants='Diagnostics are private-bodywrites only, actual publicmodulebytes/stdout/nativeowners/originalstatuses exact to qualified integration, O0/O2samephysical/costdata, eachmodelrouteunder20seconds and alloriginalworkcaps. No new queries, bookkeepingcharges, cachedflux,statechanges,capreset,physicschange or solverpatch.',
        next='Read native headcalc/reference adapter source and instrument only existing convergence/residual/update/backtracking checkpoints for the same sixthfullcall, including exactmatrixresidual, stepacceptance and why the samehead is re-evaluated. Keep mandatory externalfreshsource/massgate. Only then distinguish required work from reusable immutable-prefix source/slope work. No newJacobianrepair, newmemo, capraise, othercontexts or broadcampaign until evidence resolves this classification.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'current-cost-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
