"""Continuous max-law invariant discriminator using existing own native outputs.

No new water route: compare one vs two integrated steps at exactly the same
physical endpoint and derive a frozen-real continuous-time head barrier.
"""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from science03_active_release_native import ActiveReleaseOwner
from science03_continued_active_native import ContinuedOwner
from science03_native_interval import I,D,decimal
from run_science03_active_release_native import RAW as ONE
from run_science03_continued_active_native import RAW as TWO
from run_science03_closed_fill_phase import setup
from run_science03 import RECORD,sha

RAW=TWO.parent/'active-time-invariant';RAW.mkdir(exist_ok=True)


def load(p):return json.loads(p.read_text())


def assess(opt):
    parent,_=setup(opt);first_owner=ActiveReleaseOwner(parent);continued=ContinuedOwner(first_owner)
    one_path=ONE/(opt+'-direct-1024.bin');two_path=TWO/(opt+'-direct-2048.bin')
    one=first_owner.restore(one_path.read_bytes());two=continued.restore(two_path.read_bytes())
    assert asdict(one.parent)==asdict(two.previous.parent)
    assert one.time==two.time and one.epoch.begin==two.activation_time
    o=first_owner.reference;c=parent.water.coefficients
    tau=I(one.time-one.epoch.begin);F=I(.95);C=I(.05);g=I(.001);bh=I(-.5);R=I(.05)
    Q=-g*bh;z0=I(one.parent.macro/.05);zmax=z0+R*tau/C
    alpha=decimal(o.seed.alpha);a=I(c[40]);ab=I(c[41]);normal=I(o.seed.range)
    E0=I(parent.E);factor=I(o.seed.calibration['factor']);gamma=I(o.gamma);smax=I(o.seed.smax)
    Hbox=I('.1');d_box=ab*Hbox/(1-a*Hbox)
    assert D('.5')<alpha<1 and (1-a*Hbox).lo>0 and c[8]<-.1
    native_theta=parent.water.soil.evaluate(-.1)[0]
    assert abs(native_theta-float((I(.405)-d_box).lo))<2e-14
    assert parent.water.soil.evaluate(0.)[0]==.405
    source_measure=sum((I(w)*I((x+1)/2) for x,w in o.nodes),I(0))
    measure=I(max(D(1),source_measure.hi));speed=R/C
    # d'(t)<=Q/F and positive wet-birth speed<=R/C follow immediately
    # from B>=-Q and max(Phi,Darcy)>=Darcy>=0 in the candidate box.
    # Inherited active S0=0. New births then have S0<=Smax*(Q*t/F/range)^alpha.
    # Total positive new wet measure<=speed*t and sqrt(age)<=sqrt(t).
    K=gamma/F*speed*smax*(Q/F/normal)**alpha*measure
    gap_slope=Q/F+K*tau**(alpha+D('.5'))
    A=gamma*smax/normal**alpha
    inherited_phi=A*zmax*gap_slope**alpha*tau**(alpha-D('.5'))/2
    new_phi=A*speed*gap_slope**alpha*tau**(alpha+D('.5'))
    Emin=E0*(1-(1-factor)*(d_box/normal)**alpha)
    Darcy_max=E0*(zmax*zmax/2+Hbox*zmax)
    Jmax=Darcy_max+inherited_phi+new_phi
    macro_growth=(R-Jmax)/C
    lower_inward=g*(bh+Hbox)+Emin*(z0*z0/2+Hbox*z0)
    upper_inward=Q-(E0*zmax*zmax/2+inherited_phi+new_phi)
    assert min(Emin.lo,macro_growth.lo,lower_inward.lo,upper_inward.lo)>0
    # h_eq(z,E) increases in both positive z and E for bh<0.
    # At h<h_eq(z0,Emin), B+J>=B+Darcy>0, so head cannot cross below
    # this constant barrier from the release value h(0+)=0.
    h_min=(g*bh+Emin*z0*z0/2)/(g+Emin*z0)
    assert -Hbox.hi<h_min.lo<h_min.hi<0
    theta_min=I(.405)+ab*h_min/(1+a*h_min)
    one_head_violation=h_min-I(one.head);one_matrix_violation=F*theta_min-I(one.matrix)
    two_head_margin=I(two.head)-h_min
    assert min(one_head_violation.lo,one_matrix_violation.lo,two_head_margin.lo)>0
    result=dict(status='ONE_LARGE_SELECTED_INTEGRATED_STEP_VIOLATES_CONTINUOUS_MAX_LAW_HEAD_INVARIANT',optimization=opt,
        one_native_sha256=sha(one_path),two_native_sha256=sha(two_path),initial_parent_native_sha256=hashlib.sha256(parent.native(one.parent)).hexdigest(),
        same_initial_physical_parent=True,same_final_time=one.time,activation_time=two.activation_time,horizon=float(tau.hi),
        original_continuous_head_lower_bound=h_min.record(),coarse_head_box_cm=[-.1,0.],
        inward_lower_head_flux=lower_inward.record(),inward_upper_head_flux_margin=upper_inward.record(),
        strict_macro_level_growth_lower=macro_growth.record(),full_Phi_plus_Darcy_upper=Jmax.record(),
        native_E_lower=Emin.record(),source_measure_bound=measure.record(),
        active_theoretical_counter_upper=(K*tau**(alpha+D('1.5'))).record(),
        one_step_head=one.head,two_step_head=two.head,one_step_head_barrier_violation_cm=one_head_violation.record(),
        one_step_matrix_barrier_violation_cm=one_matrix_violation.record(),two_step_head_barrier_margin_cm=two_head_margin.record(),
        endpoint_changes={k:getattr(two,k)-getattr(one,k) for k in ('head','matrix','macro','boundary','exchange')},
        active_reference_change=two.active_reference-one.epoch.reference,
        hypotheses='Selected1cmstaticC=.05,F=.95,original layer1 rational retention/Ksat/moisture multiplier, gamma and Parlange alpha>1/2. At the explicit boundary jump bh=-.5,R=.05,g=.001, unsaturated release begins at theta_s,h(0+)=0,activeT0=0with inherited activationS0=0. All material uses max(Phi,Darcy), one common active reference and physical wet births.',
        proof='In the coarse box h in[-.1,0], J>=Darcy>=0 gives dprime<=Q/F and positive wet-birth speed<=R/C. Positive finite-source weights and wet-birth measure bound T(t)<=K*t^(alpha+1.5). Bound all inherited and new Phi potentials and whole Darcy above; their sum is<R, so z grows and z<=z0+R*t/C. Both head-box faces point strictly inward, closing the bootstrap. E>=Emin there. For bh<0, h_eq(z,E)=(g*bh+E*z^2/2)/(g+E*z) increases in z,E. Thus B+J>=B+Darcy>0 at every h<h_eq(z0,Emin); the continuous max-law solution cannot cross that lower barrier from0. The stored one-step endpoint lies strictly below it; the two-step endpoint lies inside.',
        interpretation='This identifies a temporal-discretization limitation of the declared linear-theta/linear-level integrated path. Successful roots, mass, rollback and restart do not prove continuous-time admissibility. It is not a Jacobian or native-state defect, an original field nonexistence proof, or evidence that the physical max law should change.',
        next='Derive and qualify a temporal admissibility contract using the continuous invariant and targeted timestep refinement. Reject or subdivide an incompatible large time path within the same physical law and existing20second/20kproposal budgets; do not relax root/water criteria or shift physical thresholds. Then extend bounded history as needed for4/8step and source-resolution controls before any production admission.',
        limitations=['Frozen-real analytical selected process invariant, not a formal IEEE/libm proof or a field-wide invariant.',
            'The two-step endpoint satisfies this necessary invariant; that does not prove its temporal accuracy or full timestep convergence.',
            'No new model period or solver campaign launched; both compared endpoints are existing accepted selected research natives.'],
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    return result


def run():
    pair=[assess(opt) for opt in ('O0','O2')]
    core=lambda v:{k:x for k,x in v.items() if k!='optimization'}
    assert core(pair[0])==core(pair[1]);q=core(pair[1])
    q.update(source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        O0_O2_native_provider_and_invariant_values_exact=True,
        previous_native_qualification='SCIENCE03_CONTINUED_ACTIVE_NATIVE_QUALIFICATION.json; state/flux/budget/transaction/cold-memory controls remain scoped valid, while temporal scientific admission remains denied.',
        physical_temporal_qualification='FAILED_FOR_ONE_SELECTED_LARGE_STEP_REFINEMENT_AND_ADMISSIBILITY_REQUIRED')
    output=RECORD/'SCIENCE03_ACTIVE_TIME_INVARIANT_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    prior=load(RECORD/'SCIENCE03_CONTINUED_ACTIVE_NATIVE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):add('raw/'+path.name,path)
    add('source/'+Path(__file__).name,Path(__file__));add('records/'+output.name,output)
    archive=RECORD/'SCIENCE03_ACTIVE_TIME_INVARIANT_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_ACTIVE_TIME_INVARIANT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['active_time_invariant_diagnosis']=output.name
    status['science03']['active_time_invariant_preservation']='SCIENCE03_ACTIVE_TIME_INVARIANT_PRESERVATION.json'
    status['stage']='SELECTED_LARGE_TIME_PATH_VIOLATES_CONTINUOUS_INVARIANT_TEMPORAL_CONTRACT_REQUIRED'
    status['current_hypothesis']='Native/cold/rollback/own-phase controls pass, but existing one-vs-two-step states reveal a decisive temporal gate: a continuous max-law head invariant is violated by the single large linear-stock-path step. The two-step endpoint is inside that necessary invariant. No physical law, native state or Jacobian repair follows; temporal admissibility/refinement must be resolved before scientific admission. Original day66 UNKNOWN, science RouteC; full migration remains open.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','original_continuous_head_lower_bound','one_step_head','two_step_head','one_step_matrix_barrier_violation_cm')}));print(json.dumps(receipt))


if __name__=='__main__':run()
