"""Fresh ABI, native/default preservation, independent ledgers and real recovery."""
import json,zlib
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,COMPILER,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-policy'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label,stream='stderr'):return [l.split() for l in t[stream].splitlines() if l.lstrip().startswith(label)]
def tree(folder):return {p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*.bin')}
def run():
    independent=load(ROOT/'arrival15-policy-diagnostic/independent-root.json');profiles={};ch=sha(COMPILER)
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));b=r['build'];d=load(ROOT/'arrival15-policy-diagnostic'/(opt+'-result.json'))
        rec=load(ROOT/'arrival15-policy-recovery'/(opt+'-result.json'));g=load(ROOT/'arrival15-policy-guards'/(opt+'-result.json'))
        assert b['complete'] and b['fresh_compilations']==len(b['objects'])==198
        for e in b['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and e['compiler_sha256']==ch
            assert e['recipe']['returncode']==0 and e['recipe']['seconds']<e['compiler_preparation_timeout_seconds']
            for p,h in e['modules'].items():assert sha(p)==h
        assert d['public_module_bytes_exact'] and d['all_prior_stdout_and_native_bytes_exact']
        for t in [*r['runs'].values(),d['trial'],g['trial'],*rec['runs'].values()]:assert t['returncode']==0 and t['seconds']<20
        physical=rows(d['trial'],'ARRIVAL15_PHYSICAL');assert [int(a[3]) for a in physical]==[14432,14590,794]
        temporal=rows(d['trial'],'ARRIVAL15_TEMPORAL');assert len(temporal)==1 and float(temporal[0][3])==2**-54
        rootrows=rows(d['trial'],'ARRIVAL15_ROOT ');assert len(rootrows)==2
        for row in rootrows:
            lo,hi,rl,rh,error,margin=map(float,row[1:]);assert hi-lo==2**-52 and rl>error>0 and rh<-error and margin>0
        ledgers=[]
        with localcontext() as c:
            c.prec=100;B=lambda v:D.from_float(float(v));F=B(.95)
            event={tuple(map(B,l[1:3])):list(map(B,l[1:])) for l in rows(d['trial'],'ARRIVAL15_LEDGER')}
            for data,a in zip(rows(d['trial'],'MATERIAL_INTERVAL_DIAGNOSTIC'),physical):
                vals=list(map(B,data[3:]));begin,end=vals[:2];dt=end-begin
                assert B(a[1])==begin and B(a[2])==dt
                source_error=dt*B(a[4]);matrix=[F*(vals[8+i]-vals[4+i]) for i in range(2)]
                independent_source_error=source_error
                if data[1]=='1':
                    ev=event[(begin,end)];at=ev[2];left=ev[3:5];right=ev[5:7]
                    face=(at-begin)*F*(left[1]-left[0]-1)+(end-at)*F*(right[1]-right[0]-1)
                    assert right==vals[6:8] and ev[7:9]==vals[14:16] and ev[9]==source_error
                    proof=independent['profiles'][opt]['proofs'][str(at)];lo,hi=map(D,proof['source_interval'])
                    signs=[list(map(B,t[1:])) for t in rows(d['trial'],'ARRIVAL15_SIGN ') if B(t[1])==at]
                    assert signs
                    # The independent complete source interval is deliberately
                    # coarser; also enforce the actual cell gates with THAT
                    # larger source allowance, not only the native allowance.
                    independent_source_error=max(source_error,(at-begin)*max(max(abs(s[5]-lo),abs(hi-s[5])) for s in signs))
                else:face=dt*F*(vals[7]-vals[6]-1)
                cell=[matrix[0]-face-dt*vals[14],matrix[1]+face-dt*vals[15]]
                cp=sum(vals[12+i]-vals[10+i] for i in range(2))-dt*(1-vals[14]-vals[15])
                total=sum(matrix)+sum(vals[12+i]-vals[10+i] for i in range(2))-dt
                assert max(map(abs,cell))+independent_source_error<D('2e-15')
                assert abs(cp)+independent_source_error<D('2e-15') and abs(total)<D('2e-14')
                ledgers.append(dict(begin=str(begin),end=str(end),physical_work=int(a[3]),cell_cm=list(map(str,cell)),cp_cm=str(cp),inventory_cm=str(total),
                    native_source_error_cm=str(source_error),independent_coarser_source_allowance_cm=str(independent_source_error)))
        assert len(ledgers)==len(inventory([d['trial']]))==3
        guards=rows(g['trial'],'ARRIVAL15_HELPER_GUARD','stdout');assert len(guards)==12
        assert guards[0][2]=='T' and all(t[2]=='F' and float(t[3])==float(t[4])==0 for t in guards[1:])
        assert guards[-1][-2:]==['2','2'];ctxguards=rows(g['trial'],'ARRIVAL15_CONTEXT_GUARD','stdout');assert len(ctxguards)==8
        original=load(ROOT/'young14-box-reference'/(opt+'-result.json'));reference={}
        folder=Path(r['folder'])
        for case in ('reference-16-policy0','reference-16-policy2','reference-32-policy2'):
            old=Path(original['cases'][case.removeprefix('reference-')]['folder'])
            comparison={}
            for mode in ('write','read'):
                actual=tree(folder/(case+'-'+mode));before=tree(old/mode);assert actual==before,(case,mode)
                comparison[mode]=actual
            assert sha(folder/(case+'-checkpoint.bin'))==sha(old/'checkpoint.bin')
            reference[case]=comparison
        # DefaultS7host and every current candidateS7native remain exact too.
        baseline=load(ROOT/'young14-runtime'/(opt+'-result.json'));oldfolder=Path(baseline['folder'])
        for mode in ('original','write','read'):assert tree(folder/('fmr-'+mode))==tree(oldfolder/('fmr-'+mode))
        retry=rows(rec['runs']['retry-reject-retry'],'FMR_SOURCE','stdout');assert len(retry)==2
        assert all(t[1]=='14588' and t[3]=='work-limit' for t in retry)
        assert all(t[4:7]==['F','F','F'] for t in rows(rec['runs']['retry-reject-retry'],'REFINE_ADMISSION','stdout'))
        for key in ('retry-direct','retry-cold'):
            assert rows(rec['runs'][key],'FMR_SOURCE','stdout')==retry[-1:]
        assert rec['retry_owner_sha256']==r['cases']['own15']['initial_sha256']
        assert rec['own15_sha256']==r['cases']['own15']['owner_sha256'] and rec['own16_sha256']!=rec['own15_sha256']
        source=Path(next(e['source'] for e in b['objects'] if e['original_source'].endswith('mod_macropore_arrival_source.f90'))).read_text()
        location=Path(next(e['source'] for e in b['objects'] if e['original_source'].endswith('mod_macropore_arrival_location.f90'))).read_text()
        assert 'keep_exact=.false.' in source and 'if(present(retain_exact_prefix))keep_exact=retain_exact_prefix' in source
        assert location.count('retain_exact_prefix=policy_kind==ARRIVAL_SOURCE_TWO_SIDED')==1
        profiles[opt]=dict(native=tree(folder),reference_native=reference,ledgers=ledgers,stable_retention_inventory=inventory([d['trial']]),
            temporal=temporal,helper_guards=guards,context_guards=ctxguards,roots=rootrows,
            own15_sha256=rec['own15_sha256'],own16_sha256=rec['own16_sha256'],retry_sha256=rec['retry_owner_sha256'],
            full64=r['cases']['prefix64-64-policy2'],actual_physical_work=[int(t[3]) for t in physical])
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_EXPLICIT_POLICY_EXACT_PREFIX_STEP15_SOURCE_ROOT_LEDGER_RECOVERY_REFERENCE_AND64_QUALIFIED',profiles=profiles,
        ABI='198freshcompilationsperprofile against the changed optional public interface; checked/trapped O0andO2. All actual source/compiler/object/module hashes validated. Policies0/1retain old compressed completion by default; only policy2requests exact positive roots. No accepted/native state/codec/default physical-option change.',
        evidence='Independent complete conservative source intervals prove both native adjacent root signs; independent actualtheta+macrostock cell/CP/total inventory, including an independently coarser source allowance, pass all3physical intervals. Same root consumed by left/right/source receipts and phase composition. Readonly diagnostic publicmods/stdout/fullnative exact.',
        recovery='True active cap14587proposal refusal at14588after source work; sameprocesshalf retry, separate directhalf and own-refusal-filecoldhalf all identically refuse at14588with exact accepted owner/no candidate. This is a genuine negative recovery result, NOT accepted smallerretry. Original cap20000private15commits; own15new-process16anddirect16commit fullnative exact.',
        trajectory='Every original16default/16policy2/32policy2native andS7host file remains exact. One selected64trajectory nowcompletes sameendpoint1+2^-15days, all64native direct/owncold exact; globaltemporal/history/grid/admission stillopen.',
        controls='11helper negatives include quietNaN, precision, physical scalar and realworkrefusal; actual opaque context absentplan, failedcompletion atomicity, changedowner/config/horizon/sourcebudget and default-false equivalence.',
        limitations='Conditional frozen-rule/basic-roundoff/library proof, not formalIEEE/libm/globalODE proof. Original temporal fixture tolerance1unchanged. No original field periods or canonical admission. The lowered-cap halfretry remains a genuine refusal and is preserved as such.',
        next='Integrate only the qualified explicit optional argument/policy2dispatch and mathematical young interval body, strip private logs. Validate fresh current198closure/public interface and original/private native equivalence. Then assess actual time convergence of fixed16/32/64endpoints before selecting any new trajectory.',
        production_arrival_source_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
