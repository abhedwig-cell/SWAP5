"""Bounded numerical composition controls; not validated root admission."""
from dataclasses import asdict
import json
from pathlib import Path
import sys
import time
from science03_original_soil import Soil
from science03_unified_contact import Model
from science03_coupled_path import Store,Policy,WorkLimit
from run_science03_common_contact_reference import SOILS,RAW as PREVIOUS
from run_science03 import RECORD,command,sha

RAW=PREVIOUS.parent/'unified-contact';RAW.mkdir(exist_ok=True)


def child(opt,n,mode,rule,basis='source_bulk'):
    begin=time.monotonic()
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    def owner():
        soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
        if mode=='pure':return Model(soil,calibration,False,False,0.,((.35,.05),),rule,basis)
        return Model(soil,calibration,True,True,.001,((.1,.05),(.25,0.)),rule,basis)
    model=owner();store=Store(model);trace=[];cold=None;checkpoint=None;rejection=None;controls=[]
    phases=((0.,.3),) if mode=='pure' else ((0.,.1),(.1,.2))
    label=opt+'-N'+str(n)+'-'+mode+'-'+rule
    if basis!='source_bulk':label+='-'+basis
    for phase,(start,stop) in enumerate(phases):
        for k in range(1,n+1):
            end=stop if k==n else start+(stop-start)*k/n
            old=store.state;before=model.native(old)
            try:proposal=store.propose(end)
            except WorkLimit as exc:
                (RAW/(label+'-failure.bin')).write_bytes(before)
                (RAW/(label+'-failure.json')).write_text(json.dumps(dict(old=asdict(old),end=end,
                    failure=str(exc),root_trace=getattr(exc,'root_trace',[]),prior_trace=trace),indent=2)+'\n')
                raise
            info=proposal.diagnostics
            if rejection is None and k==max(2,n//2):
                cap=max(1,info['work_evaluations']//2)
                try:store.propose(end,Policy(max_evaluations=cap))
                except WorkLimit as exc:failure=str(exc)
                else:raise AssertionError('Expected genuine active work refusal')
                assert model.native(store.state)==before
                smaller=old.time+(end-old.time)/2
                retry=store.propose(smaller);fresh=owner();direct=Store(fresh,fresh.restore(before)).propose(smaller)
                assert model.native(retry.state)==fresh.native(direct.state)
                store.reject(retry)
                assert model.native(store.state)==before
                try:store.commit(retry)
                except ValueError:pass
                else:raise AssertionError('Rejected unified token replayed')
                rejection=dict(time=old.time,cap=cap,full_work=info['work_evaluations'],active_profiles=len(old.cohorts),failure=failure,
                               old_state_unchanged=True,direct_smaller_retry_exact=True,replay_refused=True)
                (RAW/(label+'-refused.bin')).write_bytes(before)
                (RAW/(label+'-retry.bin')).write_bytes(model.native(retry.state))
                (RAW/(label+'-direct.bin')).write_bytes(fresh.native(direct.state))
            if n==4 and (old.time==0. or (mode=='pulse' and phase==1 and k==1)):
                other,diagnostic=model.advance(old,end,solver='bisection')
                difference=max(abs(getattr(other,key)-getattr(proposal.state,key)) for key in ('matrix','macro','reference','level'))
                assert difference<1e-11
                controls.append(dict(time=old.time,max_physical_state_difference=difference,
                                     ridders_work=info['work_evaluations'],bisection_work=diagnostic['work_evaluations']))
            store.commit(proposal)
            if cold is not None:
                q=cold.propose(end);cold.commit(q)
                assert model.native(store.state)==cold.model.native(cold.state)
            if checkpoint is None and ((mode=='pure' and k==n//2) or (mode=='pulse' and phase==0 and k==n)):
                checkpoint=model.native(store.state);fresh=owner();cold=Store(fresh,fresh.restore(checkpoint))
            trace.append(dict(state=asdict(store.state),info=info,
                              mean_compensation_invariant=store.state.theta-model.theta0-store.state.reference))
    final=model.native(store.state);fresh=owner();restored=fresh.restore(final)
    extension=store.state.time+(phases[-1][1]-phases[-1][0])/n/4
    warm=Store(model,store.state);cold_final=Store(fresh,restored)
    a=warm.propose(extension);b=cold_final.propose(extension);warm.commit(a);cold_final.commit(b)
    assert model.native(warm.state)==fresh.native(cold_final.state)
    for suffix,data in (('',final),('-checkpoint',checkpoint),('-extension',model.native(warm.state))):
        (RAW/(label+suffix+'.bin')).write_bytes(data)
    corrupted=bytearray(final);corrupted[-1]^=1
    try:model.restore(bytes(corrupted))
    except ValueError:pass
    else:raise AssertionError('Corrupt unified native accepted')
    wrong=owner();wrong.vertical+=.001
    try:wrong.restore(final)
    except ValueError:pass
    else:raise AssertionError('Wrong unified physics restored')
    other_basis=owner();other_basis.lateral_basis='intrinsic' if basis=='source_bulk' else 'source_bulk'
    try:other_basis.restore(final)
    except ValueError:pass
    else:raise AssertionError('Foreign lateral conductivity basis restored')
    assert any(x['state']['level']>0 for x in trace)
    if mode=='pulse':
        assert any(a['state']['level']>b['state']['level'] for a,b in zip(trace,trace[1:]))
        assert any(len(x['info']['path_segments'])>1 for x in trace)
        assert trace[-1]['state']['capacity']==.05
    else:assert max(abs(x['mean_compensation_invariant']) for x in trace)<2e-13
    report=dict(optimization=opt,n=n,mode=mode,temporal_rule=rule,lateral_basis=basis,seconds=time.monotonic()-begin,
                final=asdict(store.state),native_sha256=sha(RAW/(label+'.bin')),trace=trace,rejection=rejection,
                solver_controls=controls,own_cold_followup_exact=True,own_final_cold_extension_exact=True,
                wrong_physics_and_corrupt_native_refused=True,
                scope='One unsaturated original layer1 control cell, continuous material birth/death history, fixed-reference common counter, native hydraulic/Darcy feedback and dynamic normal-shrink geometry for pulse case. Pure rigid/Darcy-off comparison limit. Numerical composition only; validated global root count and original full profile unqualified.')
    (RAW/(label+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('trace','final')}))


if __name__=='__main__':
    if sys.argv[1]=='child':child(sys.argv[2],int(sys.argv[3]),sys.argv[4],sys.argv[5],*(sys.argv[6:7]))
    else:
        result=command([sys.executable,'-B',Path(__file__).resolve(),'child',*sys.argv[1:]],RAW)
        (RAW/('-'.join(sys.argv[1:])+'-route.json')).write_text(json.dumps(result,indent=2)+'\n')
        assert result['returncode']==0,result
        print(result['stdout'])
