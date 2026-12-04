"""Both actual native current clocks, atomic ownership and independent truth."""
import json,time,struct,subprocess
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
from science03_original_node_oracle import OriginalNodeOracle
from audit_science03_pooled_stock_native import parse
ROOT=PREVIOUS.parent;RAW=ROOT/'reversal-publication'

def run():
    mp.mp.dps=75;started=time.monotonic();records={};folders={}
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    for opt in ('O0','O2'):
        p=RAW/f'{opt}-result.json';r=json.loads(p.read_text());records[opt]=r
        latest=sorted(RAW.glob(opt+'-[0-9][0-9][0-9]/result.json'))[-1];assert latest.read_bytes()==p.read_bytes();folders[opt]=latest.parent
        for field in ('input','negative','executable','link_response'):assert sha(r[field])==r[field+'_sha256']
        for s in r['sources']:
            assert sha(REPO/s['original_source'])==s['source_sha256']==sha(s['source'])
            assert sha(s['object'])==s['object_sha256'] and s['compile']['returncode']==0 and s['compile']['seconds']<20
            data=subprocess.check_output(['git','show',head+':'+s['original_source']],cwd=REPO)
            assert data.replace(b'\r\n',b'\n')==Path(s['source']).read_bytes().replace(b'\r\n',b'\n')
        for e in r['build']['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for key in ('link','trial','cold','projection'):assert r[key]['returncode']==0 and r[key]['seconds']<20
        assert r['cold']['stdout']==r['trial']['stdout']
        assert (latest.parent/'own-component.bin').read_bytes()==(latest.parent/'cold/own-component.bin').read_bytes()
    assert records['O0']['trial']['stdout']==records['O2']['trial']['stdout']
    assert records['O0']['projection']['stdout']==records['O2']['projection']['stdout']
    r=records['O0'];text=r['trial']['stdout'];t=rows(text,'PUBLICATION_NATIVE')[0]
    assert t[1:5]==['1','6551','6529','2'] and int(rows(text,'PUBLICATION_CONTROLS_PASS')[0][1])==19782
    projected=rows(r['projection']['stdout'],'PROJECTED_CLOCK')
    assert int(rows(r['projection']['stdout'],'PUBLICATION_PROJECTION_CONTROLS_PASS')[0][1])==17301
    data=Path(r['input']).read_bytes();native=parse(data)
    source_record=ROOT/'pooled-reference/O0-result.json';original=json.loads(source_record.read_text())['runs']['calibrated-8']['stdout']
    check=[];oracle_work=0;endpoint_work=0
    for node,t in enumerate(rows(text,'PUBLICATION_CLOCK'),1):
        assert int(t[1])==node
        word,error=map(lambda x:mp.mpf(float(x)),t[2:4]);assert 0<error<mp.mpf('2e-15')
        M=struct.unpack_from('<d',data,8*(40+node))[0];oracle=OriginalNodeOracle(original,node,M)
        for actual,frame in zip(native['frames'],oracle.frames,strict=True):
            for ep in (0,1):
                suffix='begin' if ep==0 else 'end'
                for name,key in (('capacity','c'),('water','w')):assert list(map(mp.mpf,actual[name+'_'+suffix]))==frame[key+str(ep)]
                assert mp.mpf(actual['time'][ep])==frame['t'+str(ep)] and mp.mpf(actual['time'][2+ep])==frame['th'+str(ep)];endpoint_work+=1
        expected,estimate=oracle.full(mp.mpf(4));difference=abs(word-expected);assert difference<=error+estimate
        pword,perror=map(lambda x:mp.mpf(float(x)),projected[node-1][2:4]);assert abs(pword-expected)<=perror+estimate
        if node==1:assert float(pword)==__import__('math').nextafter(float(word),float('inf')) and perror>error
        else:assert pword==word and perror==error
        oracle_work+=oracle.work
        assert 6551+oracle_work+endpoint_work<=20000 and time.monotonic()-started<20
        check.append(dict(node=node,reference=float(word),allowance=float(error),independent_value=str(expected),independent_estimated_error=str(estimate),difference=str(difference),oracle_work=oracle.work,
            projected_reference=float(pword),projected_allowance=float(perror)))
    before=list(struct.unpack('<'+'q'*(len(data)//8),data));output=(folders['O0']/'own-component.bin').read_bytes();after=list(struct.unpack('<'+'q'*(len(output)//8),output))
    changed=[i for i,(a,b) in enumerate(zip(before,after,strict=True)) if a!=b];assert changed==[39,40]
    for node in range(2):assert struct.unpack_from('<d',output,8*(39+node))[0]==check[node]['reference']
    assert output==(folders['O2']/'own-component.bin').read_bytes()
    result=dict(status='ORIGINAL_NATIVE_TWO_NODE_CURRENT_REFERENCE_ATOMIC_PUBLICATION_PASS_O0_O2',implementation=head,variants=records,checks=check,
        oracle_source=dict(source=str(Path(__file__).with_name('science03_original_node_oracle.py')),source_sha256=sha(Path(__file__).with_name('science03_original_node_oracle.py'))),
        input_sha256=r['input_sha256'],published_native_sha256=__import__('hashlib').sha256(output).hexdigest(),changed_native_word_indices_zero_based=changed,
        source_record_sha256=sha(source_record),native_work=6551,native_source_work=6529,native_control_work=19782,native_projection_control_work=17301,
        oracle_work=oracle_work,whole_independent_route_work=6551+oracle_work+endpoint_work,seconds=time.monotonic()-started,
        scope='Original prescribed two-cell schema3 history, both actual native current theoretical references at4. One6551visit proposal; actual original prefixes and native3..4windows paid. Only the two common-reference words change atomically. Genuine final-write refusal/unchanged state, fresh direct retry, wrong day/theta/config/native-ready reversal negatives, own component native re-read/idempotence, bounded oneULP monotonic projection and far-projection refusal. Component history publication, not accepted physical step or full-model restart.',
        arithmetic='Conditional real128/libquadmath guarded discs and analytic/ideal-Gauss guards; independent actual original-node analytic-age/tanh-sinh numerical oracles, not formal IEEE proof.',
        native_selected_all_node_current_reference_published=True,native_physical_step_committed=False,complete_native_potential=False,
        whole_coupled_source_qualified=False,amounts_inventory_qualified=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['whole_independent_route_work'])
if __name__=='__main__':run()
