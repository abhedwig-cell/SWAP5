"""Measured sixth-proposal cost and the one predeclared smaller retry refusal."""
import json,struct,math
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'prefix-context20'
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));native=r['native'];assert native['returncode']==0 and native['seconds']<20
        assert r['source_checkpoint_sha256']=='b6b85b0ef0bc1b4f1d2f30a86f83669387b09e3facc8658c0a9a8788fd63c2ec'
        lines=[l.split() for l in native['stdout'].splitlines()]
        cases=[list(map(int,t[1:])) for t in lines if t[0]=='PREFIX_CONTEXT_CASE']
        assert [x[:5] for x in cases]==[[1,93,28,0,81],[2,101,39,8,81],[3,101,39,8,81],[4,101,39,8,81]]
        assert list(map(int,next(t[1:] for t in lines if t[0]=='PREFIX_CONTEXT_PASS')))==[13,176,15,3253]
        assert any(t[0]=='PREFIX_CONTEXT_EXACT_BUDGETS_PASS' for t in lines)
        assert next(t[1:] for t in lines if t[0]=='PREFIX_CONTEXT_WRONG_OWNER_FRESH_FALLBACK_PASS')==['101','104']
        assert next(t[1:] for t in lines if t[0]=='PREFIX_CONTEXT_PARTIAL_COUNT_FRESH_FALLBACK_PASS')==['101','136']
        hold=load(RAW/'hold32'/(opt+'-result.json'));base=load(ROOT/'current-reference-integrated20'/(opt+'-result.json'))
        for new,old in zip(hold['runs'],base['runs']):
            assert new['stdout']==old['stdout'] and new['returncode']==old['returncode']!=0 and new['seconds']<20
        files={}
        for p in Path(hold['folder']).rglob('*.bin'):
            rel=p.relative_to(hold['folder']);assert p.read_bytes()==Path(base['folder'],rel).read_bytes();files[str(rel)]=sha(p)
        memo=load(RAW/'memo-regression'/(opt+'-result.json'));assert memo['native']['returncode']==0 and memo['native']['seconds']<20
        assert 'PAST_MEMO_PASS           11         334          22        2870' in memo['native']['stdout']
        assert len([l for l in memo['native']['stdout'].splitlines() if l.lstrip().startswith('PAST_MEMO_BINDING_REFUSED')])==34
        profiles[opt]=dict(cases=cases,context_work=13,numeric_preparation_work=176,binding_work=15,unit_work=3253,
            files=files,source_checkpoint_sha256=r['source_checkpoint_sha256'],memo_stdout=memo['native']['stdout'],
            model_seconds=[native['seconds'],memo['native']['seconds']]+[x['seconds'] for x in hold['runs']])
    for key in profiles['O0']:
        if key!='model_seconds':assert profiles['O0'][key]==profiles['O2'][key],key
    result=dict(status='SHARED_IMMUTABLE_PREFIX_SOURCE_CONTEXT_IMPLEMENTED_UNIT_QUALIFIED_ZERO_POSITIVE_AND_UNSUPPORTED_FALLBACK_COUPLED_FAST_USE_PENDING',profiles=profiles,
        implementation='Single opaque accepted-node context moved into existing history_reference module. Past-begin memo now owns that context plus only its historical storedvalues, without a second history/config snapshot. Explicit optional numerical preparation builds original endamount/errorstencils and original sequentialoldLold/youngest-support once. Rawreference optionally validates fullcontext/currenttail, computes freshcurrentleaves and original mixedpositive tree, and attests boundoldslopemetadata in its result. Zero-newwidth uses the distinct original81leafreduction. Unsupported partial-seedcount repeats complete original sourcequery retaining all spentwork; absent/unprepared/mismatched context uses originalfreshpath. Runtime has not requested numericalpreparation or fastsourcecontext yet; both same-stategates remain unchanged.',
        qualification='Complete literal fifthaccepted nativeowner decoded/read/writeexact before4originalbuilder-generated controlled unsolvedtails. Original rawsource versus context reference/errorwords exact forzeroandpositivecontactgrowth; boundoldLoldwords4533891106266039396andyoungestday exactlymatch earlieractualGPdiagnostic.32wrongcontextbindingsrefuse; metadata/numericpreparation/binding/fullrawquery budgetsonebelowmeasuredrefuse atomically withpaidworkretained; zero numericalbudgetrefuses. Exact28/39fastbudgets succeed even when logicalleafcount81/89exceedsallocationlimit; oneunitlessrefuses. Exact136partialplusfallbackbudget succeeds,135refuseswith136spent,withoutreset. Wronglineage falls back original101plus3bindingwork. Unpreparedcontext originalpath101exact. Distinct near-endpointquadrature APIconformance test creates7positivecurrentpieces andcorrectlyexecutes originalfullfallback101plus35alreadyspentwork,withnoinventedreuse. It is an isolatedrawsourcecontrol underadistinctruleidentity, not originalhydraulictrajectoryadmission. Fourmaincontexts take13metadata/176numericpreparation/15bindingwork; fresh93to28forzero and101to39forpositive.3253aggregateunitwork, O0checked/trapped/plainO2stdout/numericalwordsexact.',
        regression='Full fresh194-source ABI rebuilt and actualsource/object/module/compilerbytes verified. Original32requestedroute stillaccepts5thenrefuses6th withbyteidenticalstdout/allnativeowners andoriginalworkcounts. Originalhistoricalmemo unit preserves11/334/22/2870workand34negativebindings. Defaultsolverfastuse remains off; this is sourceunitqualification plusbehavior-preserving contextconsolidation, not acoupledspeedup or32endpoint/historyconvergenceclaim.',
        provenance='Initial newunit compile missed its historytype import; compiler receipts retained, no model fromfailedcompile. First partialcount test attempted established-active SAT through ordinarycandidatebuilder; builder correctlyrefused, those actualsource/object/executable/rawfailurebytes retained. Corrected isolatedrawsourceconformance fixture explicitly edits rawaffineboundarytheta after an admissiblebuildertail and is never admitted as ahydraulicstate. Every completed/failedunitusesuniquebuild/nativepaths; exact prior probesnapshots retained.',
        next='Connect explicit numericalpreparation to the existing proposal prefix workspace. Pass read-only sharedcontexts through originalcandidatebuilder/current-reference receiptfactory; only source-attested prefix_bound metadata may let GP use exactoldLold/youngest instead of recalculating it. Keep currentflux/contactintegrals and bothfreshsame-statechecks, original unsupportedfallback, exacterrorwords andpaidbudgets. Qualify actualGP13fields,sameoriginal32/16routes,realrefusal/rollback/directretry,ownnative/static/grown/active/macrofreecontrols O0/O2 before coupledadmission. Fulltime/history/grid/process/options/canonical/applicationgoalsremainopen.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
