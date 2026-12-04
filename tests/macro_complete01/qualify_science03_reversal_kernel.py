"""Native O0/O2 closed-cohort kernel versus independent root-age integrals."""
import json,time
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
from run_science03_pooled_geometry_integral import quad
RAW=PREVIOUS.parent/'prefix-reversal'
def run():
    mp.mp.dps=75;started=time.monotonic();records={}
    for opt in ('O0','O2'):
        p=sorted(RAW.glob(opt+'-kernel-*.json'))[-1];r=json.loads(p.read_text());records[opt]=r
        assert sha(r['executable'])==r['executable_sha256'] and sha(r['input'])==r['input_sha256']
        for s in r['sources']:
            assert sha(REPO/s['original_source'])==s['source_sha256']==sha(s['source'])
            assert sha(s['object'])==s['object_sha256'] and s['compile']['returncode']==0 and s['compile']['seconds']<20
        assert r['link']['returncode']==r['trial']['returncode']==0 and r['trial']['seconds']<20
    assert records['O0']['trial']['stdout']==records['O2']['trial']['stdout']
    text=records['O0']['trial']['stdout'];G2,beta=map(quad,rows(text,'KERNEL_PARAMETERS')[0][1:]);oracle_work=0
    def truth(R,G,B):
        nonlocal oracle_work
        if R==0:return mp.mpf(0)
        def first(v):
            nonlocal oracle_work
            oracle_work+=1;assert oracle_work<=20000 and time.monotonic()-started<20
            return mp.sqrt(G+B*R*R*(v*v-1))
        def second(v):
            nonlocal oracle_work
            oracle_work+=1;assert oracle_work<=20000 and time.monotonic()-started<20
            return mp.sqrt(G+B*R*R*(1-v*v))
        return R*(mp.quad(first,[0,1],method='tanh-sinh',maxdegree=6)+mp.quad(second,[1,mp.sqrt(2)],method='tanh-sinh',maxdegree=6))
    checks=[]
    for t in rows(text,'KERNEL_POINT'):
        R,value,error=map(quad,t[4:7]);expected=truth(R,G2,beta);difference=abs(value-expected)
        assert difference<=error
        if R==0:assert value==error==0 and t[3]=='1'
        else:assert t[3]=='14' and 0<error<value
        checks.append(dict(root=str(R),value=str(value),allowance=str(error),independent_value=str(expected),difference=str(difference)))
    recovery=list(map(quad,rows(text,'KERNEL_RECOVERY')[0][1:]));assert recovery==list(map(quad,rows(text,'KERNEL_POINT')[2][5:7]))
    value,error=map(quad,rows(text,'KERNEL_UNCERTAIN')[0][1:]);eps=quad('1e-8');corners=[]
    for sg in (-1,1):
        for sb in (-1,1):
            expected=truth(mp.mpf('.5'),G2+sg*eps,beta+sb*eps);difference=abs(value-expected);assert difference<=error
            corners.append(dict(gamma_sign=sg,beta_sign=sb,difference=str(difference),allowance=str(error)))
    assert rows(text,'KERNEL_PREP')[0][1]=='464' and rows(text,'KERNEL_ALL_TEST_WORK')[0][1]=='1499'
    assert 'KERNEL_REFUSAL_RECOVERY_PASS' in text
    result=dict(status='NATIVE_REVERSAL_KERNEL_SELECTED_ORIGINAL_PARAMETERS_PASS_O0_O2',variants=records,checks=checks,uncertain_parameter_corners=corners,
        independent_oracle_work=oracle_work,independent_oracle_seconds=time.monotonic()-started,native_whole_unit_work=1499,native_preparation_work=464,
        scope='Arithmetic-only actual process-module interface, three-source native closure. Original input capacity words determine parameters; geometry reversal/birth ownership is the caller contract. No native prefix integrator, reference publication, physical source amount or accepted-state mutation.',
        arithmetic='Conditional real128/libquadmath guarded discs and analytic tail, not formal IEEE proof.',
        native_reversal_kernel_implemented=True,native_prefix_integrator_implemented=False,native_reference_published=False,current198_runtime_integration=False,
        production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    (RAW/'native-kernel-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],oracle_work)
if __name__=='__main__':run()
