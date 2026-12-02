"""Independent real128 water/clock controls for both active own-cycle steps."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_active_release_native import ActiveReleaseOwner
from science03_continued_active_native import ContinuedOwner
from run_science03_closed_fill_phase import setup
from run_science03_continued_active_native import RAW
from run_science03_integrated_release_reference import RAW as RELEASE_REFERENCE
from run_science03_active_continuation_reference import RAW as CONTINUED_REFERENCE
from run_science03 import sha


def child(opt,kind,order):
    begin=time.monotonic();parent,_=setup(opt);first_owner=ActiveReleaseOwner(parent);owner=ContinuedOwner(first_owner)
    first=first_owner.restore((RAW/(opt+'-cycle-first-active.bin')).read_bytes());last=owner.restore((RAW/(opt+'-cycle.bin')).read_bytes())
    o=owner.reference;c=parent.water.coefficients;b=first.epoch.births[0]
    if kind=='release':
        old=first.parent;state=first;tau=first.time-old.time
        rows=[(tau,.405-first.theta,old.macro/.05,o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,o.seed.calibration['factor'],c[40],c[41],parent.E,first.macro/.05),
            (len(o.nodes),order,order-4),*o.nodes]
        reference=RELEASE_REFERENCE;expected_first_counter=first.epoch.reference
    elif kind=='continuation':
        old=first;state=last;tau=last.time-first.time
        rows=[(tau,.405-first.theta,.405-last.theta,first.macro/.05,last.macro/.05,b.end-b.begin,b.right-b.left,first.epoch.reference,
            o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,o.seed.calibration['factor'],c[40],c[41],parent.E),
            (len(o.nodes),order,order-4),*o.nodes]
        reference=CONTINUED_REFERENCE;expected_first_counter=last.active_reference
    else:raise ValueError(kind)
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    label=f'{opt}-cycle-reference-{kind}-{order}';path=RAW/(label+'-input.txt')
    path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    build_path=reference/(opt+'-reference-build.json');build=json.loads(build_path.read_text())
    assert sha(build['executable'])==build['executable_sha256']
    source_name='science03_integrated_release_reference.f90' if kind=='release' else 'science03_active_continuation_reference.f90'
    assert sha(Path(__file__).with_name(source_name))==build['source_sha256']
    r=subprocess.run([build['executable'],str(path)],capture_output=True,text=True,timeout=20)
    result=dict(optimization=opt,kind=kind,time_order=order,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,
        first_native_sha256=sha(RAW/(opt+'-cycle-first-active.bin')),last_native_sha256=sha(RAW/(opt+'-cycle.bin')),
        reference_build_sha256=sha(build_path),reference_executable_sha256=build['executable_sha256'],source_sha256=sha(Path(__file__)))
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');assert r.returncode==0,result
    with localcontext() as ctx:
        ctx.prec=70;values=list(map(D,r.stdout.split()));assert len(values)==(11 if kind=='release' else 12)
        B,bulk,old_excess,new_excess,J,T=values[:6];work=int(values[-2] if kind=='release' else values[-3]);assert work<=20000
        errors=dict(matrix=D.from_float(old.matrix)+B+J-D.from_float(state.matrix),
            macro=D.from_float(old.macro)+D('.05')*D.from_float(tau)-J-D.from_float(state.macro),
            source_counter=T-D.from_float(expected_first_counter),
            exchange_ledger=J-(D.from_float(state.exchange)-D.from_float(old.exchange)))
        assert max(abs(errors[k]) for k in ('matrix','macro','exchange_ledger'))<D('2e-14') and abs(errors['source_counter'])<D('1e-18')
        if kind=='continuation':
            cycle=json.loads((RAW/(opt+'-cycle-result.json')).read_text());bounds=cycle['details']['followup_info']['root']['flux']['excess_cm']
            assert D.from_float(bounds[0])<=old_excess+new_excess<=D.from_float(bounds[1])
    result.update(status='OWN_CYCLE_INDEPENDENT_NONLINEAR_EXCHANGE_AND_INVENTORY_PASSED',seconds=time.monotonic()-begin,
        work=work,values=list(map(str,values)),differences={k:str(v) for k,v in errors.items()},
        scope='Independent native reference on actual own-cycle source/path after two positive-duration saturated steps. No original field qualification.')
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','kind','time_order','status','seconds','work','differences')}))


if __name__=='__main__':
    if len(sys.argv)==4:child(sys.argv[1],sys.argv[2],int(sys.argv[3]))
    else:
        for kind,orders in (('release',(24,32)),('continuation',(12,16))):
            for order in orders:
                for opt in ('O0','O2'):
                    begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,kind,str(order)],capture_output=True,text=True,timeout=20)
                    label=f'{opt}-cycle-reference-{kind}-{order}'
                    (RAW/(label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                    print(r.stdout or r.stderr,flush=True);assert r.returncode==0
