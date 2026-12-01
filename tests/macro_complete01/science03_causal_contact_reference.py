"""Independent continuous-time reference for the prior three-root point model.

This changes temporal integration explicitly. Its event end state is NOT
accepted by relabeling the original single-step backward-Euler residual.
It is a hydraulic reference, not a coupled moving-history SWAP provider.
"""
from dataclasses import dataclass,asdict,replace
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path
import time

REPO=Path(__file__).resolve().parents[2]
RECORD=REPO/'integration/macro-complete01'
resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
RAW=Path(resources['O0']['path']).parent/'science03-moving-contact/causal-reference'
MS=.4;M0=.390001;TOTAL=.43;CM=.001;AREA=.02;KAPPA=.1;HS=1.0;C=.067;B=1+CM/AREA;CAPACITY=.06

@dataclass(frozen=True)
class State:
    time:float=0.0
    matrix:float=M0
    macro:float=TOTAL-M0
    cumulative_exchange:float=0.0

def rate(matrix):
    if matrix>=MS:return 0.0
    x=(MS-matrix)/CM
    return KAPPA*(1-C*math.sqrt(x))*(HS+B*x)

def primitive(u):
    denominator=B+C*C*HS
    return 2*CM/(KAPPA*denominator)*(-math.log1p(-C*u)+.5*math.log1p(B*u*u/HS)-C*math.sqrt(HS/B)*math.atan(u*math.sqrt(B/HS)))

def advance(old,end,budget=64):
    if not end>old.time:raise ValueError('Time order')
    duration=end-old.time
    if old.matrix==MS:
        return replace(old,time=end),{'event':False,'integrated_exchange':0.0,'iterations':0}
    x=(MS-old.matrix)/CM;u0=math.sqrt(x);remaining=primitive(u0)
    if duration>=remaining:
        matrix=MS;event=True;iterations=0
    else:
        target=remaining-duration;lo=0.0;hi=u0;solution=None
        for iterations in range(1,budget+1):
            mid=(lo+hi)/2;residual=primitive(mid)-target
            if abs(residual)<1e-15:
                solution=mid;break
            if residual>0:hi=mid
            else:lo=mid
        if solution is None:raise RuntimeError('Declared causal-reference work limit')
        matrix=MS-CM*solution*solution;event=False
    amount=matrix-old.matrix
    state=State(end,matrix,TOTAL-matrix,old.cumulative_exchange+amount)
    assert 0<=state.macro<=CAPACITY and M0<=state.matrix<=MS
    assert abs(state.matrix+state.macro-TOTAL)<1e-15
    assert abs(state.cumulative_exchange-(state.matrix-M0))<1e-15
    return state,{'event':event,'event_time':old.time+remaining if event else None,'integrated_exchange':amount,'iterations':iterations}

def pressure(state):return HS if state.matrix==MS else (state.matrix-MS)/CM

