"""Independent exact native word/stock and bounded counter publication audit."""
import json,struct
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_pooled_stock_native import parse
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-reference-publication'
def load(p):return json.loads(Path(p).read_text())
def words(data):return struct.unpack('<'+'q'*(len(data)//8),data)
def values(data,start,n):return struct.unpack_from('<'+'d'*n,data,8*start)
def clock_rows(text,label):return [l.split() for l in text.splitlines() if l.startswith('PUB_CLOCK '+label+' ')]
def run():
    mp.mp.dps=90;variants={};checks=[]
    node2=load(ROOT/'pooled-enclosure-column/audit.json')['node2_oracles']["4"]
    node1=json.loads(load(ROOT/'pooled-reference/oracle-calibrated-4.json')['stdout'])
    truths=[mp.mpf(node1['value']),mp.mpf(node2['value'])]
    for opt in ('O0','O2'):
        r=load(RAW/f'{opt}-result.json');variants[opt]=r;folder=Path(r['folder'])
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source'])
            assert sha(e['object'])==e['object_sha256']
        original=Path(r['input']).read_bytes();published=(folder/'warm/retry.bin').read_bytes()
        assert sha(r['input'])==r['input_sha256'] and sha(folder/'warm/retry.bin')==r['published_sha256']
        p0=parse(original);p1=parse(published);nd,n=p0['domains'],p0['nodes']
        common_start=7+nd+5*nd*n+n+5+1+n
        changed=[i for i,(a,b) in enumerate(zip(words(original),words(published))) if a!=b]
        assert len(original)==len(published) and changed==list(range(common_start,common_start+n))
        common=values(published,common_start,n)
        assert all(x>0 for x in common) and p0['water']==p1['water'] and p0['capacity']==p1['capacity'] and p0['frames']==p1['frames']
        macro0=sum(map(F.from_float,p0['water']),F(0));macro1=sum(map(F.from_float,p1['water']),F(0));assert macro0==macro1
        for name in ('direct.bin','idempotent.bin'):assert (folder/'warm'/name).read_bytes()==published
        for label in ('cold','recovery'):assert (folder/label/'cold.bin').read_bytes()==published
        assert (folder/'warm/rejected-owner.bin').read_bytes()==original
        assert (folder/'warm/prior-high.bin').read_bytes()==(folder/'warm/prior-high-after.bin').read_bytes()
        assert (folder/'warm/projection-input.bin').read_bytes()==(folder/'warm/projection-output.bin').read_bytes()
        warm=r['runs']['warm']['stdout'];reports={t[1]:t for t in (l.split() for l in warm.splitlines() if l.startswith('PUB_REPORT '))}
        late=reports['late-refusal'];assert late[2:6]==['2','19961','19954','2'] and late[-3:]==['F','F','publication-budget']
        for label in ('retry','direct','idempotent'):
            t=reports[label];assert t[2:6]==['1','19970','19954','2'] and t[-3:]==['T','T','complete']
        for label,stage in (('wrong-time','candidate-time'),('wrong-theta','candidate-theta'),('wrong-physics','configuration'),('legacy-rule','legacy-source-rule')):
            t=reports[label];assert int(t[4])==0 and t[-3:]==['F','F',stage] and not clock_rows(warm,label)
        high=reports['incompatible-counter'];assert high[2]=='4' and high[-1]=='reference-monotonicity' and not clock_rows(warm,'incompatible-counter')
        for label,path in (('retry',folder/'warm/retry.bin'),('projection',folder/'warm/projection-output.bin')):
            clocks=clock_rows(warm,label);assert len(clocks)==n
            native_common=values(path.read_bytes(),common_start,n)
            for i,t in enumerate(clocks):
                value=mp.mpf(float(t[3]));error=mp.mpf(float(t[4]));assert float(t[3])==native_common[i]
                assert abs(value-truths[i])<=error<=mp.mpf(float(2e-15)) and t[-2:]==['T','T']
                checks.append(dict(opt=opt,label=label,node=i+1,error=str(abs(value-truths[i])),allowance=str(error)))
        projection=values((folder/'warm/projection-output.bin').read_bytes(),common_start,n)
        assert projection[0]>common[0] and projection[1]==common[1]
        assert words((folder/'warm/projection-output.bin').read_bytes())[common_start]==words(published)[common_start]+1
        for label,t in r['runs'].items():assert t['returncode']==0 and t['seconds']<20
        checks.append(dict(opt=opt,native_published_sha256=r['published_sha256'],words=len(original)//8,changed_word_indices=changed,
            common_reference=list(common),macro_stock_exact_fraction=str(macro0),nonreference_native_words_exact=True))
    assert variants['O0']['published_sha256']==variants['O2']['published_sha256']
    assert all(variants['O0']['runs'][label]['stdout']==variants['O2']['runs'][label]['stdout'] for label in variants['O0']['runs'])
    result=dict(status='ATOMIC_SCHEMA3_TRIAL_REFERENCE_PUBLICATION_LATE_REFUSAL_AND_OWN_COLD_PASS_O0_O2',
        source_base_commit='d2c63c7287ccf62dff792718d4a5177b89df5485',variants=variants,independent_checks=checks,
        current_reference_completed=True,source_work=19954,total_publication_work=19970,late_limit=19960,late_refusal_work=19961,
        maximum_native_route_seconds=max(t['seconds'] for r in variants.values() for t in r['runs'].values()),
        arithmetic='Conditional real128/libquadmath reconstruction and monotone interval representative. Independent native words/Fraction stock and high-precision reference controls; not formal IEEE/libm proof.',
        scope='Completion of theoretical counters in a caller-owned prescribed trial history. No physical water step accepted, no stock/clock/frame/birth-map change and no full source receipt or runtime admission.',
        physical_exchange_qualified=False,whole_coupled_source_budget_qualified=False,closed_epoch_composition_qualified=False,
        schema3_FMR_restart_admitted=False,current198_runtime_integration=False,native_layout_changed=False,production_changed=False,
        original_model_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status']);print('native',variants['O0']['published_sha256'],'maximum native route',result['maximum_native_route_seconds'])
if __name__=='__main__':run()
