"""Measured seventh-proposal convergence and charged source attribution."""
import json
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'prefix-fast20'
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
            rows=[t for t in allrows if t and t[0].startswith('NATIVE20_') and float(t[1])==2**-20 and float(t[2])==-.054073585350561434 and float(t[3])==.98564692452639935]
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
            final=[t for t in allrows if t and t[0]=='CURRENT_FINAL_SOURCE_GATE' and float(t[1])==1+6*2**-20 and float(t[2])==1+7*2**-20]
            assert not final
            summaries.append(dict(trials=trials,provisional=provisional,recheck_before=before[0],recheck_after=after[0],
                maximum_residual_rate=residualmax,maximum_head_update=headchanges,final_vector_entry=enters[-1]))
        assert summaries[0]==summaries[1]
        cost=load(RAW/(opt+'-current-final-cost.json'))
        for new,base in zip(cost['runs'],old['runs']):assert new['stdout']==base['stdout'] and new['returncode']==base['returncode']!=0 and new['seconds']<20
        data=[l.split() for l in cost['runs'][0]['stderr'].splitlines()];end=1+7*2**-20
        source=[t for t in data if t and t[0]=='ORDINARY_SOURCE' and float(t[1])==end]
        builders=[t for t in data if t and t[0]=='CURRENT_CANDIDATE_BINDING' and float(t[1])==end]
        clocks=[t for t in data if t and t[0]=='CURRENT_SOURCE_REFERENCE' and float(t[2])==end]
        memo=[t for t in data if t and t[0]=='ORDINARY_PAST_BATCH' and float(t[2])==end]
        cuts=[t for t in data if t and t[0]=='ORDINARY_STAGE' and float(t[2])==end and t[-1]=='young-cut']
        assert len(source)==len(builders)==len(clocks)==len(memo)==len(cuts)==14
        assert [int(t[5]) for t in source]==[1438]+[730]*12+[260]
        assert all(t[7:9]==['T','1'] for t in source[:-1]) and source[-1][7:9]==['F','2']
        assert all(t[2:4]==['145','44'] and t[-1]=='T' for t in builders)
        assert all(t[4:8]==['T','35','35','35'] for t in clocks)
        assert memo[0][4:]==['738','T','1','0','12'] and all(t[4:]==['30','T','1','12','0'] for t in memo[1:])
        assert [int(t[4]) for t in cuts]==[795]+[87]*13
        young=[int(t[5])-int(c[4]) for t,c in zip(source,cuts)];assert young==[643]*13+[173]
        assert source[-1][3:5]==source[-2][3:5] and source[-1][-3:]==['6','4','13']
        profiles[opt]=dict(native=summaries[0],source_calls=source,candidate_queries=builders,clock_bindings=clocks,past_batches=memo,
            young_cut_work=young,GP_work=sum(int(t[5]) for t in source),candidate_work=sum(int(t[2]) for t in builders),
            failed_provider_work=13602,preflight_work=6399,model_seconds=[x['seconds'] for x in r['runs']+cost['runs']])

    assert profiles['O0']['native']==profiles['O2']['native']
    for k in profiles['O0']:
        if k!='model_seconds':assert profiles['O0'][k]==profiles['O2'][k],k
    result=dict(status='SEVENTH_FOUR_FULL_NEWTON_STEPS_PASS_PROVISIONAL_TRUE_SAME_STATE_RECHECK_WORK_REFUSES',profiles=profiles,
        conclusion='Original sixth accepted owner, seventh full duration2^-20. Four firsttry/fullfactor updates pass original provisional residual and head gates. Third residual3.3306690738754696e-16cm/day passes balance while2.594786404e-9cm update fails1e-10headgate. Fourth update4.440892098500626e-16cm passes; mandatory vector_F(1) at identical bothheads/thetas then genuinely refuses20001work. External postsolve source gate not reached. No observed Newton/backtracking stagnation or absent-root proof.',
        cost='All14 current candidate reference builders valid145work with44sourcework; source receipts bind at35work. Pastbegin first738 then13times30. Thirteen complete GP queries1438+12*730, final partial260; original young-cut643work for each complete query, partial173. Provider13602 includes10458GP and2030candidate work; remaining1114 is preparation/other charged checks. Aggregate preflight6399 plus provider13602 exhausts20001. These are actual charged counts, not walltime attribution. No budget pooling/reset or query skipped.',
        contract='Keep original physical source/reference/error arithmetic, chronological supports, both internal and external same-state fresh gates, mass/cell/sourceuncertainty/native/rollback gates and20000/64/256/20seconds limits. Do not remove finite-difference queries or substitute memoized state-dependent flux. Readonly instrumentation actual source/object/publicABI/nativebytes/stdout and O0/O2exact.',
        next='Measure immutable versus candidate-dependent work in the existing young-cut source and preflight history preparation, then choose one bounded structural history/source contract. Avoid another solver correction: current failure is measured work at required fresh recheck. Need temporal/event/history convergence and independently verified new per-cell sources before any field admission;32endpoint and originalday66/fullapplication goals remain open.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'native-progress-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
