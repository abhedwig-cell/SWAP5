"""Original-source cap partition discriminator, with exact rational limits."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys
from run_science03 import COMPILER, RECORD, command, sha
from run_science03_coupled_path import RAW


def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    root=Path(resources[opt]['path'])
    folder=root/'worker-science03-cap-partition';folder.mkdir(exist_ok=False)
    source=folder/'exchange.f90'
    source.write_bytes((root/'worker-science03-absorption-component-r1/ORIGINAL/exchange.f90').read_bytes())
    fixture=Path(__file__).parent/'science03_absorption_fixture.f90'
    probe=Path(__file__).parent/'science03_cap_partition.f90'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    executable=folder/'reference.exe'
    result=command([COMPILER,*flags,fixture.resolve(),source,probe.resolve(),'-o',executable],folder)
    (folder/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],folder)
    (folder/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        a=line.split();rows.append(dict(fraction_index=int(a[0]),step_index=int(a[1]),mode=int(a[2]),fraction=float(a[3]),dt=float(a[4]),amount=float(a[5])))
    report=dict(optimization=opt,source_sha256=sha(source),fixture_sha256=sha(fixture),probe_sha256=sha(probe),executable_sha256=sha(executable),flags=flags,seconds=result['seconds'],rows=rows)
    (RAW/('cap-partition-'+opt+'.json')).write_text(json.dumps(report,indent=2))
    print(json.dumps(dict(opt=opt,cases=len(rows),seconds=result['seconds'])))


def assess():
    a,b=[json.loads((RAW/('cap-partition-'+v+'.json')).read_text()) for v in ('O0','O2')]
    assert a['rows']==b['rows']
    for row in a['rows']:
        f,dt=row['fraction'],row['dt']
        expected=min(f*.12*dt**.5,1000*dt) if row['mode']==1 else f*min(.12*dt**.5,1000*dt)
        assert abs(row['amount']-expected)<1e-14
    f=F(1,4);a0=F(3,25);cap=F(1000)
    difference=f*(1-f)*a0*a0/(4*cap)
    assert difference==F(27,40000000)
    report=dict(scope='Unmodified original ABSORPTION body with fixture alpha0/no-Darcy and identical material wet wall represented as one partial cell or a resolved wet subcell. Not a complete model experiment.',
                O0_O2_exact=True,controls=[a,b],
                formulas=dict(unresolved_step='min(f*a*sqrt(dt),cap*dt)',resolved_step='f*min(a*sqrt(dt),cap*dt)',
                              unresolved_continuous='f*a*sqrt(T)-(f*a)^2/(4cap)',resolved_continuous='f*(a*sqrt(T)-a^2/(4cap))',
                              continuous_difference='f*(1-f)*a^2/(4cap)'),
                exact_difference_cm=str(difference),difference_cm=float(difference),
                interpretation='Original whole-cell peak cap is not additive under spatial resolution of a partial wall. The finite temporal-limit difference is independent of root-solver choice. A spatially local cap is consistent with the resolved uniform material-wall limit; treating the original cap as a physical full-cell allowance would define a different model.',
                decision='Experimental local cap retained as the spatially extensive candidate; no automatic full-production admission. Original QSorpMax=1000 unchanged.',
                limits=['Analytic constant-sorptivity control. Real variable-alpha moving contacts require their own full composition.', 'No change to the original source or production budgets.'])
    (RECORD/'SCIENCE03_CAP_PARTITION_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(O0_O2_exact=True,original_cases=len(a['rows']),finite_difference_cm=float(difference))))


if __name__=='__main__':
    if sys.argv[1]=='assess':assess()
    else:run(sys.argv[1])
