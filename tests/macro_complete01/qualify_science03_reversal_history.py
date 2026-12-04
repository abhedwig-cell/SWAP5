"""Original native-word binding and independent physical birth-age checks."""
import json,time
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_point_source import rows
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'reversal-history'

def run():
    mp.mp.dps=80;started=time.monotonic();records={}
    for opt in ('O0','O2'):
        r=json.loads((RAW/f'{opt}-result.json').read_text());records[opt]=r
        for field in ('input','negative','prior_negative','executable','link_response'):
            assert sha(r[field])==r[field+'_sha256']
        for s in r['sources']:
            assert sha(REPO/s['original_source'])==s['source_sha256']==sha(s['source'])
            assert sha(s['object'])==s['object_sha256'] and s['compile']['returncode']==0 and s['compile']['seconds']<20
        for e in r['build']['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for key in ('link','trial','cold'):assert r[key]['returncode']==0 and r[key]['seconds']<20
        assert r['cold']['stdout']==r['trial']['stdout']
    assert records['O0']['trial']['stdout']==records['O2']['trial']['stdout']
    r=records['O0'];text=r['trial']['stdout'];data=parse(Path(r['input']).read_bytes());growth=data['frames'][2];recede=data['frames'][4]
    G=1-sum(map(mp.mpf,growth['capacity_end']));B=sum(map(mp.mpf,growth['capacity_begin']))-sum(map(mp.mpf,growth['capacity_end']))
    ts,tr,sm,alpha=map(mp.mpf,(.405,.055,2.129973435840454,.7873493975544719))
    theta0,theta1=map(mp.mpf,growth['time'][2:4]);work=0;checks=[]
    def integrand(v,R,second):
        nonlocal work
        work+=1;assert work<=20000 and time.monotonic()-started<20
        return mp.sqrt(G+B*R*R*((1-v*v) if second else (v*v-1)))
    for t in rows(text,'HISTORY_COHORT'):
        R,value,error=map(quad,t[3:6]);birth=2-R*R
        S0=sm*((ts-(theta0+(birth-1)*(theta1-theta0)))/(ts-tr))**alpha
        expected=R*S0*(mp.quad(lambda v:integrand(v,R,False),[0,1],maxdegree=6)+mp.quad(lambda v:integrand(v,R,True),[1,mp.sqrt(2)],maxdegree=6)) if R else mp.mpf(0)
        diff=abs(expected-value);assert diff<=error
        checks.append(dict(root=str(R),value=str(value),allowance=str(error),independent_value=str(expected),difference=str(diff)))
    R=mp.mpf('.75');birth=2-R*R;stop=2+R*R
    correct=sm*((ts-(theta0+(birth-1)*(theta1-theta0)))/(ts-tr))**alpha
    rec0,rec1=map(mp.mpf,recede['time'][2:4]);wrong=sm*((ts-(rec0+(stop-2)*(rec1-rec0)))/(ts-tr))**alpha
    assert abs(correct-wrong)>mp.mpf('.03')
    assert rows(text,'HISTORY_PREP')[0][1:]==['1','633']
    assert rows(text,'HISTORY_CONTROLS_PASS')[0][1]=='2306'
    assert rows(text,'HISTORY_IDENTITY_NEGATIVE')[0][1:]==['3','119']
    assert 'HISTORY_PRIOR_NEGATIVE_DECODE_REFUSED' in text
    result=dict(status='NATIVE_TYPED_REVERSAL_HISTORY_AND_BIRTH_COHORT_PASS_O0_O2',variants=records,checks=checks,
        native_preparation_work=633,native_control_work=2306,oracle_work=work,oracle_seconds=time.monotonic()-started,
        actual_growth_birth_sorptivity=str(correct),wrong_receding_stop_sorptivity=str(wrong),wrong_stop_difference=str(abs(correct-wrong)),
        scope='Actual typed immutable continuation-state/config interface. Selected original node1 closed-cohort integrand only. Native-ready one-ULP reversal negative, foreign-config/unqualified-node refusal, real prep/query budget refusal and exact recovery. Prior subnormal negative fails native pooled-stock ordering before binding.',
        arithmetic='Conditional real128/libquadmath guarded discs and analytic tail; independent mpmath quadrature, not formal IEEE proof.',
        native_prefix_integrated=False,native_reference_published=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],work)
if __name__=='__main__':run()
