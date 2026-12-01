"""Analytic, transaction and native qualification of experimental wall memory."""
from dataclasses import asdict,replace
from decimal import Decimal as D,localcontext
import hashlib
import json
import math
from pathlib import Path
import time
from science03_contact_memory import Parameters,Wall,Problem,Patch,Trial,Store,native,restore

REPO=Path(__file__).resolve().parents[2]
RECORD=REPO/'integration/macro-complete01'
resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
RAW=Path(resources['O0']['path']).parent/'science03-moving-contact'

def problem(n=1,kind='fixed',parameters=None):
    walls=[]
    for j in range(n):
        x=(j+.5)/n
        contacts={'fixed':((0.0,2.0),),'wetting':((x,2.0),),'drying':((0.0,1.0-x),),'pulse':((0.0,.25),(.5,2.0))}[kind]
        walls.append(Wall(x,1.0/n,contacts))
    return Problem(parameters or Parameters(),tuple(walls))

def analytic(p,theta=.3,age=1.0,theta_sqrt_rate=0.0,spatial_mean=False):
    # Independent high-precision integration of the declared continuous law.
    with localcontext() as c:
        c.prec=60
        ts,tr,sm,alpha,g,depth=[D(str(v)) for v in asdict(p).values()]
        deficit=ts-D(str(theta));contrast=ts-tr;a=D(str(age))
        initial=sm*(deficit/contrast)**alpha;b=g*initial-D(str(theta_sqrt_rate));power=alpha+1
        coefficient=depth*g*sm/(b*contrast**alpha*power)
        v=deficit+b*a.sqrt()
        if spatial_mean:
            integral=2/(b*b)*((v**(power+2)-deficit**(power+2))/(power+2)-deficit*(v**(power+1)-deficit**(power+1))/(power+1))
            return float(coefficient*(integral-deficit**power*a)/a)
        return float(coefficient*(v**power-deficit**power))

def trajectory(model,n,theta=lambda t:.3,darcy=0.0,allowance=math.inf,label=None,actual_fraction=1.0):
    start=time.monotonic();store=Store(model);rows=[];max_balance=0.0
    def wet_fraction(t):return sum(w.weight for w in model.walls if any(on<=t<off for on,off in w.contacts))
    for j in range(n):
        t0=j/n;t1=(j+1)/n;trial=Trial(t1,theta(t0),theta(t1),darcy)
        proposal=store.propose(trial);accepted=min(actual_fraction*proposal.potential_cm,allowance)
        ledger=store.commit(proposal,accepted,trial)
        # Explicit prescribed reservoirs: signed sources hold theta and wet area.
        m0,m1=theta(t0)*model.parameters.depth,theta(t1)*model.parameters.depth
        w0,w1=.2*wet_fraction(t0),.2*wet_fraction(t1)
        external_matrix=m1-m0-ledger['matrix_increment_cm']
        external_macro=w1-w0-ledger['macro_increment_cm']
        error=(m1+w1)-(m0+w0)-external_matrix-external_macro
        max_balance=max(max_balance,abs(error))
        assert ledger['matrix_increment_cm']+ledger['macro_increment_cm']==0
        rows.append({'time':t1,'actual':accepted,'theoretical':proposal.theoretical_cm,'sorption':proposal.sorption_cm,'exchange_potential':proposal.potential_cm,'external_matrix':external_matrix,'external_macro':external_macro,'reservoir_inventory_error':error})
    seconds=time.monotonic()-start
    assert max_balance<2e-14 and seconds<20
    if label:
        folder=RAW/label;folder.mkdir(exist_ok=True)
        (folder/'trace.json').write_text(json.dumps(rows,indent=2));(folder/'final.bin').write_bytes(native(store.state,model))
    return store,seconds,max_balance

def refuses(operation,store):
    before=native(store.state,store.problem)
    try:operation()
    except (ValueError,TypeError) as error:
        assert native(store.state,store.problem)==before
        return str(error)
    raise AssertionError('Expected refusal')

