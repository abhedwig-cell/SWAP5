"""Native full selected prefix versus fresh independent original-history oracle."""
import json,time,struct
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_point_source import rows
from audit_science03_pooled_stock_native import parse
from audit_science03_pooled_reference import Oracle
RAW=PREVIOUS.parent/'reversal-prefix-native'

def run():
    mp.mp.dps=75;started=time.monotonic();records={}
    for opt in ('O0','O2'):
        r=json.loads((RAW/f'{opt}-result.json').read_text());records[opt]=r
        for field in ('input','negative','prior_negative','executable','link_response'):assert sha(r[field])==r[field+'_sha256']
        for s in r['sources']:
            assert sha(REPO/s['original_source'])==s['source_sha256']==sha(s['source'])
            assert sha(s['object'])==s['object_sha256'] and s['compile']['returncode']==0 and s['compile']['seconds']<20
        for e in r['build']['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for key in ('link','trial','cold'):assert r[key]['returncode']==0 and r[key]['seconds']<20
        assert r['cold']['stdout']==r['trial']['stdout']
    assert records['O0']['trial']['stdout']==records['O2']['trial']['stdout']
    r=records['O0'];t=rows(r['trial']['stdout'],'PREFIX_NATIVE')[0]
    assert t[1:4]==['1','1391','4'];q,value,error=map(quad,t[4:7]);word=mp.mpf(float(t[7]));word_error=mp.mpf(float(t[8]))
    assert q==3 and 0<error<mp.mpf('2e-15') and word_error>=error+abs(value-word)
    data=Path(r['input']).read_bytes();native=parse(data)
    source_record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(source_record.read_text())['runs']['calibrated-8']['stdout'];oracle=Oracle(text)
    matched=0
    for actual,frame in zip(native['frames'],oracle.frames,strict=True):
        assert actual['node']==frame['node']
        for ep in (0,1):
            suffix='begin' if ep==0 else 'end'
            for name,key in (('capacity','c'),('water','w')):
                assert list(map(mp.mpf,actual[name+'_'+suffix]))==frame[key+str(ep)]
            assert mp.mpf(actual['time'][ep])==frame['t'+str(ep)]
            assert mp.mpf(actual['time'][2+ep])==frame['th'+str(ep)]
            matched+=1
    matrix_word=7+2+5*2*2+2+5+1+2+2
    native_M=struct.unpack_from('<d',data,8*matrix_word)[0]
    assert oracle.cfg==list(map(mp.mpf,(.405,.055,2.129973435840454,.7873493975544719,1.,10.,.5,.5,native_M)))
    expected,estimate=oracle.full(q);difference=abs(value-expected)
    assert difference<=error+estimate
    control_work=int(rows(r['trial']['stdout'],'PREFIX_NATIVE_CONTROLS_PASS')[0][1]);assert control_work==4925
    assert oracle.work+1391+matched<=20000 and time.monotonic()-started<20
    result=dict(status='NATIVE_SELECTED_FULL_PREFIX_ORIGINAL_ORACLE_PASS_O0_O2',variants=records,
        query=str(q),value=str(value),allowance=str(error),reference=float(word),reference_error=float(word_error),
        independent_value=str(expected),independent_estimated_error=str(estimate),difference=str(difference),
        input_sha256=r['input_sha256'],source_record_sha256=sha(source_record),matched_native_source_endpoints=matched,
        native_prefix_work=1391,native_control_work=control_work,oracle_work=oracle.work,
        whole_independent_route_work=oracle.work+1391+matched,seconds=time.monotonic()-started,
        scope='Actual typed node1 original prescribed two-cell history prefix0..3, including uniform birth0 and all closed newborn cohorts. Exact O0/O2 and own native byte roundtrip, genuine budget/panel refusal and fresh retry, native-ready original-word identity negative. Query3 is not current query4. No state publication or stock-admitted source.',
        arithmetic='Conditional real128/libquadmath discs, degree12 analytic tail and ideal-Gauss14/rho4Cauchy bounds; independent analytic-age/tanh-sinh numerical oracle, not formal IEEE proof.',
        native_selected_prefix_integrated=True,native_reference_published=False,all_node_prefix_qualified=False,
        coupled_amounts_qualified=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['whole_independent_route_work'],result['difference'])
if __name__=='__main__':run()
