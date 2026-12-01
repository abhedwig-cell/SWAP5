"""Selected one-owner first saturation and both dry-wall laws, twenty-second routes."""
from dataclasses import asdict
import json
from pathlib import Path
import sys
import time
from science03_original_soil import Soil
from science03_unified_phase import PhaseModel
from science03_saturation_ray import SaturationRay
from science03_coupled_path import Store,Policy,WorkLimit
from run_science03_common_contact_reference import SOILS
from run_science03_unified_contact import RAW as PREVIOUS
from run_science03_geometry import RES
from run_science03 import RECORD,COMPILER,command,sha

RAW=PREVIOUS.parent/'unified-phase';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-unified-phase-reference';folder.mkdir(exist_ok=False)
    source=Path(__file__).with_name('science03_phase_reference.f90')
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    r=command([COMPILER,*flags,source,'-o',folder/'probe.exe'],folder)
    record=dict(command=r,source=str(source),source_sha256=sha(source),compiler_sha256=sha(COMPILER),flags=flags)
    (folder/'BUILD.json').write_text(json.dumps(record,indent=2));assert r['returncode']==0,r
    record['executable']=str(folder/'probe.exe');record['executable_sha256']=sha(folder/'probe.exe')
    (RAW/(opt+'-build.json')).write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record))


