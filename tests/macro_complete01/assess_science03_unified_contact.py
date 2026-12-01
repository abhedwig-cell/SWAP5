"""Assess common-state composition, temporal controls and positivity limit."""
from dataclasses import asdict
import json
import math
from pathlib import Path
import sys
from science03_original_soil import Soil
from science03_unified_contact import Model
from science03_coupled_path import Store,WorkLimit
from run_science03_unified_contact import RAW
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,command


def stress(opt):
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    def owner(rule):
        soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
        return Model(soil,calibration,True,True,.001,((.1,.05),(.25,0.)),rule)
    source=owner('integrated')
    payload=(RAW/(opt+'-N4-pulse-integrated-checkpoint.bin')).read_bytes()
    state=source.restore(payload);results=[]
    for rule in ('integrated','end_rate'):
        model=owner(rule);model.validate(state)
        store=Store(model,state);before=model.native(state)
        try:
            proposal=store.propose(.25);diagnostic=store.commit(proposal)
            result=dict(rule=rule,status='NUMERIC_ROOT_FOUND',final=asdict(store.state),info=diagnostic)
        except WorkLimit as exc:
            assert model.native(store.state)==before
            result=dict(rule=rule,status='REFUSED_UNCHANGED',reason=str(exc),old_native_unchanged=True)
        results.append(result)
    # Independent isolated fixed-head Darcy transport law, actual native K scale.
    # This is a reduced constitutive limit, not a switched original full input.
    h=-100.;theta,k,_=source.soil.evaluate(h)
    sf=1-(1-calibration['factor'])*((.405-theta)/source.range)**calibration['alpha']
    E=(8*1.5/100)*.95*k*sf;C=.05;zold=.05;Wold=C*zold
    critical=Wold/(E*(zold*zold/6-h*zold/2));dt=2*critical
    a=dt*E/(6*C*C)
    b=1+dt*E*(Wold/(6*C*C)-h/(2*C))
    c=-Wold+dt*E*(Wold*Wold/(6*C*C)-h*Wold/(2*C))
    assert a>0 and b>0 and c>0
    aa=dt*E/(2*C*C);bb=1-dt*E*h/C
    positive=2*Wold/(bb+math.sqrt(bb*bb+4*aa*Wold))
    assert 0<positive<Wold
    reduced=dict(scope='Isolated constant-head Darcy transport to an external matrix reservoir, rigid unit-height cell, native initial hydraulic conductance scale. Not a full input or coupled-state equivalence claim.',
                 initial_water=Wold,head=h,conductance=E,critical_linear_path_dt=critical,dt=dt,
                 integrated_polynomial_coefficients=[a,b,c],
                 integrated_status='ROOT_NONEXISTENCE_PROVEN_REDUCED_NONNEGATIVE_WATER_LIMIT',
                 integrated_proof='All coefficients a,b,c of a*Wnew^2+b*Wnew+c are strictly positive. Thus no Wnew>=0 root exists. This applies only to the reduced frozen-head Darcy/linear-water-path equation.',
                 end_rate_status='EXACTLY_ONE_POSITIVE_ROOT_REDUCED_LIMIT',end_rate_water=positive,
                 end_rate_proof='Residual Wnew-Wold+dt*E*(Wnew^2/(2*C^2)-h*Wnew/C) is strictly increasing on Wnew>=0, negative at0 and positive atWold for everydt>0.',
                 independent_external_matrix_gain=Wold-positive,
                 mass_residual=positive+(Wold-positive)-Wold)
    report=dict(optimization=opt,common_checkpoint_sha256=__import__('hashlib').sha256(payload).hexdigest(),
                common_old_state=asdict(state),direct_whole_step_end=.25,comparisons=results,reduced_positivity_limit=reduced,
                note='Both temporal methods start from the exact same physical State object. This is an explicit research comparison of execution discretizations, not silent cross-identity native restore.',production_changed=False)
    (RAW/(opt+'-temporal-stress.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,outcomes=[dict(rule=x['rule'],status=x['status'],reason=x.get('reason')) for x in results],reduced=reduced)))


def assess():
    cases=[]
    for n in (4,8,16,32):
        for mode in ('pure','pulse'):
            for rule in ('integrated','end_rate'):
                label='-N'+str(n)+'-'+mode+'-'+rule
                a,b=[json.loads((RAW/(opt+label+'.json')).read_text()) for opt in ('O0','O2')]
                assert a['final']==b['final'] and a['native_sha256']==b['native_sha256']
                cases.extend([a,b])
    controls=[]
    for n in (4,8,16):
        for rule,method in (('integrated',1),('end_rate',2)):
            unified=json.loads((RAW/('O2-N'+str(n)+'-pure-'+rule+'.json')).read_text())
            prior=RAW.parent/'newborn-mean'/('O2-F-N'+str(n)+'-M'+str(method)+'-variable.json')
            native=json.loads(prior.read_text());difference=abs(unified['final']['level']-native['values'][3])
            assert difference<2e-10
            controls.append(dict(n=n,rule=rule,fortran_level=native['values'][3],unified_level=unified['final']['level'],difference=difference))
    convergence=[]
    for n in (4,8,16,32):
        pair=[json.loads((RAW/('O2-N'+str(n)+'-pulse-'+rule+'.json')).read_text()) for rule in ('integrated','end_rate')]
        convergence.append(dict(n=n,matrix_difference=abs(pair[0]['final']['matrix']-pair[1]['final']['matrix']),
                                macro_difference=abs(pair[0]['final']['macro']-pair[1]['final']['macro']),
                                head_difference=abs(pair[0]['final']['head']-pair[1]['final']['head'])))
    assert all(x['head_difference']>y['head_difference'] and x['macro_difference']>y['macro_difference'] for x,y in zip(convergence,convergence[1:]))
    stress=[json.loads((RAW/(opt+'-temporal-stress.json')).read_text()) for opt in ('O0','O2')]
    assert stress[0]['comparisons']==stress[1]['comparisons']
    report=dict(status='UNSATURATED_COMMON_MATERIAL_OWNER_NUMERICAL_COMPOSITION_QUALIFIED_SELECTED',
                cases=len(cases),o0_o2_state_native_exact=True,pure_limit_fortran_controls=controls,
                mixed_temporal_refinement=convergence,
                max_separate_stock_residual=max(abs(x['info'][key]) for r in cases for x in r['trace'] for key in ('matrix_residual','macro_residual')),
                max_work=max(x['info']['work_evaluations'] for r in cases for x in r['trace']),work_cap=20000,
                max_route_seconds=max(r['seconds'] for r in cases),route_cap=20,
                exact_own_native_across_forcing_and_capacity_seam=True,
                active_fixed_work_refusal_immutable_and_smaller_retry_exact=True,
                max_same_operator_solver_physical_difference=max(c['max_physical_state_difference'] for r in cases for c in r['solver_controls']),
                common_state_whole_step_temporal_outcomes=[dict(rule=x['rule'],status=x['status'],reason=x.get('reason')) for x in stress[0]['comparisons']],
                reduced_positivity_limit=stress[0]['reduced_positivity_limit'],
                temporal_candidate='End-rate preferred for subsequent constrained/event composition: exact stock positivity in the reduced isolated Darcy limit, substantially lower query work and selected convergence to the same pulse limit. Integrated-path route remains an explicit comparison reference.',
                root_claim='Selected numerical roots only. Global validated root count, mixed-profile mathematical acceptance and original day66 root remain UNKNOWN. No restricted scalar interval certificate is inherited.',
                scientific_limit='One original-layer1 control cell and one inflow pulse; not original full-profile, all-options or independent application admission.',
                production_changed=False,original_periods_launched=0,whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_UNIFIED_CONTACT_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':
    if sys.argv[1]=='child':stress(sys.argv[2])
    elif sys.argv[1]=='assess':assess()
    else:
        result=command([sys.executable,'-B',Path(__file__).resolve(),'child',sys.argv[1]],RAW)
        (RAW/(sys.argv[1]+'-stress-route.json')).write_text(json.dumps(result,indent=2)+'\n')
        assert result['returncode']==0,result
        print(result['stdout'])
