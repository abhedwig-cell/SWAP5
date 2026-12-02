"""Independent inventory and fixed-endpoint differences, with explicit open source/ODE gates."""
import json
import zlib
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import RECORD,sha
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed

ROOT=PREVIOUS.parent


def load(p):return json.loads(Path(p).read_text())


def endpoint(result):
    target=1+2**-15
    lines=[line.split() for r in result['runs'] for line in r['stdout'].splitlines()]
    states=[t[1:] for t in lines if t and t[0]=='ARRIVAL_FMR_STATE' and float(t[1])==target]
    closed=[t[4:6] for t in lines if t and t[0]=='ARRIVAL_FMR_CLOSED' and t[1]=='1']
    assert states and closed and all(s==states[0] for s in states)
    assert all(c==closed[0] for c in closed)
    return dict(time=states[0][0],pressure=states[0][1:3],water=states[0][3:5],
        closed_day=closed[0][0],closed_reference=closed[0][1])


def inventory(runs):
    records=[]
    with localcontext() as ctx:
        ctx.prec=80;B=lambda v:D.from_float(float(v));F=B(.95);a=B(.09068569631381028);ab=B(1.5114065671225414e-6)
        for r in runs:
            for line in r['stderr'].splitlines():
                t=line.split()
                if not t or t[0]!='MATERIAL_INTERVAL_DIAGNOSTIC':continue
                assert len(t)==22
                flag,status=map(int,t[1:3]);v=list(map(B,t[3:]));t0,t1=v[:2]
                h0=v[2:4];theta0=v[4:6];h=v[6:8];theta=v[8:10];w0=v[10:12];water=v[12:14]
                mass=[F*(ab*(h[i]-h0[i])/((1+a*h[i])*(1+a*h0[i])) if h[i]<0 and h0[i]<0 else theta[i]-theta0[i]) for i in range(2)]
                residual=sum(mass)+sum(water[i]-w0[i] for i in range(2))-(t1-t0)
                assert abs(residual)<D('2e-14'),(t,residual)
                records.append(dict(begin=str(t0),end=str(t1),event=bool(flag),inventory_cm=str(residual),
                    pressure_begin=list(map(str,h0)),pressure_end=list(map(str,h)),
                    theta_begin=list(map(str,theta0)),theta_end=list(map(str,theta))))
    assert records
    return records


def run():
    profiles={}
    for opt in ('O0','O2'):
        prior='SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip'
        normal=json.loads(sealed(prior,'raw/grown-interval/legacy-FMR/'+opt+'-result.json'))
        half=json.loads(sealed(prior,'raw/grown-cold/'+opt+'-result.json'))
        fine=load(ROOT/'time-refine'/(opt+'-result.json'))
        refused=load(ROOT/'time-refine18'/(opt+'-result.json'))
        candidate=load(ROOT/'time-refine18'/(opt+'-adjacent-candidate.json'))
        assert all(r['returncode']==0 for r in fine['runs'])
        assert all(r['returncode']!=0 for r in refused['runs'])
        endpoints=[endpoint(x) for x in (normal,half,fine)]
        deltas=[]
        for first,second in zip(endpoints,endpoints[1:]):
            deltas.append(dict(closed_day=str(D(second['closed_day'])-D(first['closed_day'])),
                closed_reference=str(D(second['closed_reference'])-D(first['closed_reference'])),
                pressure=[str(D(v)-D(u)) for u,v in zip(first['pressure'],second['pressure'])],
                water=[str(D(v)-D(u)) for u,v in zip(first['water'],second['water'])]))
        files={}
        root=Path(fine['folder'])
        for p in root.rglob('*.bin'):
            data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
            files[p.relative_to(root).as_posix()]=sha(p)
        for k in range(2,5):assert files[f'write/step{k:03d}.bin']==files[f'read/step{k:03d}.bin']
        assert files['write/final.bin']==files['read/final.bin']
        cd=candidate['native'];cr=candidate['reader'];assert cd['returncode']==cr['returncode']!=0
        assert 'composed-not-published' in cd['stderr']
        temporal=[t.split()[1:] for t in cd['stderr'].splitlines() if t.lstrip().startswith('REFINE_ACTUAL_TEMPORAL')]
        assert len(temporal)==2 and float(temporal[-1][2])>1e300
        rows=inventory(fine['runs']+refused['runs']+[cd,cr])
        # Literal full endpoint remains UNSAT; the two-half endpoint has a
        # successful private SAT event. Discrete epochs therefore disagree.
        full=[r for r in rows if float(r['begin'])==1+2**-18 and float(r['end'])==1+2**-17]
        event=[r for r in rows if r['event'] and float(r['begin'])==1+3*2**-19]
        assert full and event and all(D(r['pressure_end'][0])<0 for r in full)
        assert all(D(r['theta_end'][0])==D.from_float(.405) for r in event)
        profiles[opt]=dict(endpoints=endpoints,successive_differences=deltas,files=files,inventory_records=rows,
            candidate_actual_temporal=temporal,full_half_discrete_phase_mismatch=True,
            model_seconds=[r['seconds'] for r in fine['runs']+refused['runs']+[cd,cr]])
        assert max(profiles[opt]['model_seconds'])<20
    for key in ('endpoints','successive_differences','files','candidate_actual_temporal'):
        assert profiles['O0'][key]==profiles['O2'][key],key
    result=dict(status='TARGETED_TIME_REFINEMENT_INCOMPLETE_AT_TRUE_PHASE_MISMATCH',profiles=profiles,
        inventory_scope='Decimal80 independent native retention increments plus both actual macro stocks minus literal external input. Internal exchange cancels; no use of reported residuals. Fresh per-cell independent source oracle for the newly refined histories remains open.',
        time_scope='One/two/four own FMR steps reach the identical physical endpoint; pressure/water changes are small while contact closure time still changes materially. Eight-step current code refuses material work; four-neighbor test-only search composes within17050 but then correctly refuses actual full/half discrete phase disagreement. No temporal convergence order, exact ODE limit, full future-history norm or general application qualification.',
        sentinel='TX external-full-half stores actual terr in transaction_result.temporal_error, not temporal_indicator. Canonical max_temporal_indicator accumulates the unused huge sentinel. Private-body diagnostic captures actual terr without a new query or source/state mutation. No production diagnostic fix in this block.',
        candidate_scope='Four charged neighboring native-time evaluations preserve actual opposite signs, adjacent bracket and every fresh preparation/phase/row/inventory gate. Test-only candidate, not integrated or admitted. Genuine temporal refusal persists in fresh native restart; exact accepted owner/no candidate retained.',
        max_work=20000,route_seconds=20,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_TIME_REFINEMENT_QUALIFICATION.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])
    print(json.dumps(profiles['O0']['successive_differences'],indent=2))


if __name__=='__main__':run()
