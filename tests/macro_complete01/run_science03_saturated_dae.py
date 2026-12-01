"""Bounded incompressible matrix / macro reservoir DAE, original SATFLOW closure."""
import json
from pathlib import Path
import sys
from run_science03 import COMPILER, RECORD, command, sha
from run_science03_coupled_path import RAW


def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text());root=Path(resources[opt]['path'])
    folder=root/'worker-science03-saturated-dae-r1';folder.mkdir(exist_ok=False)
    source=folder/'satflow.f90';source.write_bytes((root/'worker-science03-satflow-component/satflow.f90').read_bytes())
    fixture=Path(__file__).parent/'science03_satflow_fixture.f90';probe=Path(__file__).parent/'science03_saturated_dae.f90'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    executable=folder/'reference.exe'
    result=command([COMPILER,*flags,fixture.resolve(),source,probe.resolve(),'-o',executable],folder)
    (folder/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],folder)
    (folder/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        a=line.split();rows.append(dict(mode=int(a[0]),steps=int(a[1]),macro=float(a[2]),analytic=float(a[3]),error=float(a[4]),external=float(a[5]),max_balance_error=float(a[6]),max_actual_source_error=float(a[7]),matrix_head=float(a[8])))
    out=dict(optimization=opt,source_sha256=sha(source),probe_sha256=sha(probe),fixture_sha256=sha(fixture),executable_sha256=sha(executable),flags=flags,seconds=result['seconds'],rows=rows)
    (RAW/('saturated-dae-'+opt+'.json')).write_text(json.dumps(out,indent=2))
    print(json.dumps(dict(opt=opt,cases=len(rows),seconds=result['seconds'])))


def assess():
    a,b=[json.loads((RAW/('saturated-dae-'+v+'.json')).read_text()) for v in ('O0','O2')]
    assert a['rows']==b['rows']
    for mode in (1,2):
        rows=[x for x in a['rows'] if x['mode']==mode]
        assert all(x['matrix_head']>0 and x['max_balance_error']<2e-14 and x['max_actual_source_error']<2e-14 for x in rows)
        assert all(x['error']>y['error'] for x,y in zip(rows,rows[1:]))
        assert 1.9<rows[-2]['error']/rows[-1]['error']<2.1
        assert rows[-1]['external']*(1 if mode==2 else -1)>0
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    x,y=[Path(resources[v]['path'])/'worker-science03-saturated-dae-r1' for v in ('O0','O2')]
    payloads=list(x.glob('dae-*.bin'));assert len(payloads)==14
    assert all(p.read_bytes()==(y/p.name).read_bytes() for p in payloads)
    report=dict(scope='Incompressible saturated matrix with zero storage change, fixed-head vertical boundary and finite macropore reservoir. Actual original SATFLOW in both directions. Manufactured geometry/full contact only; not full Richards/perched/dynamic topology.',
                continuous_law='h_matrix=(kv*Hb+kl*W/A)/(kv+kl); Wdot=g*(Hb-W/A), g=kv*kl/(kv+kl); boundary flux equals Wdot. Matrix storage stays fixed, without artificial compressibility.',
                O0_O2_exact=True,all_14_own_native_payloads_exact=True,all_14_cold_continuations_exact=True,
                controls=[a,b],limits=['No saturation transition, empty pore seepage, flow limiter or full macro native claim.', 'Positive-pressure algebraic state is solved jointly with actual exchange; it is not inferred by inverting constant saturated theta.'])
    (RECORD/'SCIENCE03_SATURATED_DAE_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(O0_O2_exact=True,native_payloads=14,cases=len(a['rows']))))


if __name__=='__main__':
    if sys.argv[1]=='assess':assess()
    else:run(sys.argv[1])
