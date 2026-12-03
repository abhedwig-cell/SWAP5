"""Measured sixth-proposal cost and the one predeclared smaller retry refusal."""
import json
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'past-begin-integrated20';RETRY=ROOT/'past-begin-retry20'
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-past-begin-cost.json'));base=load(RAW/(opt+'-result.json'))
        assert r['public_modules_exact'] and r['diagnostics_only']
        for new,old in zip(r['runs'],base['runs']):
            assert new['returncode']==old['returncode']!=0 and new['stdout']==old['stdout'] and new['seconds']<20
        logs=[l.split() for l in r['runs'][0]['stderr'].splitlines()];begin=1+5*2**-20;end=1+6*2**-20
        source=[t for t in logs if t and t[0]=='ORDINARY_SOURCE' and float(t[1])==end]
        candidates=[t for t in logs if t and t[0]=='ORDINARY_CANDIDATE' and float(t[1])==end]
        clock=[t for t in logs if t and t[0]=='ORDINARY_CURRENT_REFERENCE' and float(t[2])==end]
        memo=[t for t in logs if t and t[0]=='ORDINARY_PAST_BATCH' and float(t[2])==end]
        prefix=[t for t in logs if t and t[0]=='ORDINARY_PREFIX' and float(t[1])==begin]
        cut=[t for t in logs if t and t[0]=='ORDINARY_STAGE' and float(t[2])==end and t[-1]=='young-cut']
        assert len(source)==len(candidates)==len(clock)==len(memo)==len(cut)==13
        assert [int(t[5]) for t in source]==[1360]+[870]*11+[863]
        assert all(t[7:9]==['T','1'] for t in source[:-1]) and source[-1][7:9]==['F','2']
        assert all(t[2:3]==['155'] and t[-1]=='T' for t in candidates)
        assert all(t[4:]==['101','T'] for t in clock)
        assert memo[0][4:]==['516','T','1','0','10'] and all(t[4:]==['26','T','1','10','0'] for t in memo[1:])
        assert prefix[0][3:]==['560','606','T']
        young=[int(t[5])-int(c[4]) for t,c in zip(source,cut)]
        assert young==[643]*12+[636]
        assert [list(map(int,t[-3:])) for t in source]==[[1,0,0],[1,1,1],[1,1,2],[2,1,3],[2,2,4],[2,2,5],[3,2,6],[3,3,7],[3,3,8],[4,3,9],[4,4,10],[4,4,11],[5,4,12]]
        retry=load(RETRY/(opt+'-result.json'));assert retry['status']=='SIXTH_AND_DIRECT_HALF_RETRY_TRUE_WORK_REFUSALS_ROLLBACK_EXACT'
        assert not retry['half_retry_accepted']
        assert retry['retry_sha256']==retry['source_checkpoint_sha256']=='b6b85b0ef0bc1b4f1d2f30a86f83669387b09e3facc8658c0a9a8788fd63c2ec'
        for trial in retry['runs']:
            assert trial['returncode']==0 and trial['seconds']<20 and 'HALF_RETRY_REFUSAL_PASS' in trial['stdout']
            for p in Path(trial['argv'][-1]).glob('*.bin'):assert sha(p)==retry['source_checkpoint_sha256'],str(p)
        # Compare actual half-retry diagnostics, retaining larger-refusal preamble separately.
        half=lambda t:t[t.index(' REFINE_ADMISSION',t.index('REFINE_LITERAL_PHASE_REFUSAL_PASS')):] if 'REFINE_LITERAL_PHASE_REFUSAL_PASS' in t else t
        assert half(retry['runs'][0]['stdout'])==retry['runs'][1]['stdout']
        source_rows=[t for t in retry['runs'][1]['stdout'].splitlines() if t.lstrip().startswith('FMR_SOURCE')]
        assert len(source_rows)==1 and source_rows[0].split()[1:4]==['20001','14','work-limit']
        measured=dict(prefix_work=560,prefix_configuration_ending_work=606,ordinary_provider_limit=14574,final_provider_work=14575,
            prior_preflight_work=5426,candidate_calls=13,candidate_work=2015,current_reference_calls=13,current_reference_work=1313,
            cache_miss_work=516,cache_warm_work=26,cache_total_work=828,source_work=[int(t[5]) for t in source],source_total_work=11793,
            young_cut_and_quadrature_work=8352,successful_source_calls=12,failed_source_status=2,
            rate_jacobian_source_progress=[list(map(int,t[-3:])) for t in source],pressure_progress=[t[3] for t in source])
        profiles[opt]=dict(measured=measured,retry_sha256=retry['retry_sha256'],half_retry_accepted=False,
            half_retry_diagnostic=source_rows[0],source_checkpoint_sha256=retry['source_checkpoint_sha256'],
            model_seconds=[x['seconds'] for x in r['runs']+retry['runs']])
    for key in profiles['O0']:
        if key!='model_seconds':assert profiles['O0'][key]==profiles['O2'][key],key
    result=dict(status='SIXTH_ORIGINAL_PROPOSAL_COST_LOCALIZED_ACTIVE_MEMO_AND_DECLARED_HALF_RETRY_WORK_REFUSAL_ROLLBACK_EXACT',profiles=profiles,
        diagnosis='Original sixthfull proposal has5426paidpreflightwork leaving14574forordinaryprovider. All13candidate builds valid,155each.12completeGPqueries and13threfusesatworklimit inyoung-cut. First10pastrefmisses516work, then12valid10hitbatches26each. Actualcurrent-reference re-evaluation101each; youngcut/root/quadrature8352of11793GPwork. Head sequence advances toward-0.055641170328843cm; five rate/fourJacobiancalls reached. No stagnation/rootexistence/convergence proof follows from rounded head closeness or budget refusal. Further finite-difference repair is not justified by this diagnosis.',
        retry='One declared half-duration2^-21retry from exact fifthacceptedS5also truly refuses20001work,14complete sourceevaluations, identically afterlargerefusal andindirectfreshprocess. All before/after/refusal/finalownerbytesexact and no candidate published. No accepted smaller retry claim; no furtherhalvingcampaign. Existing original phase-smallerretrycontrol still accepts separately. Preliminary harness had a status-new filenamecollision on its second refusal; preliminary actualsource/object/executablebytes/stdout/nativefiles retained, corrected unique-pathprobe explicitly qualifies both realrefusals. Legacy REFINE_SMALLER_RETRY_PASS output marks owner persistence; half_retry_accepted=false is authoritative.',
        derived_next='The current candidate builder already computes each current reference freshly before GP immediately re-evaluates it. Read source and derive a paid opaque fresh-reference receipt only if exact same candidate/config/node/reference/error and endingworkprefix can be proved, with original source fallback and strict wrongbinding/consumption controls. This is potential duplicate-source removal, not permission to trust a bare stored common_reference or cache current flux. Old prefix slope work may be invariant but is not yet a qualified reuse contract. Preserve all originalphysical/uncertainty/owner/mass/phase/budget gates; no capraise/reset or Jacobian repair.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RETRY/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
