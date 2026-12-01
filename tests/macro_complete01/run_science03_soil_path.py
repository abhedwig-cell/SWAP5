"""Source-backed original soil laws in a bounded closed coupled process."""
from dataclasses import asdict
import json
import hashlib
import math
import sys
import time

from run_science03_coupled_path import RAW, OUT
from science03_original_soil import Soil, PARAMETERS
from science03_contact_memory import Parameters, Problem, Wall
from science03_coupled_path import Model, Hydraulics, Store, Policy, WorkLimit


def run(opt, cap=None):
    start=time.monotonic()
    build=json.loads((RAW/('soil-build-'+opt+'.json')).read_text())
    resources=json.loads((OUT/'RESOURCE_PATHS.json').read_text())
    from pathlib import Path
    original_input=Path(resources['O2']['path'])/'original-worker-reference/distribution/SWAP_4.3.1/cases/3.macroporeflow/swap.swp'
    input_bytes=original_input.read_bytes()
    lines=input_bytes.decode('cp1252').splitlines()
    index=next(i for i,line in enumerate(lines) if line.split()==['ORES','OSAT','ALFA','NPAR','LEXP','KSATFIT','KSATEXM','H_ENPR','BDENS'])
    actual_parameters=tuple(tuple(map(float,line.split()[:8])) for line in lines[index+1:index+9])
    assert actual_parameters==PARAMETERS
    properties=[]; paths=[]
    tag='' if cap is None else 'cap'+str(cap)+'-'
    for layer in range(1,9):
        soil=Soil(build,layer)
        for head in (-1000.,-100.,-60.,-10.5,-10.,-1.,-.01,0.,1.):
            theta,k,capacity=soil.evaluate(head)
            inverse,inverse_k=soil.from_theta(theta)
            roundtrip=soil.evaluate(inverse)[0]
            assert abs(roundtrip-theta)<2e-14
            assert 0<=k<=PARAMETERS[layer-1][6]+1e-10
            properties.append(dict(layer=layer,head=head,theta=theta,k=k,capacity=capacity,
                                   inverse=inverse,inverse_theta_error=roundtrip-theta))
    for layer in (1,3,7):
        soil=Soil(build,layer)
        initial=soil.evaluate(-100.)[0]
        p=Parameters(theta_s=soil.theta_s,theta_r=soil.theta_r,smax=.3 if layer<3 else (.6 if layer==3 else 5.))
        problem=Problem(p,tuple(Wall((j+.5)/8,1/8,((0.,2.),)) for j in range(8)))
        model=Model(problem,Hydraulics(conductivity=.0001),initial,.15,wall_height=1.,soil=soil,sorption_cap=cap)
        refinements=[]
        for atol in (1e-9,1e-11):
            state,info=model.advance(model.initial(),.1,Policy(atol=atol))
            assert abs(state.matrix+state.macro-model.total)<2e-15
            refinements.append(dict(atol=atol,state=asdict(state),diagnostics=info))
        assert abs(refinements[0]['state']['matrix']-refinements[1]['state']['matrix'])<2e-8
        store=Store(model); before=model.native(store.state)
        try:store.propose(.1,Policy(max_evaluations=1))
        except WorkLimit:pass
        else:raise AssertionError('Expected source-backed work refusal')
        assert model.native(store.state)==before
        for label,payload in [('before',before),('refused',model.native(store.state))]:
            (RAW/f'soil-{tag}{opt}-layer{layer}-{label}.bin').write_bytes(payload)
        store.commit(store.propose(.025))
        direct=Store(model);direct.commit(direct.propose(.025))
        assert model.native(store.state)==model.native(direct.state)
        checkpoint=model.native(store.state)
        (RAW/f'soil-{tag}{opt}-layer{layer}-checkpoint.bin').write_bytes(checkpoint)
        cold=Store(model,model.restore(checkpoint))
        for end in (.05,.075,.1):
            store.commit(store.propose(end));cold.commit(cold.propose(end))
            assert model.native(store.state)==model.native(cold.state)
        for label,state in [('warm',store.state),('cold',cold.state),('retry',direct.state)]:
            (RAW/f'soil-{tag}{opt}-layer{layer}-{label}.bin').write_bytes(model.native(state))
        paths.append(dict(layer=layer,initial_theta=initial,refinements=refinements,
                          warm_state=asdict(store.state),native_exact=True,retry_exact=True))
    report=dict(optimization=opt,sorption_cap=cap,scope=build['scope'],
                original_input_sha256=hashlib.sha256(input_bytes).hexdigest(),
                actual_soil_rows_match_pristine_input=True,
                properties=properties,paths=paths,seconds=time.monotonic()-start)
    assert report['seconds']<20
    (RAW/('soil-path-'+tag+opt+'.json')).write_text(json.dumps(report,indent=2))
    print(json.dumps(dict(opt=opt,properties=len(properties),closed_paths=len(paths),seconds=report['seconds'])))


def assess(cap=None):
    tag='' if cap is None else 'cap'+str(cap)+'-'
    a,b=[json.loads((RAW/('soil-path-'+tag+opt+'.json')).read_text()) for opt in ('O0','O2')]
    assert a['properties']==b['properties']
    assert a['paths']==b['paths']
    for layer in (1,3,7):
        assert (RAW/f'soil-{tag}O0-layer{layer}-warm.bin').read_bytes()==(RAW/f'soil-{tag}O2-layer{layer}-warm.bin').read_bytes()
    report=dict(scope='Actual pristine native hydraulic body O0/O2 within experimental closed common stock/history paths. Other donor dependencies remain original O2. No whole-model or original day66 qualification.',
                original_soil_rows=8,property_cases=72,closed_paths=3,O0_O2_properties_exact=True,
                O0_O2_paths_and_native_exact=True,all_warm_cold_and_work_refusal_retry_exact=True,
                runs=[a,b],sorption_cap=cap,production_changes=False)
    name='SCIENCE03_ORIGINAL_SOIL_PATH_QUALIFICATION.json' if cap is None else 'SCIENCE03_CAPPED_SOIL_PATH_QUALIFICATION.json'
    (OUT/name).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='runs'}))


if __name__=='__main__':
    cap=float(sys.argv[2]) if len(sys.argv)>2 else None
    if sys.argv[1]=='assess':assess(cap)
    else:run(sys.argv[1],cap)
