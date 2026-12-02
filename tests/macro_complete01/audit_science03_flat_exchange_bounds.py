"""Cross-check analytic contact bounds against the direct nonlinear oracle."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_flat_active_history import FlatOwner
from run_science03_closed_fill_phase import setup
from run_science03_active_continuation_reference import RAW as DIRECT
from run_science03_flat_exchange_reference import RAW,SOURCE,invoke,load
from run_science03 import sha


def child(opt):
    begin=time.monotonic();parent,_=setup(opt);owner=FlatOwner(parent);o=owner.reference;c=parent.water.coefficients
    old=owner.restore((SOURCE/(opt+'-2-step1.bin')).read_bytes());state=owner.restore((SOURCE/(opt+'-2-step2.bin')).read_bytes());b=old.epoch.births[0]
    build=load(DIRECT/(opt+'-reference-build.json'));assert build['source_sha256']==sha(Path(__file__).with_name('science03_active_continuation_reference.f90'))
    pair=[]
    for order in (12,16):
        rows=[(state.time-old.time,.405-old.theta,.405-state.theta,old.macro/.05,state.macro/.05,b.end-b.begin,b.right-b.left,
            old.epoch.reference,o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,o.seed.calibration['factor'],c[40],c[41],parent.E),
            (len(o.nodes),order,order-4),*o.nodes]
        values=invoke(build,rows,opt+f'-direct-bound-control-{order}');assert len(values)==12 and int(values[9])<=20000;pair.append(values)
    bounded=load(RAW/(opt+'-2-result.json'))['records'][1];lo,hi=map(D,bounded['exchange'])
    assert all(lo<v[4]<hi for v in pair)
    assert abs(pair[0][4]-pair[1][4])<D('2e-20')
    # Native negative controls exercise the independent assumptions directly.
    original=RAW/(opt+'-2-step2-enclosure-input.txt');lines=original.read_text().splitlines();native=load(RAW/(opt+'-build.json'))
    controls={}
    for mode in ('broken_chronology','nonmonotone_partial_clock','older_not_wholly_Darcy'):
        changed=list(lines)
        if mode=='broken_chronology':
            row=changed[3].split();row[0]=str(D(row[0])+D('1e-8'));changed[3]=' '.join(row)
            expected='Raw chronological material continuity'
        elif mode=='nonmonotone_partial_clock':
            ts=D(changed[0].split()[10]);row=changed[3].split();row[3]=str(ts-(ts-D(row[2]))/1000);changed[3]=' '.join(row)
            expected='Raw common clock monotonicity unresolved'
        else:
            row=changed[0].split();row[0]='1000';changed[0]=' '.join(row);expected='Inherited material not wholly Darcy'
        path=RAW/(opt+'-negative-'+mode+'-input.txt');path.write_text('\n'.join(changed)+'\n')
        r=subprocess.run([native['executable'],str(path)],capture_output=True,text=True,timeout=20)
        assert r.returncode!=0 and expected in r.stderr,(mode,r.stdout,r.stderr)
        raw=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,expected_reason=expected,input_sha256=sha(path))
        (RAW/(opt+'-negative-'+mode+'-native.json')).write_text(json.dumps(raw,indent=2)+'\n')
        controls[mode]=dict(refused=True,expected_reason=expected)
    value=dict(status='INDEPENDENT_ANALYTICAL_CONTACT_BOUNDS_AND_NEGATIVE_CONTROLS_PASSED',optimization=opt,
        seconds=time.monotonic()-begin,direct_quadrature12_16_difference=str(abs(pair[0][4]-pair[1][4])),
        direct_exchange=list(map(lambda v:str(v[4]),pair)),analytic_exchange_enclosure=[str(lo),str(hi)],
        actual_nonlinear_direct_clock_oracle_strictly_inside=True,maximum_direct_work=max(int(v[9]) for v in pair),
        negative_controls=controls,source_sha256=sha(Path(__file__)),direct_executable_sha256=build['executable_sha256'])
    (RAW/(opt+'-bound-controls.json')).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(value))


if __name__=='__main__':
    if len(sys.argv)==2:
        with localcontext() as ctx:ctx.prec=70;child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-bound-controls-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
