"""Independent actual nonlinear-clock continuation exchange and inventories."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_active_release_native import ActiveReleaseOwner
from run_science03_active_release_native import RAW as SOURCE
from run_science03_active_continuation import RAW
from run_science03_closed_fill_phase import setup
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-active-continuation-reference';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    src=Path(__file__).with_name('science03_active_continuation_reference.f90');gauss=src.with_name('science03_reference_gauss.f90');exe=folder/'reference.exe'
    recipe=command([COMPILER,*flags,gauss,src,'-o',exe],folder)
    result=dict(recipe=recipe,source_sha256=sha(src),gauss_sha256=sha(gauss),compiler_sha256=sha(COMPILER),executable=str(exe))
    if recipe['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-reference-build.json')).write_text(json.dumps(result,indent=2)+'\n');assert recipe['returncode']==0,result


def child(opt,denominator,order):
    begin=time.monotonic();parent,_=setup(opt);owner=ActiveReleaseOwner(parent)
    old=owner.restore((SOURCE/(opt+'-direct-2048.bin')).read_bytes());b=old.epoch.births[0]
    path=RAW/(f'{opt}-24-16-{denominator}-result.json');proposal=json.loads(path.read_text());state=proposal['state'];o=owner.reference;c=parent.water.coefficients
    rows=[(state['time']-old.time,.405-old.theta,.405-state['theta'],old.macro/.05,state['macro']/.05,
        b.end-b.begin,b.right-b.left,old.epoch.reference,o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,o.seed.calibration['factor'],c[40],c[41],parent.E),
        (len(o.nodes),order,order-4),*o.nodes]
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    label=f'{opt}-reference-{denominator}-{order}';input_path=RAW/(label+'-input.txt')
    input_path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    build=json.loads((RAW/(opt+'-reference-build.json')).read_text());assert sha(build['executable'])==build['executable_sha256']
    r=subprocess.run([build['executable'],str(input_path)],capture_output=True,text=True,timeout=20)
    result=dict(optimization=opt,denominator=denominator,time_order=order,age_order=order-4,returncode=r.returncode,
        stdout=r.stdout,stderr=r.stderr,source_native_sha256=sha(SOURCE/(opt+'-direct-2048.bin')),proposal_sha256=sha(path),source_sha256=sha(Path(__file__)))
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');assert r.returncode==0,result
    with localcontext() as ctx:
        ctx.prec=70;values=list(map(D,r.stdout.split()));assert len(values)==12 and values[-3]<=20000
        B,bulk,old_excess,new_excess,J,T,fc,Llo,Lhi=values[:9]
        errors=dict(matrix=D.from_float(old.matrix)+B+J-D.from_float(state['matrix']),
            macro=D.from_float(old.macro)+D('.05')*D.from_float(state['time']-old.time)-J-D.from_float(state['macro']),
            active_reference=T-D.from_float(state['active_reference']))
        own=proposal['info']['flux'];excess=old_excess+new_excess
        assert D.from_float(own['excess_cm'][0])<=excess<=D.from_float(own['excess_cm'][1])
        assert max(abs(errors[k]) for k in ('matrix','macro'))<D('2e-14') and abs(errors['active_reference'])<D('1e-18')
    result.update(status='INDEPENDENT_NONLINEAR_ACTIVE_CONTINUATION_FLUX_AND_INVENTORY_PASSED',seconds=time.monotonic()-begin,
        work=int(values[-3]),source_visits=int(values[-2]),clock_queries=int(values[-1]),values=list(map(str,values)),
        inventory_differences={k:str(v) for k,v in errors.items()},actual_excess_within_proposal_clock_bounds=True,
        scope='Direct original16source visits per actual nonzero clock query in real128. Native Gauss and direct nonlinear clock flux, not supplied derivative bounds or a proposed clock/flux/root. Numerical reference, not a formal IEEE/all-quadrature enclosure.')
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','denominator','time_order','status','seconds','work','source_visits','clock_queries','inventory_differences')}))


if __name__=='__main__':
    if len(sys.argv)==4:child(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
    else:
        for opt in ('O0','O2'):build(opt)
        for denominator in (2048,4096):
            for order in (12,16):
                for opt in ('O0','O2'):
                    begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(denominator),str(order)],capture_output=True,text=True,timeout=20)
                    label=f'{opt}-reference-{denominator}-{order}'
                    (RAW/(label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                    print(r.stdout or r.stderr,flush=True);assert r.returncode==0
