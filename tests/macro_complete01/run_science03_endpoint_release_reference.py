"""Independent endpoint-law first-step inventories; no native migration claim."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03_endpoint_release import RAW
from run_science03_closed_fill_phase import setup,RAW as SOURCE
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-endpoint-release-reference';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    src=Path(__file__).with_name('science03_endpoint_release_reference.f90');module=src.with_name('science03_reference_gauss.f90');exe=folder/'reference.exe'
    recipe=command([COMPILER,*flags,module,src,'-o',exe],folder)
    result=dict(recipe=recipe,source_sha256=sha(src),module_sha256=sha(module),compiler_sha256=sha(COMPILER),executable=str(exe))
    if recipe['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-reference-build.json')).write_text(json.dumps(result,indent=2)+'\n');assert recipe['returncode']==0,result


def child(opt,denominator):
    begin=time.monotonic();parent,_=setup(opt);old=parent.restore((SOURCE/(opt+'-fill-direct.bin')).read_bytes());o=parent.reference;c=parent.water.coefficients
    proposal=json.loads((RAW/(f'{opt}-{denominator}-result.json')).read_text());s=proposal['state'];tau=s['time']-old.time
    build=json.loads((RAW/(opt+'-reference-build.json')).read_text());assert sha(build['executable'])==build['executable_sha256']
    results=[]
    for order in (24,48):
        rows=[(tau,.405-s['theta'],old.macro/.05,o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,o.seed.calibration['factor'],c[40],c[41],parent.E,s['macro']/.05),
            (len(o.nodes),order),*o.nodes]
        def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
        label=f'{opt}-{denominator}-reference-{order}';path=RAW/(label+'-input.txt')
        path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
        r=subprocess.run([build['executable'],str(path)],capture_output=True,text=True,timeout=20)
        raw=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,executable_sha256=build['executable_sha256'])
        (RAW/(label+'-native.json')).write_text(json.dumps(raw,indent=2)+'\n');assert r.returncode==0,raw
        v=list(map(D,r.stdout.split()));assert len(v)==9 and int(v[7])<=20000
        B=D.from_float(tau)*v[0];J=D.from_float(tau)*v[1]
        errors=dict(matrix=D.from_float(old.matrix)+B+J-D.from_float(s['matrix']),
            macro=D.from_float(old.macro)+D.from_float(.05)*D.from_float(tau)-J-D.from_float(s['macro']),
            exchange=J-(D.from_float(s['exchange'])-D.from_float(old.exchange)),
            boundary=B-(D.from_float(s['boundary'])-D.from_float(old.boundary)),
            reference=v[2]-D.from_float(s['active_reference']))
        assert max(abs(errors[k]) for k in ('matrix','macro','exchange','boundary'))<D('2e-14') and abs(errors['reference'])<D('1e-18')
        results.append(dict(order=order,values=list(map(str,v)),errors={k:str(x) for k,x in errors.items()},work=int(v[7])))
    difference=abs(D(results[0]['values'][1])-D(results[1]['values'][1]))*D.from_float(tau)
    assert difference<D('2e-20')
    result=dict(status='SELECTED_FIRST_ENDPOINT_ORIGINAL_MAX_NONLINEAR_CLOCK_AND_INVENTORY_REFERENCE_PASSED',
        optimization=opt,denominator=denominator,seconds=time.monotonic()-begin,results=results,
        exchange24_48_difference_cm=str(difference),source_sha256=sha(Path(__file__)),reference_source_sha256=build['source_sha256'],
        scope='Actual first endpoint-law flux and stocks independently assessed. No time convergence, arbitrary continuation, native publication, rollback or field qualification.')
    (RAW/(f'{opt}-{denominator}-reference-result.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))


if __name__=='__main__':
    if len(sys.argv)==3:
        with localcontext() as ctx:ctx.prec=70;child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):build(opt)
        for denominator in (1024,2048):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(denominator)],capture_output=True,text=True,timeout=20)
                (RAW/(f'{opt}-{denominator}-reference-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
