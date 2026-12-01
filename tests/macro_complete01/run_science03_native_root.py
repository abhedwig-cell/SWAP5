"""Actual source-native coefficients, interval certificates and conservative step trials."""
from dataclasses import asdict
from decimal import Decimal as D
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import sys
import time

from science03_native_interval import I,Equations,V
from science03_original_soil import Soil
from science03_native_head_step import Model
from science03_coupled_path import Store,Policy,WorkLimit
from science03_contact_memory import Parameters

ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'integration/macro-complete01'
RAW=Path('C:/Users/Veldh012/SWAP5-work/01a1d419-6607-7c12-b0dc-f8ae427e8330-3bef53d8/science03-native-coefficient-root')


def arithmetic_controls():
    rng=random.Random(137);count=0
    for _ in range(128):
        a=D(rng.randrange(-100000,100001)).scaleb(-rng.randrange(0,20))
        b=D(rng.randrange(1,100001)).scaleb(-rng.randrange(0,20))
        for enclosure,exact in ((I(a)+I(b),Fraction(a)+Fraction(b)),
                                (I(a)*I(b),Fraction(a)*Fraction(b)),
                                (I(a)/I(b),Fraction(a)/Fraction(b))):
            assert Fraction(enclosure.lo)<=exact<=Fraction(enclosure.hi);count+=1
    tiny=D.from_float(1e-100);neg=-I(tiny)
    assert neg.lo==neg.hi==tiny.copy_negate()
    assert I(0).exp().lo<=1<=I(0).exp().hi
    assert I(1).log().lo<=0<=I(1).log().hi
    return count


def run(opt,sorption=False):
    start=time.monotonic();arithmetic=arithmetic_controls()
    build=json.loads((RAW/('soil-build-'+opt+'.json')).read_text());rows=[];function_checks=[]
    tag='sorption-' if sorption else ''
    route=tag+opt
    for layer in (1,3,7):
        soil=Soil(build,layer);coefficients=soil.coefficients()
        p=Parameters(theta_s=soil.theta_s,theta_r=soil.theta_r,smax=.03) if sorption else None
        model=Model(soil,sorption=p);old=model.initial()
        for dt in (.001,.01,.1):
            state,info=model.advance(old,dt)
            audit=info['certificate']
            assert audit['status']=='EXACTLY_ONE_ROOT' and not audit['unresolved'] and len(audit['roots'])==1
            (RAW/f'{route}-layer{layer}-dt{dt}-audit.json').write_text(json.dumps(info,indent=2))
            (RAW/f'{route}-layer{layer}-dt{dt}.bin').write_bytes(model.native(state))
            rows.append(dict(layer=layer,dt=dt,state=asdict(state),boxes_used=audit['boxes_used'],
                             matrix_residual=info['matrix_residual'],macro_residual=info['macro_residual']))
        equation=Equations(coefficients,old.matrix,old.level,.01,soil.parallel)
        unknown=equation.certify(old.head,budget=1)
        assert unknown['status']=='UNKNOWN' and unknown['unresolved']
        (RAW/f'{route}-layer{layer}-budget-UNKNOWN.json').write_text(json.dumps(unknown,indent=2))
        # Point comparisons validate source reconstruction, not root exclusion.
        for head in (-1000.,-100.,-60.,-10.5,-10.,-1.,0.):
            region='DRY' if head<-10.5 else ('POLYNOMIAL' if head<-10 else 'WET')
            theta,k=equation.curves(V(I(head)),region)
            actual=soil.evaluate(head)
            errors=[abs(float((curve.v.lo+curve.v.hi)/2)-value) for curve,value in zip((theta,k),actual)]
            assert errors[0]<2e-13 and errors[1]<2e-12*max(1.,actual[1]),(head,errors)
            function_checks.append(dict(layer=layer,head=head,errors=errors))
        store=Store(model);before=model.native(store.state)
        try:store.propose(.01,Policy(max_evaluations=1))
        except WorkLimit as error:refusal=str(error)
        else:raise AssertionError('Expected certificate budget refusal')
        assert model.native(store.state)==before
        refused=model.native(store.state)
        store.commit(store.propose(.001))
        direct=Store(model,model.restore(before));direct.commit(direct.propose(.001))
        assert model.native(store.state)==model.native(direct.state)
        for label,payload in [('before',before),('refused',refused),('retry',model.native(store.state)),('direct',model.native(direct.state))]:
            (RAW/f'{route}-layer{layer}-{label}.bin').write_bytes(payload)
        checkpoint=model.native(store.state);(RAW/f'{route}-layer{layer}-checkpoint.bin').write_bytes(checkpoint)
        cold=Store(model,model.restore(checkpoint))
        for end in (.005,.01):
            store.commit(store.propose(end));cold.commit(cold.propose(end))
            assert model.native(store.state)==model.native(cold.state)
        for label,s in [('warm',store.state),('cold',cold.state)]: (RAW/f'{route}-layer{layer}-{label}.bin').write_bytes(model.native(s))
    report=dict(optimization=opt,sorption=sorption,scope=build['scope'],arithmetic_exact_rational_controls=arithmetic,
                original_source=build['original_source_sha256'],probe_source=build['probe_sha256'],
                source_sha256={n:hashlib.sha256((Path(__file__).parent/n).read_bytes()).hexdigest()
                    for n in ('science03_native_interval.py','science03_native_head_step.py','science03_original_soil.py')},
                coefficients={str(layer):Soil(build,layer).coefficients() for layer in (1,3,7)},
                steps=rows,native_function_checks=function_checks,real_budget_refusal=refusal,
                same_failed_owner_retry_exact=True,all_own_restarts_exact=True,
                root_claim='Exactly one root of declared real-valued reconstructed equations on the full declared pressure box. Native libm is not formally verified.',
                seconds=time.monotonic()-start)
    assert report['seconds']<20
    (RAW/('qualification-'+route+'.json')).write_text(json.dumps(report,indent=2))
    print(json.dumps(dict(opt=opt,cases=len(rows),seconds=report['seconds'],certificates='EXACTLY_ONE_ROOT')))


