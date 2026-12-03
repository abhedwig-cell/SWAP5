"""Independent immutable/current clock split on18literal original26 candidates."""
import json,time,struct
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'clock26-diagnostic';B=lambda x:D.from_float(float(x))
def load(p):return json.loads(Path(p).read_text())
def bits(x):return struct.pack('>d',float(x)).hex().upper()
def one(opt):
    started=time.monotonic();work=0
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000
    r=load(RAW/(opt+'-result.json'));decoded=load(RAW/(opt+'-frames.json'))
    actual=load(ROOT/'bounded-runtime-refusal26'/(opt+'-result.json'))
    assert r['trial']['seconds']<20 and r['trial']['returncode']==0 and r['public_module_bytes_exact']
    # Compare native owner, not the differently shaped one-step/retry stdout.
    assert r['initial_owner_sha256']==actual['retry_owner_sha256']=='0cef6de620713bcb467d94ade588b6df9e72fe2d4928911d53b076c1df94e048'
    lines=[l.split() for l in r['trial']['stderr'].splitlines()];groups=[]
    for l in lines:
        if not l:continue
        if l[0]=='REFINE21_CONFIGURED':groups.append(dict(configured=l,candidates=[],derivatives=[],sources=[]))
        elif l[0]=='REFINE21_CANDIDATE_BEGIN':groups[-1]['candidates'].append(l)
        elif l[0]=='CLOCK26_DERIV':groups[-1]['derivatives'].append(l)
        elif l[0]=='REFINE128_PROVIDER':groups[-1]['sources'].append(l)
    assert len(groups)==2 and all(len(g['derivatives'])==len(g['candidates'])==9 for g in groups)
    assert groups[-1]['sources'][-1][1:8]==['8','1','16146','F','828','0','0']
    text=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();ts=B(text[0].split()[1])
    scalar_file=next(p for p in Path(r['folder']).glob('point-*.parameters.txt') if '-builder-' not in p.name)
    scalars=list(map(B,scalar_file.read_text().split()));alpha,normal,smax=scalars[8],scalars[9],scalars[27]
    nq=int(text[1]);q=[tuple(map(B,l.split())) for l in text[2:2+nq]]
    eps=D(2)**-52;cases=[];prefix=None;native_prefix=None
    for group in groups:
        for candidate,diag in zip(group['candidates'],group['derivatives']):
            key='point-builder-'+bits(candidate[1])+'-'+bits(candidate[2])+'-'+candidate[4]
            captured=decoded['runs'][key+'.macro'];rows=[l.split() for l in captured['trial']['stdout'].splitlines()]
            owner=next(l for l in rows if l[0]=='ARRIVAL15_OWNER');Mref=B(owner[3]);C=B(owner[4]);height=B(1);diam=B(10)
            frames=[list(map(B,l[2:])) for l in rows if l and l[0]=='ARRIVAL15_FRAME'];assert len(frames)==52
            old=frames[:-1];current=frames[-1]
            if prefix is None:prefix=old
            assert prefix==old,'every literal candidate must have the same complete old frames'
            if native_prefix is None:native_prefix=diag[8]
            assert native_prefix==diag[8] and int(diag[6])-int(diag[5])==552 and int(diag[7])-int(diag[6])==12
            exact=D(0)
            for f in old:
                pay();t0,t1,th0,th1,w0,w1=f;width=w1-w0
                if width==0:continue
                d0=ts-th0;d1=ts-th1;delta=d1-d0;qa=qb=post=D(0)
                assert min(d0,d1)>0
                for x,w in q:
                    pay();u=(x+1)/2;v=u*u;z=d0+delta*(1-v)
                    qa+=w*v*D('1.5')*d0**alpha
                    qb+=w*v*(D('1.5')*z**alpha+alpha*delta*(1-v)*z**(alpha-1))
                    post+=w/2*max(d0,d1)**alpha
                assert min(qa,qb)>0
                factor=4/diam*(1-C/height).sqrt()*width*smax/(normal**alpha*Mref*(t1-t0).sqrt())
                exact+=factor*max(qa,qb,post)
            native=D(diag[8]);assert exact<=native and native-exact<abs(native)*D('1e-12')
            cases.append(dict(key=key,candidate_sha256=captured['input_sha256'],old_frame_count=len(old),
                independent_old_derivative_sum=str(exact),native_old_derivative_sum=diag[8],native_padded_global_derivative=diag[10],
                historical_work=552,current_and_initial_seed_work=12,begin=candidate[1],end=candidate[2]))
    assert len(cases)==18
    elapsed=time.monotonic()-started;assert elapsed<20
    native={p.name:sha(p) for p in Path(r['folder']).glob('*.bin') if not p.name.startswith('point-')}
    return dict(cases=cases,groups=groups,native=native,work=work,seconds=elapsed)
def run():
    with localcontext() as c:
        c.prec=100;profiles={o:one(o) for o in ('O0','O2')}
    a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
    result=dict(status='ORIGINAL26_IMMUTABLE_CLOCK_PREFIX_18CANDIDATES_AND_PAID_CACHE_CONTRACT_QUALIFIED',profiles=profiles,
        diagnosis='Full26physicalstep finishes, firsthalf fails ninthsource. Each of18actualsourcecalls spends552on identical51oldframes and12on current/initialseed completion. Exact real128historical accumulator string is identical across both proposals/all18candidates; global bound changes with currentcohort. Final refusedsource now has literal native builder capture. Read-only trace preserves accepted25owner/O0/O2exact; no source or state mutation.',
        contract='Prepare an opaque real128chronological old-cohort accumulator/earliest/found once per physicalproposal, with actual original shape/frozen source work paid. Bind through existing exact history_reference_prefix_t validator to physics/config/source rule, lineage/revision/schema/epoch, every oldframe word/index, matrix reference volume, proposalbegin/end and one admissible newframe. Reuse ONLY this immutable old sum, retaining real128 summation order; evaluate currentcohort and inherited seed and final globalpad freshly at each query. Include actual construction/binding/lookup work in same20000physical budget. Unsupported/mismatched caches provide no bound and retain original charged scan; exhaustion remains refusal. No accepted state/native layout/source/default/tolerance/cap change; only explicit policy2 prepares the cache. Fresh dependentABI required for a new opaque type/optional argument.',
        limits='IndependentDecimal100actual source8/raw51oldframes+current against native padded derivative sum,18literal native/codec roundtrips. Conditional finite-rule/arithmetic certificate, not formalIEEE/globalODE or a completed128trajectory. Exact real128 cache-copy equality and negative binding/budget/rollback/native qualification still required before integration.',
        implementation_pending=True,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('independentwork',a['work'])
if __name__=='__main__':run()
