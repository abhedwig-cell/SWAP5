"""Bounded real HeadCalc qualification of explicit source-evaluation failure."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_material_candidate import RAW as PREVIOUS

RAW=PREVIOUS.parent/'provider-failure-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent


def child(opt,baseline=False):
    begin=time.monotonic()
    spec=importlib.util.spec_from_file_location('science03_failure_dependencies',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    test=HERE/'science03_provider_failure_probe.f90';stub=REPO/'tests/fsi/fsi04_real_headcalc_stubs.f90'
    ordered,_=dep.strict_closure(REPO,[test.relative_to(REPO).as_posix()],[stub.relative_to(REPO).as_posix(),test.relative_to(REPO).as_posix()])
    # Full source closure is rebuilt, including real HeadCalc. Only external
    # weather/legacy global entry points are the existing F-SI04 fixtures.
    sources=list(ordered[:-1])+[REPO/'src/legacy/b1_10_port/headcalc.f90',test]
    tag=opt+('-baseline' if baseline else '')
    if baseline:
        frozen=RAW/'before-failure-guards-headcalc.f90'
        frozen.write_bytes(subprocess.check_output(['git','show','HEAD:src/legacy/b1_10_port/headcalc.f90'],cwd=REPO))
        sources[-2]=frozen
    folder=Path(RES[opt]['path'])/('worker-science03-provider-failure'+('-baseline' if baseline else ''));folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'native.exe';r=command([COMPILER,*flags,*sources,'-o',exe],folder)
    build=dict(compiler_sha256=sha(COMPILER),recipe=r,source_sha256={str(p):sha(p) for p in sources},
        executable=str(exe))
    (RAW/(tag+'-build.json')).write_text(json.dumps(build,indent=2)+'\n');assert r['returncode']==0,r
    build['executable_sha256']=sha(exe);(RAW/(tag+'-build.json')).write_text(json.dumps(build,indent=2)+'\n')
    r=command([exe],folder);(RAW/(tag+'-native.json')).write_text(json.dumps(r,indent=2)+'\n')
    healthy_bits=r['stdout'].splitlines()[0].split();assert healthy_bits[0]=='HEALTHY_BITS' and len(healthy_bits)==9
    if baseline:
        assert r['returncode']!=0 and 'HeadCalc: active macropore derivative unavailable' in r['stderr'],r
        current=json.loads((RAW/(opt+'-result.json')).read_text());assert healthy_bits[1:]==current['healthy_bits']
        result=dict(status='BEFORE_GUARDS_NATIVE_SOURCE_FAILURE_FATAL_NEGATIVE_CONTROL',optimization=opt,
            healthy_bits=healthy_bits[1:],healthy_current_and_before_exact=True,seconds=time.monotonic()-begin)
        (RAW/(tag+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return
    assert r['returncode']==0 and 'NATIVE_PROVIDER_FAILURE_PASS' in r['stdout'],r
    tokens=r['stdout'].splitlines()[-1].split();assert tokens[0]=='NATIVE_PROVIDER_FAILURE_PASS' and int(tokens[1])==4
    result=dict(status='REAL_NATIVE_HEADCALC_EXPLICIT_PROVIDER_FAILURE_REFUSAL_AND_SMALLER_RETRY_PASSED',
        optimization=opt,seconds=time.monotonic()-begin,values=tokens[1:],runner_sha256=sha(__file__),
        source_count=len(sources),healthy_bits=healthy_bits[1:],default_provider_vtables_unchanged=True,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='baseline':child(sys.argv[2],baseline=True)
    elif len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,
                seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