def run():
    batch_start=time.monotonic()
    RAW.mkdir(exist_ok=True);p=Parameters();report={'scope':'Experimental history-only component. Prescribed fixed material-wall events and trial theta; explicit reservoir ledgers, not a closed coupled Richards/macro model.','source_sha256':hashlib.sha256(Path(__file__).with_name('science03_contact_memory.py').read_bytes()).hexdigest()}
    exact=analytic(p);fixed=[]
    for n in (1,8,64):
        s,seconds,balance=trajectory(problem(),n,label='fixed-'+str(n))
        error=abs(s.state.cumulative_actual_cm-exact);assert error<2e-13
        fixed.append({'steps':n,'actual':s.state.cumulative_actual_cm,'analytic':exact,'error':error,'seconds':seconds,'max_reservoir_balance_error':balance})
    report['constant_theta_nonlinear_reference']=fixed
    alpha_controls=[]
    for alpha in (0.0,.25,.75,1.0):
        props=replace(p,alpha=alpha);s,_,_=trajectory(problem(parameters=props),8,label='alpha-'+str(alpha))
        target=analytic(props);error=abs(s.state.cumulative_actual_cm-target);assert error<2e-13
        alpha_controls.append({'alpha':alpha,'actual':s.state.cumulative_actual_cm,'analytic':target,'error':error})
    report['alpha_controls']=alpha_controls
    variable=[];exact_variable=analytic(p,theta_sqrt_rate=.01)
    for n in (8,16,32,64,128,256,512,1024,2048,4096):
        s,seconds,balance=trajectory(problem(),n,theta=lambda t:.3+.01*math.sqrt(t),label='variable-'+str(n))
        variable.append({'steps':n,'actual':s.state.cumulative_actual_cm,'analytic':exact_variable,'error':abs(s.state.cumulative_actual_cm-exact_variable),'seconds':seconds})
    assert all(a['error']>b['error'] for a,b in zip(variable,variable[1:]))
    assert variable[-1]['error']<2e-6
    report['variable_theta_time_refinement']=variable
    spatial=[];exact_mean=analytic(p,spatial_mean=True)
    for n in (4,8,16,32,64,128):
        for kind in ('wetting','drying'):
            s,seconds,balance=trajectory(problem(n,kind),1,label=kind+'-'+str(n))
            spatial.append({'patches':n,'kind':kind,'actual':s.state.cumulative_actual_cm,'analytic_spatial_mean':exact_mean,'error':abs(s.state.cumulative_actual_cm-exact_mean),'final_wet':sum(x.wet for x in s.state.patches),'seconds':seconds})
            assert sum(x.wet for x in s.state.patches)==(n if kind=='wetting' else 0)
    for kind in ('wetting','drying'):
        seq=[x['error'] for x in spatial if x['kind']==kind];assert all(a>b for a,b in zip(seq,seq[1:]))
    report['moving_wall_spatial_refinement']=spatial
    partial_max=[]
    for n in (4,8,16,32,64,128):
        s,_,_=trajectory(problem(n,'wetting'),1,darcy=.08,actual_fraction=.5,label='wetting-max-'+str(n))
        assert s.state.cumulative_actual_cm==.5*s.state.cumulative_exchange_potential_cm
        partial_max.append({'patches':n,'actual':s.state.cumulative_actual_cm,'potential':s.state.cumulative_exchange_potential_cm})
    report['partial_wall_nonlinear_max']=partial_max
    unlimited,_,_=trajectory(problem(),16,darcy=1.0,label='darcy-unlimited')
    blocked,_,_=trajectory(problem(),16,darcy=1.0,allowance=0.0,label='zero-actual-allowance')
    assert unlimited.state.patches==blocked.state.patches
    assert blocked.state.cumulative_actual_cm==0 and unlimited.state.cumulative_actual_cm>1
    assert all(x.age==1 for x in blocked.state.patches)
    report['darcy_and_stock_allowance']={'identical_patch_history':True,'contact_age':blocked.state.patches[0].age,'theoretical_cm':blocked.state.cumulative_theoretical_cm,'blocked_actual_cm':0.0,'unlimited_actual_cm':unlimited.state.cumulative_actual_cm,'meaning':'Same prescribed wet contact. Actual allowance is supplied by the outer owner; this does not qualify a new hydraulic stock limiter.'}
    alpha0=replace(p,alpha=0.0,smax=.5)
    s,_,_=trajectory(problem(parameters=alpha0),16,darcy=.27,label='alpha0-max')
    expected=.27+.2*.2/(4*.27)
    assert abs(s.state.cumulative_actual_cm-expected)<1e-13
    report['alpha0_instantaneous_max']={'actual':s.state.cumulative_actual_cm,'analytic':expected,'contact_age':s.state.patches[0].age}
    s,_,_=trajectory(problem(),16,darcy=.08,label='max-nonlinear')
    report['nonlinear_instantaneous_max']={'actual':s.state.cumulative_actual_cm,'final_age':s.state.patches[0].age}
    model=problem(8,'pulse');warm=Store(model)
    for j in range(4):
        trial=Trial((j+1)/16,.3,.3);proposal=warm.propose(trial);warm.commit(proposal,proposal.potential_cm,trial)
    boundary=native(warm.state,model);assert not any(x.wet for x in warm.state.patches)
    cold=Store(model,restore(boundary,model));(RAW/'dry-boundary.bin').write_bytes(boundary)
    for j in range(4,16):
        trial=Trial((j+1)/16,.3,.3)
        for store in (warm,cold):
            proposal=store.propose(trial);store.commit(proposal,proposal.potential_cm,trial)
    assert native(warm.state,model)==native(cold.state,model)
    expected_pulse=analytic(p,age=.25)+analytic(p,age=.5)
    assert abs(warm.state.cumulative_actual_cm-expected_pulse)<2e-13
    assert all(x.age==.5 for x in warm.state.patches)
    (RAW/'warm-final.bin').write_bytes(native(warm.state,model));(RAW/'cold-final.bin').write_bytes(native(cold.state,model))
    report['wet_dry_wet_native']={'exact_payload':True,'checkpoint_time':.25,'final_age':.5,'actual':warm.state.cumulative_actual_cm,'analytic':expected_pulse,'format':'S3H00001 history only, not S5MAC006'}
    mixed_model=problem(32,'wetting');mixed=Store(mixed_model)
    for j in range(16):
        trial=Trial((j+1)/32,.3,.3,.08);proposal=mixed.propose(trial);mixed.commit(proposal,.5*proposal.potential_cm,trial)
    midpoint=native(mixed.state,mixed_model);assert sum(s.wet for s in mixed.state.patches)==16
    restored=Store(mixed_model,restore(midpoint,mixed_model));(RAW/'moving-midpoint.bin').write_bytes(midpoint)
    for j in range(16,32):
        trial=Trial((j+1)/32,.3,.3,.08)
        for owner in (mixed,restored):
            proposal=owner.propose(trial);owner.commit(proposal,.5*proposal.potential_cm,trial)
    assert native(mixed.state,mixed_model)==native(restored.state,mixed_model)
    assert len({s.age for s in mixed.state.patches})==32
    (RAW/'moving-warm.bin').write_bytes(native(mixed.state,mixed_model));(RAW/'moving-cold.bin').write_bytes(native(restored.state,mixed_model))
    report['moving_wall_native']={'exact_payload':True,'midpoint_wet_patches':16,'final_distinct_ages':32,'actual_fraction':.5,'contact_memory_not_averaged':True}
    model=problem(4,'wetting');store=Store(model);trial=Trial(.75,.3,.3,.08)
    before=native(store.state,model);proposal=store.propose(trial)
    assert proposal.potential_cm>0 and proposal.theoretical_cm>0
    store.reject(proposal,trial);assert native(store.state,model)==before
    rejected_error=refuses(lambda:store.commit(proposal,0.0,trial),store)
    fresh=store.propose(trial);assert fresh.sequence!=proposal.sequence
    store.reject(fresh,trial)
    replay=Store(model,restore(before,model));first=replay.propose(trial);replay.reject(first,trial)
    second=replay.propose(trial);replay.commit(second,0.0,trial)
    ordinary=Store(model,restore(before,model));q=ordinary.propose(trial);ordinary.commit(q,0.0,trial)
    assert native(replay.state,model)==native(ordinary.state,model)
    (RAW/'same-trial-retry.bin').write_bytes(native(replay.state,model));(RAW/'same-trial-direct.bin').write_bytes(native(ordinary.state,model))
    (RAW/'rejection-before.bin').write_bytes(before);(RAW/'rejection-after.bin').write_bytes(native(store.state,model))
    small=Trial(.5,.3,.3,.08);retry=store.propose(small);store.commit(retry,retry.potential_cm,small)
    direct=Store(model,restore(before,model));q=direct.propose(small);direct.commit(q,q.potential_cm,small)
    assert native(store.state,model)==native(direct.state,model)
    (RAW/'retry.bin').write_bytes(native(store.state,model));(RAW/'direct-small.bin').write_bytes(native(direct.state,model))
    refusals={'explicitly_rejected_token':rejected_error}
    refusals['stale']=refuses(lambda:store.commit(proposal,0.0,trial),store)
    next_trial=Trial(1.0,.3,.3,.08);proposal=store.propose(next_trial)
    refusals['wrong_input']=refuses(lambda:store.commit(proposal,0.0,replace(next_trial,theta_end=.31)),store)
    refusals['over_allowance']=refuses(lambda:store.commit(proposal,proposal.potential_cm+1,next_trial),store)
    altered=replace(proposal,candidate=replace(proposal.candidate,cumulative_theoretical_cm=0.0))
    refusals['altered']=refuses(lambda:store.commit(altered,0.0,next_trial),store)
    foreign=Store(model,store.state)
    refusals['foreign']=refuses(lambda:foreign.commit(proposal,0.0,next_trial),foreign)
    payload=native(store.state,model);bad=bytearray(payload);bad[-2]^=1
    refusals['checksum']=refuses(lambda:restore(bytes(bad),model),store)
    refusals['foreign_physics']=refuses(lambda:restore(payload,replace(model,parameters=replace(p,alpha=.25))),store)
    document=json.loads(payload[40:]);document['state']['patches'][0]['age']=-1.0
    body=json.dumps(document,sort_keys=True,separators=(',',':'),allow_nan=False).encode();bad_native=b'S3H00001'+hashlib.sha256(body).digest()+body
    refusals['invalid_history']=refuses(lambda:restore(bad_native,model),store)
    different=replace(model,walls=tuple(replace(w,contacts=((0.0,2.0),)) for w in model.walls))
    refusals['foreign_contact_layout']=refuses(lambda:restore(payload,different),store)
    report['transactions']={'completed_trial_refused_without_commit':True,'direct_small_exact':True,'fresh_identical_trial_after_rejection_exact':True,'scope':'Explicit outer transaction rejection, not a naturally refusing original hydraulic solve.','refusals':refusals}
    phase=Store(problem());q=Trial(.5,.3,.3)
    proposed=phase.propose(q);phase.commit(proposed,0.0,q)
    q=Trial(1.0,.3,.4,.08,False);proposed=phase.propose(q);phase.commit(proposed,0.0,q)
    assert phase.state.patches[0].age==1.0 and phase.state.patches[0].theoretical_theta==p.wall_to_matrix*phase.state.patches[0].initial_sorptivity
    assert proposed.sorption_cm==0.0 and proposed.theoretical_cm>0
    (RAW/'saturated-wet-contact.bin').write_bytes(native(phase.state,phase.problem))
    report['saturated_matrix_wet_wall']={'age_continues':True,'sorption_masked':True,'theoretical_reference_continues':True,'meaning':'Declared wet-contact memory semantics. It is not a qualified replacement for all original saturation/history regimes.'}
    (RAW/'refusals.json').write_text(json.dumps(refusals,indent=2))
    report['theory_note']='Under this fixed geometry and constant event S0, b=gamma*S0*sqrt(age) is mathematically reconstructible. It is serialized and strictly validated; changing the material-wall mapping is not qualified.'
    report['limitations']=['History only; matrix/macro stocks and full pressure vectors remain outer-owner state','Supplied outgoing Darcy and allowance; no incoming exchange or full original active-stock branch','Fixed material patches and wall-to-matrix ratio; no shrinkage/remeshing','Python implementation has independent analytic/Fortran reference controls; no production Fortran integration claim','No day65/66 or481day model run or graph-state promotion']
    report['seconds']=time.monotonic()-batch_start;assert report['seconds']<20
    (RECORD/'SCIENCE03_MOVING_CONTACT_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'fixed_error':max(x['error'] for x in fixed),'variable_last_error':variable[-1]['error'],'moving_last_error':spatial[-1]['error'],'native_exact':True,'refusals':len(refusals)}),flush=True)

if __name__=='__main__':run()