def assess(sorption=False):
    tag='sorption-' if sorption else ''
    a,b=[json.loads((RAW/('qualification-'+tag+v+'.json')).read_text()) for v in ('O0','O2')]
    assert a['steps']==b['steps'] and a['coefficients']==b['coefficients']
    assert a['native_function_checks']==b['native_function_checks']
    for layer in (1,3,7):
        assert (RAW/f'{tag}O0-layer{layer}-warm.bin').read_bytes()==(RAW/f'{tag}O2-layer{layer}-warm.bin').read_bytes()
    output=dict(scope='Bounded variable native K(h), retention and SorpFac Darcy-only source-native composition with full-box real-equation interval root certificates. Not a variable-sorptivity/full-saturation or original112-head certificate.',
                O0_O2_steps_coefficients_and_native_exact=True,certified_cases=9,all_interval_budget_controls_UNKNOWN=True,
                all_true_refusals_same_owner_retry_and_native_exact=True,production_changes=False,original_model_periods_launched=0,
                controls=[a,b],floating_native_global_proof=False)
    if sorption:
        output['scope']='Variable native retention,K(h),SorpFac and variable-alpha sorption on a common material wall with accepted initial wet age and new recruitment cohorts. Certified real-equation root count; measured O0/O2 native equality. Rising/unsaturated limit, not a full saturation or original112-head certificate.'
    name='SCIENCE03_NATIVE_SORPTION_ROOT_QUALIFICATION.json' if sorption else 'SCIENCE03_NATIVE_ROOT_QUALIFICATION.json'
    (OUT/name).write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='controls'}))


if __name__=='__main__':
    sorption=len(sys.argv)>2 and sys.argv[2]=='sorption'
    if sys.argv[1]=='assess':assess(sorption)
    else:run(sys.argv[1],sorption)
