"""Read accepted archive bytes; assess16/32/64history against continuum bounds.

No native/model/source invocation. End-state identity alone is not convergence.
"""
import json,hashlib,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import RECORD,sha
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement64-assessment';RAW.mkdir(exist_ok=True)
B=lambda s:D.from_float(float(s))

def one(opt,continuum):
    start=time.monotonic()
    body=sealed('SCIENCE03_ARRIVAL15_RUNTIME_EVIDENCE.zip','raw/arrival15-runtime/'+opt+'-result.json')
    r=json.loads(body);result={};states={};profiles={}
    for n,key in ((16,'reference-16-policy2'),(32,'reference-32-policy2'),(64,'prefix64-64-policy2')):
        runs=[r['runs'][key+'-'+mode] for mode in ('write','read')]
        assert all(t['returncode']==0 and t['seconds']<20 for t in runs)
        values={};closed=[]
        for line in runs[0]['stdout'].splitlines():
            t=line.split()
            if t and t[0]=='ARRIVAL_FMR_STATE':values[B(t[1])]=list(map(B,t[2:]))
            if t and t[0]=='ARRIVAL_FMR_CLOSED' and t[1]=='1':closed.append(tuple(map(B,t[4:6])))
        assert len(values)==n and closed and all(c==closed[0] for c in closed)
        states[n]=values;clock,reference=closed[0];L,U=map(D,continuum['padded_interval_days']);elapsed=clock-1
        assert elapsed>U
        profiles[n]=dict(nominal_proposals=n,nominal_dt_days=str(D(2)**-15/n),arrival=str(clock),elapsed=str(elapsed),
            closed_reference=str(reference),continuum_distance_interval=list(map(str,(elapsed-U,elapsed-L))),
            final_pressure=list(map(str,values[max(values)][:2])),final_stock=list(map(str,values[max(values)][2:])),
            final_native_sha256=r['cases'][key]['final_sha256'])
    L,U=map(D,continuum['padded_interval_days']);pairs=[]
    for a,b in ((16,32),(32,64)):
        ta=D(profiles[a]['elapsed']);tb=D(profiles[b]['elapsed']);assert ta>tb>U
        orders=[((ta-x)/(tb-x)).ln()/D(2).ln() for x in (L,U)]
        comparisons=[]
        for t in sorted(states[a]):
            pa,pb=states[a][t],states[b][t]
            comparisons.append(dict(day=str(t),head_inf_cm=str(max(abs(pa[i]-pb[i]) for i in range(2))),
                stock_inf_cm=str(max(abs(pa[i]-pb[i]) for i in range(2,4))),both_prearrival=t<min(B(profiles[a]['arrival']),B(profiles[b]['arrival']))))
        pairs.append(dict(coarse=a,fine=b,closure_shift_days=str(tb-ta),continuum_conditioned_observed_order=list(map(str,orders)),common_accepted_states=comparisons,
            max_common_head_difference_cm=str(max(D(c['head_inf_cm']) for c in comparisons)),
            max_common_stock_difference_cm=str(max(D(c['stock_inf_cm']) for c in comparisons))))
    d1=D(profiles[16]['elapsed'])-D(profiles[32]['elapsed']);d2=D(profiles[32]['elapsed'])-D(profiles[64]['elapsed'])
    observed=(d1/d2).ln()/D(2).ln();extrapolated=D(profiles[64]['elapsed'])-d2
    seconds=time.monotonic()-start;assert seconds<20
    return dict(archive_input_sha256=hashlib.sha256(body).hexdigest(),profiles=profiles,pairs=pairs,
        three_mesh_difference_observed_order=str(observed),formal_first_order_extrapolation_days=str(extrapolated),
        extrapolation_distance_above_continuum_upper=str(extrapolated-U),seconds=seconds)

def run():
    proofbytes=sealed('SCIENCE03_SATURATED_REMAINDER_EVIDENCE.zip','raw/continuum-envelope.json')
    continuum=json.loads(proofbytes)
    with localcontext() as c:
        c.prec=100;profiles={o:one(o,continuum) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');a.pop('archive_input_sha256');b.pop('archive_input_sha256');assert a==b
    result=dict(status='FIXED16_32_64_TIME_HISTORY_PROGRESS_MEASURED_CONTINUUM_ADMISSION_STILL_OPEN',profiles=profiles,
        continuum_archive='SCIENCE03_SATURATED_REMAINDER_EVIDENCE.zip',continuum_body_sha256=hashlib.sha256(proofbytes).hexdigest(),
        continuum_padded_arrival_interval_days=continuum['padded_interval_days'],continuum_law=continuum['law'],
        interpretation='Closure delay decreases and observed ratios approach first order, but64still lies outside the independent continuum arrival interval. Nearidentical saturated endpoint heads/stocks do not certify pre-event history or clock convergence. Three meshes and a Richardson estimate do not prove asymptotic order/global error or replace a future-history norm.',
        physical_scope='Same source-free2cell/Ksat1/rational-retention/oneCP/fixedgeometryfixture, initialh=-0.5, macroinflow1, positive8source/24fluxrules and pointwise max(Phi,Darcy) with moisture factor retained. The independent analytic continuum envelope is historical and its source hashes remain historical identities; implementation optimizations do not change this physical law. Conditional symbolic/Decimal comparison, not IEEE or originalfield proof.',
        next='Select at most one128proposal refinement of the same original start/end and existing source/flux rules, O0/O2 and ownfirststepcold, under unchanged20000/64/256/20seconds. Its longer pre-event history may exhaust the existing quadratic birth-slope preparation; retain genuine refusal and diagnose only its actual paid source frontier. No capraise, wider solver campaign, endpoint-only convergence claim or original field launch.',
        production_changed=False,native_or_source_invocations=0,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    (RECORD/'SCIENCE03_REFINEMENT64_ASSESSMENT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status']);print('64distance',a['profiles'][64]['continuum_distance_interval'],'order',a['three_mesh_difference_observed_order'])

if __name__=='__main__':run()
