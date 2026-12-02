"""Qualify the prepared positive material rule, not its unresolved builder."""
from decimal import Decimal as D
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_water_supported_geometry import RAW as GEOMETRY

RAW=GEOMETRY.parent/'material-exchange-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent
COMPONENT=REPO/'src/process/macropore/mod_macropore_material_exchange.f90'


def child(opt):
    begin=time.monotonic();folder=Path(RES[opt]['path'])/'worker-science03-material-exchange';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    outputs={}
    for kind,sources in (('native',[REPO/'src/runtime/mod_macropore_continuation_state.f90',COMPONENT,HERE/'science03_material_exchange_probe.f90']),
            ('oracle',[HERE/'science03_material_exchange_oracle.f90'])):
        exe=folder/(kind+'.exe');r=command([COMPILER,*flags,*sources,'-o',exe],folder)
        outputs[kind]=dict(recipe=r,source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources},executable=str(exe))
        assert r['returncode']==0,r;outputs[kind]['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(dict(compiler_sha256=sha(COMPILER),outputs=outputs),indent=2)+'\n')
    cases=RAW/opt;cases.mkdir(exist_ok=True);checkpoint=GEOMETRY/(opt+'-geometry-state.bin')
    r=command([outputs['native']['executable'],checkpoint,cases],folder)
    (RAW/(opt+'-native.json')).write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
    lines=r['stdout'].splitlines();assert lines[-1].split()==['MATERIAL_EXCHANGE_CONTROLS','9']
    results=[];max_error=D(0)
    for line in lines[:-1]:
        fields=line.split();mode,work,phi,darcy=map(int,fields[:4]);values=list(map(D,fields[4:]));assert len(values)==12 and work==12
        ref=command([outputs['oracle']['executable'],cases/f'case{mode}.txt'],folder)
        (RAW/(opt+f'-case{mode}-oracle.json')).write_text(json.dumps(ref,indent=2)+'\n');assert ref['returncode']==0,ref
        tokens=ref['stdout'].split();assert list(map(int,tokens[:2]))==[phi,darcy]
        exact=list(map(D,tokens[2:]));error=max(abs(a-b) for a,b in zip(values,exact));assert error<D('2e-15'),(mode,error)
        max_error=max(max_error,error)
        results.append(dict(mode=mode,work=work,phi_winners=phi,darcy_winners=darcy,values=list(map(str,values)),
            exact=list(map(str,exact)),maximum_error=str(error),request_sha256=sha(cases/f'case{mode}.txt')))
    assert results[0]['phi_winners']==12 and results[1]['darcy_winners']==12
    mixed=results[2];assert 0<mixed['phi_winners']<12
    v=list(map(D,mixed['values']));excess=max(v[i]-max(v[i+4],v[i+8]) for i in range(4));assert excess>D('1e-5')
    assert mixed['values']==results[3]['values']==results[4]['values']
    assert results[5]['values'][8:]==mixed['values'][8:]
    result=dict(status='PREPARED_NATIVE_POSITIVE_MATERIAL_MAX_EXCHANGE_PASSED',optimization=opt,
        seconds=time.monotonic()-begin,cases=results,maximum_absolute_reference_error=str(max_error),
        mixed_pointwise_minus_cellwise_max=str(excess),runner_sha256=sha(__file__),checkpoint_sha256=sha(checkpoint),
        work_refusal=dict(cap=5,work=6,unpublished_output=True,direct_retry_exact=True),invalid_controls=9,
        owned_history_prepared_rate_exact=True,missing_legacy_history_conversion_refused=True,closed_material_refused=True,
        preparation_refusal=dict(cap=5,work=6,unpublished_view=True),
        shared_budget_refusal=dict(cap=17,preparation_work=12,rate_work=6,total_work=18,accepted_state_exact=True),
        direct_owned_preparation_and_rate_work=24,
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','seconds','maximum_absolute_reference_error','mixed_pointwise_minus_cellwise_max')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            start=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-start),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
