"""Persisted original node2 clipped prefix and unchanged node1 regression."""
import json,time,struct,subprocess
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_geometry_integral import quad
from qualify_science03_pooled_point_source import rows
from science03_original_node_oracle import OriginalNodeOracle
from audit_science03_pooled_stock_native import parse
ROOT=PREVIOUS.parent;RAW=ROOT/'clipped-prefix-native'

def run():
    mp.mp.dps=75;started=time.monotonic();records={}
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    for opt in ('O0','O2'):
        r=json.loads((RAW/f'{opt}-result.json').read_text());records[opt]=r;assert r['selected_node']==2
        for field in ('input','negative','executable','link_response'):assert sha(r[field])==r[field+'_sha256']
        for s in r['sources']:
            assert sha(REPO/s['original_source'])==s['source_sha256']==sha(s['source'])
            assert sha(s['object'])==s['object_sha256'] and s['compile']['returncode']==0 and s['compile']['seconds']<20
            data=subprocess.check_output(['git','show',head+':'+s['original_source']],cwd=REPO)
            assert data.replace(b'\r\n',b'\n')==Path(s['source']).read_bytes().replace(b'\r\n',b'\n')
        for e in r['build']['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for key in ('link','trial','cold'):assert r[key]['returncode']==0 and r[key]['seconds']<20
        assert r['cold']['stdout']==r['trial']['stdout']
        previous=json.loads((ROOT/'reversal-prefix-native'/f'{opt}-002/result.json').read_text()) if opt=='O0' else json.loads((ROOT/'reversal-prefix-native/O2-001/result.json').read_text())
        current=json.loads((ROOT/'reversal-prefix-native'/f'{opt}-result.json').read_text())
        assert current['trial']['stdout']==current['cold']['stdout']==previous['trial']['stdout']
        for s in current['sources']:assert sha(REPO/s['original_source'])==s['source_sha256']
    assert records['O0']['trial']['stdout']==records['O2']['trial']['stdout']
    r=records['O0'];t=rows(r['trial']['stdout'],'PREFIX_NATIVE')[0];assert t[1:4]==['1','1381','4']
    q,value,error=map(quad,t[4:7]);word=mp.mpf(float(t[7]));word_error=mp.mpf(float(t[8]))
    assert q==3 and 0<error<mp.mpf('2e-15') and word_error>=error+abs(value-word)
    data=Path(r['input']).read_bytes();native=parse(data)
    source_record=ROOT/'pooled-reference/O0-result.json';text=json.loads(source_record.read_text())['runs']['calibrated-8']['stdout']
    native_M=struct.unpack_from('<d',data,8*42)[0];oracle=OriginalNodeOracle(text,2,native_M);matched=0
    for actual,frame in zip(native['frames'],oracle.frames,strict=True):
        assert actual['node']==frame['node']
        for ep in (0,1):
            suffix='begin' if ep==0 else 'end'
            for name,key in (('capacity','c'),('water','w')):assert list(map(mp.mpf,actual[name+'_'+suffix]))==frame[key+str(ep)]
            assert mp.mpf(actual['time'][ep])==frame['t'+str(ep)] and mp.mpf(actual['time'][2+ep])==frame['th'+str(ep)];matched+=1
    expected,estimate=oracle.full(q);difference=abs(value-expected);assert difference<=error+estimate
    assert int(rows(r['trial']['stdout'],'PREFIX_NATIVE_CONTROLS_PASS')[0][1])==4895
    assert oracle.work+1381+matched<=20000 and time.monotonic()-started<20
    result=dict(status='ORIGINAL_CLIPPED_NODE2_NATIVE_PREFIX_PASS_O0_O2',implementation=head,variants=records,
        oracle_source=dict(source=str(Path(__file__).with_name('science03_original_node_oracle.py')),source_sha256=sha(Path(__file__).with_name('science03_original_node_oracle.py'))),
        input_sha256=r['input_sha256'],source_record_sha256=sha(source_record),query=str(q),value=str(value),allowance=str(error),reference=float(word),reference_error=float(word_error),
        independent_value=str(expected),independent_estimated_error=str(estimate),difference=str(difference),native_prefix_work=1381,native_controls_work=4895,
        oracle_work=oracle.work,whole_independent_route_work=oracle.work+1381+matched,seconds=time.monotonic()-started,matched_source_endpoints=matched,
        node1_regression='Exact unchanged native O0/O2 values, allowances,1391visits/fourpanels and4925control visits.',
        scope='Original prescribed two-cell schema3 history, individual original node2 prefix0..3. Full old domain1, old1/2 domain2 plus clipped closed-newborn chart. Same kernel with explicit higher returned tail, same reference/inventory/budget gates. Actual native word roundtrip; genuine final-cap/panel refusal and fresh exact recovery. Separate node prefixes are not atomic all-node current publication.',
        arithmetic='Conditional real128/libquadmath guarded discs and analytic/ideal-Gauss guards; independent original-column analytic-age/tanh-sinh numerical oracle, not formal IEEE proof.',
        native_node2_prefix_qualified=True,both_individual_original_node_prefixes_qualified=True,native_reference_published=False,
        whole_coupled_source_qualified=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['whole_independent_route_work'],result['difference'])
if __name__=='__main__':run()
