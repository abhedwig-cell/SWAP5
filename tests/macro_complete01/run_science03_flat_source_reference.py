"""Independent real128 current/past-birth reference on all selected histories."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from science03_flat_active_history import FlatOwner
from run_science03_flat_time_refinement import RAW
from run_science03_closed_fill_phase import setup
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-flat-source-reference';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    src=Path(__file__).with_name('science03_flat_source_reference.f90');exe=folder/'reference.exe'
    recipe=command([COMPILER,*flags,src,'-o',exe],folder)
    result=dict(recipe=recipe,source_sha256=sha(src),compiler_sha256=sha(COMPILER),executable=str(exe))
    if recipe['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-source-reference-build.json')).write_text(json.dumps(result,indent=2)+'\n');assert recipe['returncode']==0,result


def child(opt,n,source_order):
    begin=time.monotonic();parent,_=setup(opt);owner=FlatOwner(parent,None if source_order==8 else gauss(source_order))
    prefix=f'{opt}-{n}'+(f'-source{source_order}' if source_order!=8 else '')
    path=RAW/(prefix+f'-step{n}.bin');s=owner.restore(path.read_bytes());o=owner.reference
    queries=[s.epoch.begin]
    for b in s.epoch.births:
        queries.extend(b.begin+(b.end-b.begin)*f for f in (.25,.5,.75,1.))
    used,tick=o.budget(20000);own=[owner.value(s.epoch.births,t,tick) for t in queries]
    assert own[0]==0. and own[-1]==s.epoch.reference
    rows=[(o.gamma,o.seed.smax,o.seed.alpha,o.seed.range,.95,.405),(n,len(o.nodes),len(queries))]
    rows+=[tuple(getattr(b,k) for k in ('begin','end','theta0','theta1','left','right')) for b in s.epoch.births]
    rows+=list(o.nodes)+[(t,) for t in queries]
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    label=prefix+'-source-reference';input_path=RAW/(label+'-input.txt')
    input_path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    build=json.loads((RAW/(opt+'-source-reference-build.json')).read_text());assert sha(build['executable'])==build['executable_sha256']
    r=subprocess.run([build['executable'],str(input_path)],capture_output=True,text=True,timeout=20)
    result=dict(optimization=opt,steps=n,source_order=source_order,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,
        source_native_sha256=sha(path),source_sha256=sha(Path(__file__)))
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');assert r.returncode==0,result
    lines=r.stdout.strip().splitlines();values=[list(map(D,line.split())) for line in lines[:-1]]
    native_work,nquery=map(int,lines[-1].split());assert nquery==len(queries) and native_work<=20000
    with localcontext() as ctx:
        ctx.prec=70;differences=[v[1]-D.from_float(p) for v,p in zip(values,own)]
        worst=max(map(abs,differences));assert worst<D('1e-18')
    result.update(status='DIRECT_REAL128_COMPLETE_RAW_ACTIVE_BIRTH_HISTORY_REFERENCE_PASSED',seconds=time.monotonic()-begin,
        work=native_work,own_assessment_work=used[0],query_count=len(queries),max_reference_difference=str(worst),
        endpoint_reference=str(values[-1][1]),differences=list(map(str,differences)),
        scope='Original positive material quadrature reconstructed directly from raw physical birth/time/theta maps at every quarter-frame query and endpoint, in standalone real128. No proposed counter, interpolation, derivative bound or cached clock is supplied.')
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','steps','source_order','status','seconds','work','max_reference_difference')}))


if __name__=='__main__':
    if len(sys.argv)==4:child(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
    else:
        for opt in ('O0','O2'):build(opt)
        for n,source_order in ((2,8),(4,8),(8,8),(16,8),(16,16),(16,32)):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n),str(source_order)],capture_output=True,text=True,timeout=20)
                prefix=f'{opt}-{n}'+(f'-source{source_order}' if source_order!=8 else '')
                (RAW/(prefix+'-source-reference-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