def native(state):
    body=json.dumps({'schema':'S3C00001','physics':[MS,M0,TOTAL,CM,AREA,KAPPA,HS,C,CAPACITY],'state':asdict(state)},sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    return b'S3C00001'+hashlib.sha256(body).digest()+body

def restore(payload):
    if payload[:8]!=b'S3C00001' or hashlib.sha256(payload[40:]).digest()!=payload[8:40]:raise ValueError('Causal reference native')
    item=json.loads(payload[40:])
    if item['physics']!=[MS,M0,TOTAL,CM,AREA,KAPPA,HS,C,CAPACITY]:raise ValueError('Causal physical identity')
    s=State(**item['state'])
    if not all(math.isfinite(x) for x in asdict(s).values()):raise ValueError('Nonfinite causal state')
    if not(0<=s.macro<=CAPACITY and M0<=s.matrix<=MS and s.time>=0):raise ValueError('Causal state bounds')
    if abs(s.matrix+s.macro-TOTAL)>1e-15 or abs(s.cumulative_exchange-(s.matrix-M0))>1e-15:raise ValueError('Causal mass ledger')
    return s

def euler(n):
    m=M0;dt=.1/n;event=None;mass_error=0.0
    for j in range(n):
        if m==MS:continue
        q=rate(m);amount=min(q*dt,MS-m)
        if amount==MS-m:
            event=j*dt+(MS-m)/q;m=MS
        else:m+=amount
        w=TOTAL-m;mass_error=max(mass_error,abs(m+w-TOTAL))
    return {'steps':n,'event_time':event,'matrix':m,'macro':TOTAL-m,'max_mass_error':mass_error}

def run():
    start=time.monotonic();RAW.mkdir(exist_ok=True)
    initial=State();hit=primitive(math.sqrt((MS-M0)/CM));trajectories=[]
    for end in (.001,.005,.01,.02,.025,.03,.05,.1):
        state,info=advance(initial,end)
        trajectories.append({'state':asdict(state),'pressure':pressure(state),'event_info':info})
    direct,info=advance(initial,.1);assert direct.matrix==MS and 0<hit<.1
    for n in (4,16,64):
        split=initial
        for j in range(n):split,_=advance(split,.1*(j+1)/n)
        assert abs(split.matrix-direct.matrix)<1e-15 and abs(split.macro-direct.macro)<1e-15
    warm,_=advance(initial,.005);checkpoint=native(warm);cold=restore(checkpoint)
    for end in (.01,.02,.03,.05,.1):warm,_=advance(warm,end);cold,_=advance(cold,end)
    assert native(warm)==native(cold)
    (RAW/'checkpoint.bin').write_bytes(checkpoint);(RAW/'warm.bin').write_bytes(native(warm));(RAW/'cold.bin').write_bytes(native(cold))
    before=native(initial)
    try:advance(initial,.001,budget=1)
    except RuntimeError as error:rejection=str(error)
    else:raise AssertionError('Expected work-limit refusal')
    assert native(initial)==before
    retry,_=advance(initial,.0005);small,_=advance(restore(before),.0005);assert native(retry)==native(small)
    for name,payload in [('before',before),('after',native(initial)),('retry',native(retry)),('direct-small',native(small))]:(RAW/(name+'.bin')).write_bytes(payload)
    altered=replace(restore(checkpoint),matrix=restore(checkpoint).matrix+.0001,macro=restore(checkpoint).macro-.0001,cumulative_exchange=restore(checkpoint).cumulative_exchange+.0001)
    regular,_=advance(restore(checkpoint),.006);changed,_=advance(altered,.006)
    assert abs(changed.matrix-regular.matrix)>.00001
    explicit=[euler(n) for n in (1024,2048,4096,8192,16384)]
    errors=[abs(x['event_time']-hit) for x in explicit]
    assert all(a>b for a,b in zip(errors,errors[1:])) and 1.8<errors[-2]/errors[-1]<2.2
    # Exact rational bounds: the supplied nonlinear-history candidate remains
    # Darcy-dominant over age1..1.1 and this theta range, before saturation.
    darcy_lower=F(1,10)*(1-F(67,1000)*4)
    phi_upper=F(2,5)*F(3,10)*F(3,4)/2
    assert darcy_lower>phi_upper
    old_roots=json.loads((RECORD/'SCIENCE03_MULTIROOT.json').read_text())['candidates']
    report={'scope':'Continuous-time, Darcy-dominant, constant-conductivity manufactured point model underlying the earlier three-root limit. Explicit saturation event; no incoming forcing, no full Richards or original day66 run.','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'saturation_time_days':hit,'causal_end_state':asdict(direct),'causal_end_pressure_cm':pressure(direct),'end_flux_cm_day':rate(direct.matrix),'original_one_step_endpoint_BE_residual_cm':direct.matrix-M0-.1*rate(direct.matrix),'meaning':'Integrated transfer is Ms-M0. After the finite saturation event the incompressible cell has zero further storage gain, so its pressure equals the wet-pore pressure and exchange stops. The physical end pressure is1cm, not the positive BE root0.0001cm. This event integrator has a different discrete residual and MUST NOT be accepted as a pass of the old one-step residual.','prior_step_roots':old_roots,'trajectory_samples':trajectories,'independent_explicit_Euler':explicit,'event_time_errors':errors,'last_error_ratio':errors[-2]/errors[-1],'fixed_contact_history_bound':{'assumed_contact_age_days':[1,1.1],'initial_S0_upper':'1/10','theoretical_theta_upper':'11/250','theta_deficit_upper':'1/100','sorption_rate_upper_exact':str(phi_upper),'Darcy_rate_lower_exact':str(darcy_lower),'proof':'sqrt(x)<=4 for initial x<10, hence multiplier>=1-.067*4. Initial S0<.1; sqrt(age)<1.1 gives b<.044. (theta_deficit+b)/.1<.54<(3/4)^2. With age>=1, instantaneous sorption<.045 while Darcy>.0732 before saturation.','limitation':'Bound validates dominance for the declared history/point problem; this code does not integrate the moving-history component with the hydraulic reference.'},'prototype_native_exact':True,'native_scope':'S3C00001 hydraulic reference only, separate from S3H00001 history and production S5MAC006','state_perturbation_changes_continuation':True,'work_limit_rejection':rejection,'retry_exact':True,'limitations':['Explicit changed time integrator, not a new default','New moving-history component currently freezes supplied theta/Darcy per contact segment; general time-varying coupled flux/history integration still needs a defined common proposal','No causal branch-selection rule is yet qualified for the original112-head operator'],'seconds':time.monotonic()-start}
    assert report['seconds']<20
    (RECORD/'SCIENCE03_CAUSAL_CONTACT_REFERENCE.json').write_text(json.dumps(report,indent=2)+'\n')
    (RAW/'euler.json').write_text(json.dumps(explicit,indent=2))
    print(json.dumps({'saturation_time':hit,'end_pressure':pressure(direct),'BE_residual':report['original_one_step_endpoint_BE_residual_cm'],'Euler_error_ratio':report['last_error_ratio'],'seconds':report['seconds']}))

if __name__=='__main__':run()
