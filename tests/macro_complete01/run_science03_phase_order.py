"""Bounded native phase discriminator using unchanged actual callbacks."""
import json
import math
import sys
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_arrival_preparation import RAW as PREVIOUS

RAW=PREVIOUS.parent/'phase-order';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_phase_order_probe.f90')


def run(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-phase-order';folder.mkdir(exist_ok=True)
    sources=[REPO/'src/solver/mod_soil_water_solver_contract.f90',REPO/'src/solver/mod_b110_default_mvg_provider.f90',
        REPO/'src/runtime/mod_macropore_constitutive_phase.f90',
        REPO/'src/process/macropore/mod_macropore_signed_saturated_exchange.f90',PROBE]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow']
    objects=[]
    for src in sources:
        obj=folder/(src.stem+'.o');r=command([COMPILER,*flags,'-c',src,'-o',obj],folder)
        assert r['returncode']==0,r
        objects.append(dict(source=src.relative_to(REPO).as_posix(),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),recipe=r))
    exe=folder/'native.exe';link=command([COMPILER,*flags,*[e['object'] for e in objects],'-o',exe],folder)
    assert link['returncode']==0,link
    b=dict(objects=objects,link=link,compiler_sha256=sha(COMPILER),flags=flags,executable=str(exe),executable_sha256=sha(exe),
        modules={p.name:sha(p) for p in folder.glob('*.mod')})
    (RAW/(opt+'-build.json')).write_text(json.dumps(b,indent=2)+'\n')
    path=RAW/(opt+'-input.txt');path.write_text((PREVIOUS/(opt+'-input.txt')).read_text().splitlines()[0]+'\n')
    r=command([exe,path],RAW)
    (RAW/(opt+'-result.json')).write_text(json.dumps(dict(native=r),indent=2)+'\n')
    assert r['returncode']==0,r
    lines={l.split()[0]:l.split()[1:] for l in r['stdout'].splitlines()}
    assert int(lines['PHASE_NATIVE_WORK'][0])<20000 and int(lines['PHASE_NATIVE_WORK'][1])<=64
    with localcontext() as ctx:
        ctx.prec=80;B=lambda x:D.from_float(float(x))
        a,ab,ts,base,increment=map(B,lines['PHASE_NATIVE_TUPLES'])
        lo=B(lines['PHASE_PLATEAU_LOWER'][0]);hi=B(lines['PHASE_PLATEAU_UPPER'][0])
        assert math.nextafter(float(lo),math.inf)==float(hi)<0
        d_lo=-ab*lo/(1+a*lo);d_hi=-ab*hi/(1+a*hi)
        half_ulp=B(math.ulp(float(ts)))/2
        # Native multiply/add/divide rounds the rational deficit before its
        # subtraction from theta_s. Bound those few operations, rather than
        # pretending its binary transition equals the exact rational tie.
        allowance=16*D.from_float(sys.float_info.epsilon)*half_ulp
        assert d_hi-allowance<=half_ulp<=d_lo+allowance
        for key in ('PHASE_PLATEAU_LOWER','PHASE_PLATEAU_UPPER'):
            head=float(lines[key][0])
            literal=float(ts)+float(ab)*head/(1+float(a)*head)
            assert literal==float(lines[key][1])
        rational_increment=-ab*D('-.5')/(1+a*D('-.5'))
        assert abs(rational_increment-increment)>0
        lower=.95*(float(lines['PHASE_INITIAL_SAT_PRESSURE'][1])-.5)
        assert float(lines['PHASE_INITIAL_SAT_PRESSURE'][0])>.09 and lower>0
        audit=dict(lower_head_cm=str(lo),upper_head_cm=str(hi),lower_exact_deficit=str(d_lo),upper_exact_deficit=str(d_hi),
            stored_theta_half_ulp=str(half_ulp),rational_operation_allowance=str(allowance),
            rational_minus_native_corner_increment=str(rational_increment-increment),
            scope='Frozen-real rational wet branch versus actual binary64 callback plateau, not a global IEEE or continuous-time trajectory proof.')
    result=dict(status='NATIVE_PHASE_ROUNDING_AND_INITIAL_SAT_PRESSURE_DISCRIMINATORS_PASS',native=r,audit=audit,
        input_sha256=sha(path),executable_sha256=sha(exe),host_event_admitted=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(r['stdout']);print(json.dumps(audit))


if __name__=='__main__':run(sys.argv[1])
