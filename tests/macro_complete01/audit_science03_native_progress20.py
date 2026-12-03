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
        r=load(RAW/(opt+'-native-progress.json'));old=load(RAW/(opt+'-result.json'))
        assert r['diagnostics_only'] and r['public_modules_exact']
        summaries=[]
        for new,base in zip(r['runs'],old['runs']):
            assert new['stdout']==base['stdout'] and new['returncode']==base['returncode']!=0 and new['seconds']<20
            allrows=[l.split() for l in new['stderr'].splitlines()]
            # Exact decoded fifth accepted origin and literal sixthfull duration.
            rows=[t for t in allrows if t and t[0].startswith('NATIVE20_') and float(t[1])==2**-20 and float(t[2])==-.10906744133933213 and float(t[3])==.93681864446832275]
            trials=[t for t in rows if t[0]=='NATIVE20_TRIAL'];provisional=[t for t in rows if t[0]=='NATIVE20_PROVISIONAL']
            before=[t for t in rows if t[0]=='NATIVE20_RECHECK_BEFORE'];after=[t for t in rows if t[0]=='NATIVE20_RECHECK_AFTER']
            assert len(trials)==len(provisional)==4 and len(before)==len(after)==1
            assert [int(t[4]) for t in trials]==[1,2,3,4]
            assert all(t[5:7]==['1','1.0000000000000000'] and t[-1]=='F' for t in trials)
            assert [t[5] for t in provisional]==['T','T','T','F']
            residualmax=[float(t[7]) for t in provisional]
            assert residualmax[0]>residualmax[1]>residualmax[2] and residualmax[3]<float(provisional[3][8])
            assert all(float(t[8])==float(t[9])==2.9360128e-10 and float(t[10])==float(t[11])==1e-10 for t in provisional)
            # Iteration3 already meets balance but fails the still-large head update.
            assert residualmax[2]<float(provisional[2][8])
            headchanges=[max(abs(float(t[12+i])-float(t[14+i])) for i in range(2)) for t in provisional]
            assert headchanges[2]>1e-10 and headchanges[3]<1e-10
            assert before[0][4]=='4' and before[0][5:9]==trials[-1][7:11]
            assert after[0][4]=='4' and after[0][5:9]==before[0][5:9] and after[0][-1]=='T'
            # The next vector entry is task1 at exactly the accepted provisional full head vector.
            enters=[t for t in rows if t[0]=='NATIVE20_VECTOR_ENTER']
            assert enters[-1][4:6]==['4','1'] and enters[-1][6:8]==before[0][5:7]
            final=[t for t in allrows if t and t[0]=='CURRENT_FINAL_SOURCE_GATE' and float(t[1])==1+5*2**-20 and float(t[2])==1+6*2**-20]
            assert not final
            summaries.append(dict(trials=trials,provisional=provisional,recheck_before=before[0],recheck_after=after[0],
                maximum_residual_rate=residualmax,maximum_head_update=headchanges,final_vector_entry=enters[-1]))
        assert summaries[0]==summaries[1]
        profiles[opt]=dict(native=summaries[0],model_seconds=[x['seconds'] for x in r['runs']])
    assert profiles['O0']['native']==profiles['O2']['native']
    result=dict(status='FOUR_FULL_NEWTON_STEPS_PROVISIONALLY_CONVERGE_TRUE_SAME_STATE_INTERNAL_RECHECK_WORK_REFUSES',profiles=profiles,
        conclusion='No observed Newton/backtracking stagnation in this selected original sixthfullproposal. Four full-factor firsttry Newton candidates succeed. Balance-rate residualmax3.9614339746836535e-4to7.3236498948636708e-9to3.4694469519536142e-16to9.020562075079397e-17cm/day. Third candidate meets balance but its4.259484335e-9cm maximumheadupdate fails original1e-10headgate. Fourth headupdate is5.551115123125783e-16cm and originalprovisionalchecks pass. HeadCalc then enters mandatory vector_F(1) complete same-state re-evaluation at exactly samebothheads/thetas, not anotherNewtonstep or line-searchcandidate. Sourcebudget fails inside that recheck, sets typed_bottom_invalid, and no success is published.',
        contract='Existing HeadCalc frozen/provisional coupling cannot decide success: explicit fresh vector_F(1), subsequent original convergence and total-balance checks, and later pooled-provider externalfreshsource/sourceuncertainty/cell/CP/inventory gates remain required. Small provisional residual alone is not final same-state acceptance and says nothing about originalfieldday66. Do not remove the recheck, substitute cachedflux, relax tolerance or raise/reset20000budget.',
        evidence='Private-body HeadCalc logging links against the already qualified diagnostic GP/provider objects, all actual source/object hashes verified. Original native stdout and every original nativeownerpacket exact, O0checked/trapped/plainO2head/residual/flagdata exact, actual sourcequeries/charges unchanged. Postfailure residual data are not interpreted as valid; failureflag and preceding complete provisional state are separately retained.',
        next='Measure/derive one structural immutable-prefix work contract for the same fixed-end physicalproposal, covering repeated old-source contributions and old-clock slope/youngest-support calculations while keeping all current constitutive/source/contact integration and both same-state gates fresh. Reuse existing prefix workspace rather than introduce arbitrary solver fixes or a series of unmeasured caches. Bind exact history/config/query/horizon and retain original source arithmetic/error/budget fallback. Qualify against original source and native controls before any integration; uniform32/fullscientific/app goals remain open.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'native-progress-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
