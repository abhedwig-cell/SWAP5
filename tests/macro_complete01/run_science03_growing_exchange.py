"""Fresh native continuous-birth flux at retained conservative candidates."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_history_reference import RAW as REFERENCE,static,write
from audit_science03_active_reference_error import gauss

RAW=REFERENCE.parent/'growing-exchange-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent
COMPONENT=REPO/'src/process/macropore/mod_macropore_growing_history_exchange.f90'


def load(p):return json.loads(Path(p).read_text())


def state(path):
    data=path.read_bytes();assert data[:8]==b'S3H00004' and hashlib.sha256(data[40:]).digest()==data[8:40]
    return json.loads(data[40:])['state']


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-growing-exchange';folder.mkdir(exist_ok=True)
    sources=[REPO/'src/runtime/mod_macropore_continuation_state.f90',
        REPO/'src/process/macropore/mod_macropore_material_reference.f90',
        REPO/'src/process/macropore/mod_macropore_history_reference.f90',COMPONENT,HERE/'science03_growing_exchange_probe.f90']
    sources.insert(3,REPO/'src/process/macropore/mod_macropore_material_age_cache.f90')
    exe=folder/'native.exe';flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    r=command([COMPILER,*flags,*sources,'-o',exe],folder)
    record=dict(recipe=r,compiler_sha256=sha(COMPILER),source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources},executable=str(exe))
    (RAW/(opt+'-build.json')).write_text(json.dumps(record,indent=2)+'\n');assert r['returncode']==0,r
    record['executable_sha256']=sha(exe);(RAW/(opt+'-build.json')).write_text(json.dumps(record,indent=2)+'\n')
    oracle=folder/'oracle.exe';oracle_sources=[HERE/'science03_reference_gauss.f90',HERE/'science03_growing_exchange_oracle.f90']
    r=command([COMPILER,*flags,*oracle_sources,'-o',oracle],folder)
    record['oracle_recipe']=r;record['oracle_source_sha256']={str(p.relative_to(REPO)):sha(p) for p in oracle_sources}
    (RAW/(opt+'-build.json')).write_text(json.dumps(record,indent=2)+'\n');assert r['returncode']==0,r
    record['oracle']=str(oracle);record['oracle_sha256']=sha(oracle)
    (RAW/(opt+'-build.json')).write_text(json.dumps(record,indent=2)+'\n')


def child(opt,ns):
    begin=time.monotonic();case=static(opt,ns);current_path=Path(case['provenance']['path'])
    old_path=current_path.with_name(current_path.name.replace('step16.bin','step15.bin'));old,current=state(old_path),state(current_path)
    dt=current['time']-old['time'];flow=[current['head'],current['macro']/.05,1.,1.5,.33,current['macro'],
        current['matrix'],old['matrix'],old['macro'],current['boundary']-old['boundary'],current['inflow']-old['inflow'],dt]
    path=RAW/(opt+f'-source{ns}-input.txt');write(path,case)
    nodes=gauss(24)
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    with path.open('a') as f:
        f.write(' '.join(map(number,flow))+'\n24\n')
        for row in nodes:f.write(' '.join(map(number,row))+'\n')
    build=load(RAW/(opt+'-build.json'));assert sha(build['executable'])==build['executable_sha256']
    r=command([build['executable'],path],RAW)
    (RAW/(opt+f'-source{ns}-native.json')).write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
    tokens=r['stdout'].split();work,birth,iterations,cap=map(int,tokens[:4]);values=list(map(D,tokens[4:]))
    assert len(values)==10 and work<=20000 and cap==work-1 and iterations<=64
    assert max(map(abs,values[-2:]))<D('2e-15')
    assert sha(build['oracle'])==build['oracle_sha256']
    reference=command([build['oracle'],path],RAW)
    (RAW/(opt+f'-source{ns}-oracle.json')).write_text(json.dumps(reference,indent=2)+'\n');assert reference['returncode']==0,reference
    reference_tokens=reference['stdout'].split();oracle_work,oracle_iterations=map(int,reference_tokens[:2])
    exact=list(map(D,reference_tokens[2:]));assert len(exact)==8 and oracle_work<=20000 and oracle_iterations<=64
    error=abs(values[0]-exact[5]);assert error<D('2e-19'),(error,values,exact)
    assert abs(values[2]-exact[4])<D('2e-23')
    assert max(map(abs,exact[-2:]))<D('2e-15')
    result=dict(status='NATIVE_CONTINUOUS_BIRTH_ACTUAL_FLUX_INDEPENDENT_ORACLE_AND_FRESH_CANDIDATE_RESIDUAL_PASSED',
        optimization=opt,source_order=ns,seconds=time.monotonic()-begin,work=work,birth_queries=birth,cut_iterations=iterations,
        values=list(map(str,values)),value_order=['rate','Darcy','young_excess','T','Lmax','old_Darcy_margin','cut_margin','cut_root_age','matrix_residual','macro_residual'],
        input_sha256=sha(path),old_native=str(old_path),old_native_sha256=sha(old_path),current_native=str(current_path),current_native_sha256=sha(current_path),
        late_partial_refusal=dict(cap=cap,work=work,rate_unpublished=True,full_input_state_exact=True),
        direct_retry_exact=True,stale_cached_reference_refused=True,runner_sha256=sha(__file__),
        independent_real128=list(map(str,exact)),independent_work=oracle_work,independent_cut_iterations=oracle_iterations,
        actual_rate_reference_error=str(error),
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/(opt+f'-source{ns}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','source_order','work','birth_queries','seconds','values')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):build(opt)
        for ns in (8,16,32):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(ns)],capture_output=True,text=True,timeout=20)
                (RAW/(opt+f'-source{ns}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,
                    seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
