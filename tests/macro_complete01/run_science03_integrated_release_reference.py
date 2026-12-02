"""Independent native full exchange and separate first-release inventories."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03_closed_fill_phase import setup,RAW as SOURCE
from run_science03_integrated_release import RAW
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-integrated-release-reference';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    src=Path(__file__).with_name('science03_integrated_release_reference.f90');gauss=src.with_name('science03_reference_gauss.f90');exe=folder/'reference.exe'
    recipe=command([COMPILER,*flags,gauss,src,'-o',exe],folder)
    result=dict(recipe=recipe,source_sha256=sha(src),gauss_sha256=sha(gauss),compiler_sha256=sha(COMPILER),executable=str(exe))
    if recipe['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-reference-build.json')).write_text(json.dumps(result,indent=2)+'\n');assert recipe['returncode']==0,result


def child(opt,denominator,order):
    begin=time.monotonic();owner,_=setup(opt);old=owner.restore((SOURCE/(opt+'-fill-direct.bin')).read_bytes())
    path=RAW/(f'{opt}-24-16-{denominator}-result.json');proposal=json.loads(path.read_text());state=proposal['state']
    c=owner.water.coefficients;o=owner.reference;seed=o.seed
    rows=[(state['time']-old.time,.405-state['theta'],old.macro/.05,o.gamma,seed.smax,seed.alpha,seed.range,seed.calibration['factor'],c[40],c[41],owner.E,state['macro']/.05),
        (len(o.nodes),order,order-4),*o.nodes]
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    label=f'{opt}-reference-{denominator}-{order}';input_path=RAW/(label+'-input.txt')
    input_path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    build=json.loads((RAW/(opt+'-reference-build.json')).read_text());assert sha(build['executable'])==build['executable_sha256']
    r=subprocess.run([build['executable'],str(input_path)],capture_output=True,text=True,timeout=20)
    result=dict(optimization=opt,denominator=denominator,time_order=order,age_order=order-4,returncode=r.returncode,
        stdout=r.stdout,stderr=r.stderr,source_native_sha256=sha(SOURCE/(opt+'-fill-direct.bin')),proposal_sha256=sha(path),source_sha256=sha(Path(__file__)))
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');assert r.returncode==0,result
    with localcontext() as ctx:
        ctx.prec=70;values=list(map(D,r.stdout.split()));assert len(values)==11 and values[-2]<=20000 and values[-1]==8
        B,bulk,old_excess,new_excess,J,K,q,fc,h=values[:9]
        predicted_matrix=D.from_float(old.matrix)+B+J
        predicted_macro=D.from_float(old.macro)+D('.05')*D.from_float(state['time']-old.time)-J
        errors=dict(matrix=predicted_matrix-D.from_float(state['matrix']),macro=predicted_macro-D.from_float(state['macro']),
            exchange=J-D.from_float(proposal['info']['flux']['J']),boundary=B-D.from_float(proposal['info']['flux']['Bbar']*(state['time']-old.time)),
            active_reference=K-D.from_float(state['active_reference']),head=h-D.from_float(state['head']))
        assert max(abs(errors[k]) for k in ('matrix','macro','exchange','boundary'))<D('2e-14')
        assert abs(errors['active_reference'])<D('1e-18')
    result.update(status='INDEPENDENT_SELECTED_RELEASE_EXCHANGE_AND_INVENTORY_PASSED',seconds=time.monotonic()-begin,
        work=int(values[-2]),original_source_visits=int(values[-1]),values=list(map(str,values)),differences={k:str(v) for k,v in errors.items()},
        scope='Independent real128 native quadrature/bisection from raw physical path/native coefficients and original finite8source rule; no proposed flux, clock coefficient or contact root is supplied. Numerical refinement control, not a formal IEEE/all-quadrature enclosure.')
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','denominator','time_order','status','seconds','work','differences')}))


if __name__=='__main__':
    if len(sys.argv)==4:child(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
    else:
        for opt in ('O0','O2'):build(opt)
        for denominator in (1024,2048):
            for order in (24,32):
                for opt in ('O0','O2'):
                    begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(denominator),str(order)],capture_output=True,text=True,timeout=20)
                    label=f'{opt}-reference-{denominator}-{order}'
                    (RAW/(label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                    print(r.stdout or r.stderr,flush=True);assert r.returncode==0
