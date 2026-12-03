"""Exact memo values, original authority, negative bindings and paid rollback gates."""
import json
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'past-begin-cache20';PARENT=PREVIOUS.parent/'past-begin-contract20'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    r=load(RAW/(opt+'-result.json'));assert r['native']['returncode']==0 and r['native']['seconds']<20
    assert sha(r['source'])==r['source_sha256'] and sha(r['cache_source'])==r['cache_source_sha256']
    lines=[l.split() for l in r['native']['stdout'].splitlines()]
    refused=[t for t in lines if t[0]=='PAST_MEMO_BINDING_REFUSED'];assert [int(t[1]) for t in refused]==list(range(1,35))
    cases=[list(map(int,t[1:])) for t in lines if t[0]=='PAST_MEMO_CASE'];assert cases==[[1,334,0,8],[2,22,8,0],[3,22,8,0]]
    final=list(map(int,next(t[1:] for t in lines if t[0]=='PAST_MEMO_PASS')));assert final==[11,334,22,2870]
    assert any(t[0]=='PAST_MEMO_CONTEXT_NEGATIVES_PASS' for t in lines)
    origin=[t[2:] for t in lines if t[0]=='PAST_ORIGIN'];old=load(PARENT/(opt+'-result.json'))
    assert origin==[l.split()[2:] for l in old['native']['stdout'].splitlines() if l.startswith('PAST_ORIGIN')]
    packets={p.name:sha(p) for p in Path(r['folder']).glob('*.bin')}
    assert packets['owner-roundtrip.bin']==r['source_checkpoint_sha256']=='b295c0f2ba79de5ab62e02fa9f7c12ae2170d93863e5f73fbec1de67bb22a48c'
    for key in ('prefix-macro.bin','prefix-matrix.bin'):assert packets[key]==sha(Path(old['folder'])/key)
    result=dict(status='NODE_LOCAL_PAST_BEGIN_MEMO_EXACT_VALUES_ERROR_BINDING_AND_TRUE_BUDGET_ROLLBACK_QUALIFIED_COUPLED_INTEGRATION_PENDING',source_checkpoint_sha256=r['source_checkpoint_sha256'],packets=packets,cases=cases,context_work=11,first_paid_batch_work=334,reused_batch_work=22,aggregate_diagnostic_work=2870,wrong_bindings=34,
      algorithm='Opaque node-local accepted-prefix snapshot plus exact full source configuration. Only node frames/indices are stored; entire macro history is not duplicated per node. One batch validates candidate identity/revision/epoch/horizon/reference-volume/config, exact old node prefix and permitted fixed-geometry tail before all historical lookups. First miss uses the original full evaluate_history_reference on the actual candidate, preserving reference/error bits. Values become memo state only if the entire paid batch succeeds. No accepted/native state, current source/flux/head/stock caching or cross-proposal work sharing.',
      qualification='Same original full native owner decoded/read-write exact;3original native-builder controls vary current theta and added water.24reference/error comparisons pass exactly, alloriginal authority unchanged.34wrong bindings including config arrays, identities, indices, prefix and tail refuse before lookup. Nonconstant geometry and capacity>=height contexts refuse. Constructor/first-miss/hit batch limits one below measured genuinely refuse; failed first-miss batch publishes no memo values and next complete call pays8freshmisses. Subsequent original hit batch still exact.11context+334first+22repeatwork, total2870including original source controls and negative tests; O0checked/trapped and plainO2exact, all native calls below20seconds.',
      measured_opportunity='Original measured12repeatGPcalls pay3744historicalreferencework. The standalone memo would pay11context+334first+11*22=587for corresponding complete batches, gross3157saved before other integration bookkeeping. This is not a measured coupled admission or32step completion claim.',
      limitations='Source-only memo unit; GP/provider callers unchanged and full coupled cache ABI/restart/regression qualification pending. Original day66 UNKNOWN, full scientificRouteC, default owned-material operator remains off. No original field period launched. Superseded unqualified preliminary test source/rawstdout retained, with explicit superseded binary provenance limitation in raw/preliminary/SCOPE.txt; final build/output paths are unique and actual final source/object/executable bytes pinned.',
      next='Connect this qualified batch to existing physical-proposal workspace only when a node has actual older grown supports. Preserve optional original GP path and all fresh source/error/phase/mass/native gates. Rebuild affected cache ABI with exact source/object/module provenance, then same original32steproute, original16stepcontrols and real rejection/rollback/native/directretry within unchanged20k/64/256/20seconds.',full_macro_goal_achieved=False)
    (RAW/(opt+'-audit.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,result['status']);return result
if __name__=='__main__':
    a=run('O0');b=run('O2');assert a==b
