"""Independent exact-source prefix checks and measured repeated ordinary query cost."""
import json,time,collections
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;PARENT=ROOT/'time-refine20';RAW=ROOT/'past-begin-contract20'
B=lambda x:D.from_float(float(x))
def power(x,a):return (x.ln()*a).exp()
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    start=time.monotonic();native=load(RAW/(opt+'-result.json'));cost=load(PARENT/(opt+'-ordinary-cost.json'));base=load(PARENT/(opt+'-result.json'))
    assert native['native']['returncode']==0 and native['source_checkpoint_sha256']=='b295c0f2ba79de5ab62e02fa9f7c12ae2170d93863e5f73fbec1de67bb22a48c'
    for i,run in enumerate(cost['runs']):assert run['stdout']==base['runs'][i]['stdout'] and run['returncode']==base['runs'][i]['returncode']!=0 and run['seconds']<20
    assert cost['public_modules_exact'] and cost['diagnostics_only']
    target=1+5*2**-20;begin=1+4*2**-20
    logs=[l.split() for l in cost['runs'][0]['stderr'].splitlines()]
    query=[t for t in logs if t and t[0]=='ORDINARY_PAST_BEGIN' and float(t[2])==target]
    source=[t for t in logs if t and t[0]=='ORDINARY_SOURCE' and float(t[1])==target]
    candidate=[t for t in logs if t and t[0]=='ORDINARY_CANDIDATE' and float(t[1])==target]
    prefix=[t for t in logs if t and t[0]=='ORDINARY_PREFIX' and float(t[1])==begin]
    assert len(source)==12 and len(query)==96 and len(candidate)==13 and prefix[0][3:5]==['502','540']
    assert all(t[7:9]==['T','1'] for t in source) and candidate[-1][2:]==['37','15719','F']
    repeated=collections.Counter(tuple(t[3:]) for t in query);assert len(repeated)==8 and set(repeated.values())=={12}
    assert sum(int(t[4]) for t in query)==3744
    full_rows=[l.split() for l in native['native']['stdout'].splitlines()];origin=[t for t in full_rows if t[0]=='PAST_ORIGIN'];tails=[t for t in full_rows if t[0]=='PAST_TAIL'];assert len(origin)==8 and len(tails)==24
    assert int(next(t[1] for t in full_rows if t[0]=='PAST_BEGIN_PREFIX_CONTRACT_PASS'))==1640
    expected={float(t[2]):t for t in origin}
    for t in query:
        o=expected[float(t[3])];assert float(t[6])==float(o[3]) and float(t[7])==float(o[4]) and int(t[4])==int(o[5])+1
    for t in tails:
        o=origin[int(t[2])-1];assert float(t[4])==float(o[2]) and float(t[5])==float(o[3]) and float(t[6])==float(o[4]) and int(t[7])==int(o[5])+1
    # Complete native read/write fixes the actual carrier. The raw diagnostic
    # frame table is the same accepted owner; take the last complete occurrence.
    table={}
    for l in base['runs'][0]['stdout'].splitlines():
        t=l.split()
        if t and t[0]=='ARRIVAL_FMR_FRAME' and t[2]=='1':table[int(t[1])]=list(map(B,t[4:]))
    frames=[f for _,f in sorted(table.items())];assert len(frames)==9 and frames[-1][1]==B(begin)
    inp=(PARENT/(opt+'-input.txt')).read_text().splitlines();nq=int(inp[1]);assert nq==8
    rule=[list(map(B,t.split())) for t in inp[2:2+nq]]
    ts=B(.405);tr=B(.055);S=B(2.129973435840454);alpha=B(.7873493975544719);M=B(.95);C=B(.05);gamma=D(4)/10*(1-C).sqrt()
    initial=S*power((ts-frames[0][2])/(ts-tr),alpha);independent=[];work=0
    for o in origin:
        now=B(o[2]);ref=gamma*initial*frames[0][6]/M*now.sqrt();work+=1
        for f in frames:
            begin,end,t0,t1,C0,C1,left,right=f
            assert C0==C1==C
            if now<=begin:break
            elapsed=min(now,end)-begin;width=(right-left)*elapsed/(end-begin)
            if width==0:continue
            for x,w in rule:
                work+=1;v=(x+1)/2;frac=elapsed/(end-begin)*(1-v*v);deficit=ts-t0+(t0-t1)*frac
                ref+=gamma/M*width*w*v*S*power(deficit/(ts-tr),alpha)*(now-min(now,end)+elapsed*v*v).sqrt()
        value=B(o[3]);allowance=B(o[4]);difference=abs(value-ref);assert difference<=allowance
        independent.append(dict(day=o[2],native_reference=str(value),independent_reference=str(ref),absolute_difference=str(difference),native_error_allowance=str(allowance)))
    assert work<20000 and time.monotonic()-start<20 and native['native']['seconds']<20
    packets={p.name:sha(p) for p in Path(native['folder']).glob('*.bin')}
    result=dict(status='ORDINARY_COST_EXACT_PAST_BEGIN_REFERENCE_PREFIX_INVARIANCE_AND_INDEPENDENT_CONSTANT_GEOMETRY_CONTRACT_QUALIFIED',source_checkpoint_sha256=native['source_checkpoint_sha256'],packets=packets,
       measured=dict(preflight_work=4282,remaining_ordinary_limit=15718,prefix_preparation=502,prefix_configuration_ending_work=540,successful_same_state_source_calls=12,source_work_by_call=[int(t[5]) for t in source],candidate_calls=13,final_failed_candidate_work=37,final_provider_work=15719,unique_past_queries=8,identical_repeats_per_query=12,past_query_work=3744,accepted_prefix_query_work=304,maximum_gross_repeated_work_before_binding=3440),
       native_test='Complete actual original uniform20step004nativeowner read/write exact before extraction. Original candidate builder constructs3controlled admissible UNSAT tails from this owner (unchanged theta,25percent and75percent of remaining theta gap); these are source-history invariance controls, not solved hydraulic trials. All8past-begin reference/error words equal accepted-prefix queries exactly across24tailqueries. Appended current validation frame adds exactly1work per rawquery.1640aggregate native source/candidate/initialization work, O0/O2exact, below20seconds. No state/candidate publication or original owner mutation.',
       invariant='For a valid fixed-geometry epoch, query_day<=accepted_day and a valid appended tail starting ataccepted_day, all reference source contributions have birth/anchor no later thanquery_day. New tail contributes none. The complete validation scan still checks tail continuity, legaltheta/wetness and fixed totalcapacity. npieces, positive accumulation order and per-piece constant-geometry roundoff are identical. source_tolerance depends on totalnf but is unused in the constant-geometry contribution branch. Hence accepted-prefix reference and error_allowance equal the extended-candidate values bit for bit; work counts differ by the validation scan. Variablegeometry, drying, epoch/lineage/config/rule changes or invalid tails are outside this theorem.',
       independent=independent,independent_source_terms=work,seconds=time.monotonic()-start,
       proposed_contract='Prepare an opaque read-only past-begin reference plan from the exact immutable accepted owner/config/node/epoch and original per-node frame indices, paying each original reference query. Bind a candidate only after validating its exact old prefix and permitted fixed-geometry appended tail; validate all relevant config/lineage/revision/day/indices/activation/reference-volume fields. Reuse reference/error values only, with distinct paid binding/lookup work. Keep Tcurrent, physical old/young integrals and all actual same-state source/uncertainty/commit guards fresh. No trial flux/head/stock caching, no accepted/native codec state, no budget reset or cross-proposal reuse. Unsupported plan/candidate stays UNKNOWN and uses fully paid original path or refuses. Require wrong-binding, real budget refusal, rollback/restart and direct controls before integration.',
       next='Implement only the derived immutable accepted-prefix reference plan in the existing owned solver workspace, qualify same exact reference/error bits and rejection of changed ownership/config/tail under O0/O2. Then test the same original fifth uniform20proposal and full32steprequestedroute within unchanged limits. No Jacobian/physics/source quadrature/tolerance change.',full_macro_goal_achieved=False)
    (RAW/(opt+'-audit.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,result['status']);return result
if __name__=='__main__':
    with localcontext() as c:
        c.prec=100;a=run('O0');b=run('O2');assert a['packets']==b['packets'] and a['measured']==b['measured'] and a['independent']==b['independent']
