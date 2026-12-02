"""Bounded prefix reuse with explicit coupled residual uncertainty."""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_growing_exchange import RAW as PREVIOUS,state

RAW=PREVIOUS.parent/'prefix-cache-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent


def load(p):return json.loads(Path(p).read_text())


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-prefix-cache';folder.mkdir(exist_ok=True)
    process=REPO/'src/process/macropore'
    native=[REPO/'src/runtime/mod_macropore_continuation_state.f90',process/'mod_macropore_material_reference.f90',
        process/'mod_macropore_history_reference.f90',process/'mod_macropore_material_age_cache.f90',
        process/'mod_macropore_history_prefix_cache.f90',process/'mod_macropore_growing_history_exchange.f90',
        HERE/'science03_prefix_cache_probe.f90']
    outputs={};flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    for kind,sources in (('native',native),('oracle',[HERE/'science03_prefix_cache_oracle.f90'])):
        exe=folder/(kind+'.exe');r=command([COMPILER,*flags,*sources,'-o',exe],folder)
        outputs[kind]=dict(recipe=r,source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources},executable=str(exe))
        (RAW/(opt+'-build.json')).write_text(json.dumps(dict(compiler_sha256=sha(COMPILER),outputs=outputs),indent=2)+'\n')
        assert r['returncode']==0,r;outputs[kind]['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(dict(compiler_sha256=sha(COMPILER),outputs=outputs),indent=2)+'\n')


def child(opt,ns):
    start=time.monotonic();prior=load(PREVIOUS/(opt+f'-source{ns}-result.json'))
    assert prior['status']=='NATIVE_CONTINUOUS_BIRTH_ACTUAL_FLUX_INDEPENDENT_ORACLE_AND_FRESH_CANDIDATE_RESIDUAL_PASSED'
    original=PREVIOUS/(opt+f'-source{ns}-input.txt');assert sha(original)==prior['input_sha256']
    old=state(Path(prior['old_native']));path=RAW/(opt+f'-source{ns}-input.txt')
    path.write_text(original.read_text()+str(D.from_float(old['epoch']['reference']))+'\n')
    queries=RAW/(opt+f'-source{ns}-queries.txt');b=load(RAW/(opt+'-build.json'))['outputs']
    for row in b.values():assert sha(row['executable'])==row['executable_sha256']
    r=command([b['native']['executable'],path,queries],RAW)
    (RAW/(opt+f'-source{ns}-native.json')).write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
    lines=r['stdout'].splitlines();last=lines[-1].split();assert last[0]=='PREFIX_CACHE_PASS'
    raw_work,build_work,fast_work,total,degree,recent,kdegree,krecent,kbuild=map(int,last[1:10])
    values=list(map(D,last[10:]));assert len(values)==9 and raw_work==prior['work']
    assert values[0]==D(prior['values'][0]) and build_work+fast_work==total<raw_work and total<=20000
    current=state(Path(prior['current_native']));dt=current['time']-old['time']
    assert max(map(abs,values[3:5]))+D.from_float(dt)*values[2]<D('2e-15')
    ref=command([b['oracle']['executable'],path,queries],RAW)
    (RAW/(opt+f'-source{ns}-oracle.json')).write_text(json.dumps(ref,indent=2)+'\n');assert ref['returncode']==0,ref
    answers=[]
    for line,reference in zip(lines[:-1],ref['stdout'].splitlines()):
        a=line.split();q,tw,kw=map(int,a[:3]);v=list(map(D,a[3:]));r=reference.split();assert q==int(r[0]) and int(r[1])<=20000
        exactT,exactK=map(D,r[2:]);assert len(v)==9
        assert v[2]<=exactT<=v[3] and v[6]<=exactK<=v[7],(q,v,exactT,exactK)
        assert max(v[4],v[8])<D('2.000000000000001e-15')
        answers.append(dict(query=str(v[0]),reference_value=str(v[1]),reference_lower=str(v[2]),reference_upper=str(v[3]),
            reference_error=str(v[4]),inverse_value=str(v[5]),inverse_lower=str(v[6]),inverse_upper=str(v[7]),inverse_error=str(v[8]),
            exact_reference=str(exactT),exact_inverse=str(exactK),reference_work=tw,inverse_work=kw))
    assert len(answers)==27
    result=dict(status='CONTROLLED_NATIVE_PREFIX_REUSE_AND_UNCERTAINTY_AWARE_CANDIDATE_FLUX_PASSED',optimization=opt,
        source_order=ns,seconds=time.monotonic()-start,uncached_work=raw_work,prefix_build_work=build_work,
        cached_flux_work=fast_work,total_cached_proposal_work=total,degree=degree,recent_sources=recent,
        inverse_degree=kdegree,inverse_recent_sources=krecent,inverse_build_work=kbuild,values=list(map(str,values)),answers=answers,
        input_sha256=sha(path),query_sha256=sha(queries),prior_input_sha256=sha(original),prior_result_sha256=sha(PREVIOUS/(opt+f'-source{ns}-result.json')),
        independent_joint_source_work=int(ref['stdout'].splitlines()[-1].split()[1]),runner_sha256=sha(__file__),
        late_build_and_flux_refusals_exact=True,late_evaluation_refusal_exact=True,direct_retry_exact=True,
        foreign_revision_horizon_node_epoch_and_rule_refused=True,owned_input_states_exact=True,
        inverse_cache_refused_as_reference_cache=True,
        below_roundoff_target_refused_without_cache=True,
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/(opt+f'-source{ns}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','source_order','uncached_work','total_cached_proposal_work','degree','recent_sources','seconds')}))


if __name__=='__main__':
    if len(sys.argv)==3:
        with localcontext() as context:context.prec=70;child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):build(opt)
        for ns in (8,16,32):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(ns)],capture_output=True,text=True,timeout=20)
                (RAW/(opt+f'-source{ns}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,
                    stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