def child(opt,seep):
    started=time.monotonic();label=opt+'-'+seep
    c=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    def owner():return PhaseModel(Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1),c,seep)
    model=owner();store=Store(model);initial=model.native(store.state)
    # Independent normalized real-equation duration, checked against actual
    # native-coefficient material candidates at three interior water amounts.
    ray=SaturationRay(model);comparisons=[]
    for w in (.005,.025,.045):
        t=(ray.D+w)/ray.P;r,s,info=model.candidate(store.state,t,0.,lambda:None)
        rr,J,T=ray.point(t);difference=max(abs(r-rr),abs(J-info['integrated_exchange']),abs(T-s.reference))
        assert difference<2e-14
        comparisons.append(dict(time=t,maximum_difference=difference))
    proof=ray.certify()
    try:ray.certify(max_queries=1)
    except WorkLimit:pass
    else:raise AssertionError('Expected genuine interval-budget refusal')
    proposal=store.propose(1.3)
    assert len(proposal.diagnostics['events'])==1 and len(proposal.diagnostics['segments'])==2
    event=proposal.diagnostics['events'][0];hit=event['time']
    # Reject completed phase work and an actually exhausted total budget.
    store.reject(proposal);assert model.native(store.state)==initial
    try:store.commit(proposal)
    except ValueError:pass
    else:raise AssertionError('Rejected phase token replayed')
    try:store.propose(1.3,Policy(max_evaluations=proposal.diagnostics['work_evaluations']//2))
    except WorkLimit as exc:first_refusal=str(exc)
    else:raise AssertionError('Expected total first-event work refusal')
    assert model.native(store.state)==initial
    q=store.propose(1.3);store.commit(q);whole=store.state;whole_native=model.native(whole)
    # Independent Fortran polynomial on precisely the same post-event stock.
    left=model.candidate(model.initial(),hit,0.,lambda:None)[1]
    input_path=RAW/(label+'-reference-input.txt')
    input_path.write_text(' '.join(map(str,(1 if seep=='youngs' else 2,model.Ksat,model.vertical,.05,.05,1.3-hit,left.level)))+'\n')
    build_record=json.loads((RAW/(opt+'-build.json')).read_text())
    result=command([build_record['executable'],input_path],RAW)
    (RAW/(label+'-reference-run.json')).write_text(json.dumps(result,indent=2)+'\n');assert result['returncode']==0,result
    ref=list(map(float,result['stdout'].split()));assert len(ref)==6
    segment=q.diagnostics['segments'][-1]
    difference=max(abs(a-b) for a,b in zip(ref[:5],(whole.level,whole.head,whole.macro,segment['integrated_exchange'],segment['integrated_boundary'])))
    assert difference<2e-12 and abs(ref[-1])<1e-28
    # Own restart with active wet profiles, one true budget refusal, and a
    # smaller retry identical to a direct fresh restored proposal.
    restored=owner();cold=Store(restored,restored.restore(whole_native))
    full=store.propose(1.31);cap=max(1,full.diagnostics['work_evaluations']//2)
    try:store.propose(1.31,Policy(max_evaluations=cap))
    except WorkLimit as exc:active_refusal=str(exc)
    else:raise AssertionError('Expected active saturated-state work refusal')
    assert model.native(store.state)==whole_native
    a=store.propose(1.305);b=cold.propose(1.305)
    assert model.native(a.state)==restored.native(b.state)
    store.reject(a);cold.reject(b)
    a=store.propose(1.31);b=cold.propose(1.31);store.commit(a);cold.commit(b)
    assert model.native(store.state)==restored.native(cold.state)
    followup_info=a.diagnostics
    assert store.state.reference==whole.reference
    assert any(p.theta0==p.theta1==.405 for p in store.state.cohorts)
    # Own unsaturated active-history restart is a separate domain. Crossing
    # saturation from this prefix intentionally remains unsupported.
    u=Store(owner());u.commit(u.propose(.5));unative=u.model.native(u.state)
    fresh=owner();ucold=Store(fresh,fresh.restore(unative))
    a=u.propose(.51);b=ucold.propose(.51)
    assert u.model.native(a.state)==fresh.native(b.state)
    before=u.model.native(u.state)
    try:u.propose(1.8)
    except WorkLimit:pass
    else:raise AssertionError('Unqualified prefix saturation must refuse')
    assert u.model.native(u.state)==before
    # A finite reservoir cannot accept an over-capacity long saturated step.
    try:store.propose(1.9)
    except WorkLimit:pass
    else:raise AssertionError('Overflow must require its own phase')
    assert model.native(store.state)==restored.native(cold.state)
    foreign=owner();foreign.seepage='ernst' if seep=='youngs' else 'youngs'
    try:foreign.restore(whole_native)
    except ValueError:pass
    else:raise AssertionError('Foreign seepage law restored')
    for suffix,data in (('initial',initial),('whole',whole_native),('followup',model.native(store.state)),('unsaturated',unative)):
        (RAW/(label+'-'+suffix+'.bin')).write_bytes(data)
    report=dict(optimization=opt,seepage=seep,seconds=time.monotonic()-started,
        whole=asdict(whole),final=asdict(store.state),whole_native_sha256=sha(RAW/(label+'-whole.bin')),
        final_native_sha256=sha(RAW/(label+'-followup.bin')),diagnostics=q.diagnostics,followup=followup_info,
        normalized_quadrature_controls=comparisons,independent_fortran=ref,
        independent_fortran_max_difference=difference,ray_certificate=proof,
        first_event_work_refusal=first_refusal,active_state_work_refusal=active_refusal,
        active_profiles=len(whole.cohorts),fixed_work_rollback_retry_exact=True,
        own_unsaturated_and_saturated_native_followup_exact=True,
        common_counter_frozen_only_after_saturation=True,unsupported_prefix_and_overflow_refused=True,
        production_changed=False,original_periods_launched=0,
        scope='Initial dry first-saturation ray and one-way saturated unit-cell continuation with both explicit dry-wall options. Not arbitrary prefix saturation, desaturation, full-profile seepage topology or production admission.')
    (RAW/(label+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('optimization','seepage','seconds','independent_fortran_max_difference','active_profiles')}))


if __name__=='__main__':
    if sys.argv[1]=='build':build(sys.argv[2])
    elif sys.argv[1]=='child':child(sys.argv[2],sys.argv[3])
    else:
        r=command([sys.executable,'-B',Path(__file__).resolve(),'child',*sys.argv[1:]],RAW,20)
        (RAW/('-'.join(sys.argv[1:])+'-route.json')).write_text(json.dumps(r,indent=2)+'\n')
        print(json.dumps(r));assert r['returncode']==0
