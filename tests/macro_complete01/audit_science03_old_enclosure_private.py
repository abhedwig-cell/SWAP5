"""Old-enclosure host/ledger/guards/recovery audit; preserve failed reference gate."""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'old-enclosure-private'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label,stream='stderr'):return [l.split() for l in t[stream].splitlines() if l.lstrip().startswith(label)]
def tree(folder):return {p.relative_to(folder).as_posix():sha(p) for p in Path(folder).rglob('*.bin')}
def run():
    contract=load(ROOT/'refinement21-half-reference-diagnostic/old-enclosure-contract.json');profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));diag=load(ROOT/'old-enclosure-diagnostic'/(opt+'-result.json'))
        points=load(ROOT/'old-enclosure-points'/(opt+'-result.json'));guards=load(ROOT/'old-enclosure-guards'/(opt+'-result.json'))
        recovery=load(ROOT/'old-enclosure-recovery'/(opt+'-result.json'));trajectory=load(ROOT/'old-enclosure-trajectory'/(opt+'-result.json'))
        refusal=load(ROOT/'old-enclosure-refusal26'/(opt+'-result.json'));retry=load(ROOT/'old-enclosure-refusal26-retry'/(opt+'-result.json'))
        reference=load(ROOT/'old-enclosure-reference'/(opt+'-native001/partial-result.json'));oldref=load(ROOT/'arrival15-runtime'/(opt+'-result.json'))
        assert r['public_module_bytes_exact'] and diag['all_prior_stdout_and_native_bytes_exact']
        assert rows(r['trial'],'REFINE_ADMISSION','stdout')[0][4:7]==['T','T','T']
        physical=rows(diag['trial'],'REFINE128_PHYSICAL');assert [int(a[3]) for a in physical]==[15404,12326,13357]
        temporal=rows(diag['trial'],'REFINE128_TEMPORAL');assert len(temporal)==1 and float(temporal[0][3])<1
        ledgers=[];fixed=[]
        with localcontext() as c:
            c.prec=100;B=lambda v:D.from_float(float(v));F=B(.95)
            for key,case in points['cases'].items():
                values=lambda t:next(l.split()[1:7] for l in t['stdout'].splitlines() if l.lstrip().startswith('STATIC_SEED_SOURCE_VALUES'))
                old=values(case['old']);new=values(case['new'])
                assert [old[i] for i in (0,1,2,3,5)]==[new[i] for i in (0,1,2,3,5)]
                assert 0<=B(new[4])<=B(old[4])
                for kind in ('old','new'):assert case[kind]['seconds']<20 and case[kind]['returncode']==0
                fixed.append(dict(key=key,candidate_sha256=case['candidate_sha256'],values=new,old_allowance=old[4]))
            for data,a in zip(rows(diag['trial'],'MATERIAL_INTERVAL_DIAGNOSTIC'),physical):
                assert data[1:3]==['0','1'];vals=list(map(B,data[3:]));begin,end=vals[:2];dt=end-begin
                assert B(a[1])==begin and B(a[2])==dt
                error=dt*B(a[4]);face=dt*F*(vals[7]-vals[6]-1)
                matrix=[F*(vals[8+i]-vals[4+i]) for i in range(2)]
                cell=[matrix[0]-face-dt*vals[14],matrix[1]+face-dt*vals[15]]
                cp=sum(vals[12+i]-vals[10+i] for i in range(2))-dt*(1-vals[14]-vals[15])
                total=sum(matrix)+sum(vals[12+i]-vals[10+i] for i in range(2))-dt
                assert max(map(abs,cell))+error<D('2e-15') and abs(cp)+error<D('2e-15') and abs(total)<D('2e-14')
                ledgers.append(dict(begin=str(begin),end=str(end),physical_work=int(a[3]),cell_cm=list(map(str,cell)),cp_cm=str(cp),inventory_cm=str(total),source_error_cm=str(error)))
        g=rows(guards['trial'],'OLD_ENCLOSURE_GUARD','stdout');assert len(g)==15 and [int(l[1]) for l in g if l[2]=='T']==[1]
        assert g[7][-2:]==['513','2']
        rejected=rows(recovery['runs']['retry-reject-retry'],'FMR_SOURCE','stdout');assert rejected[0][1:4]==['15402','8','work-limit']
        assert rejected[1][1:4]==['13573','9','none']
        assert recovery['own18_sha256']==r['result_owner_sha256']
        assert all(t['seconds']<20 and t['returncode']==0 for t in recovery['runs'].values())
        assert trajectory['final_sha256'] is None
        assert len(rows(trajectory['runs']['write'],'ARRIVAL_FMR_STATE','stdout'))==25
        assert trajectory['refused_owner_sha256']=='0cef6de620713bcb467d94ade588b6df9e72fe2d4928911d53b076c1df94e048'
        assert refusal['initial_owner_sha256']==trajectory['refused_owner_sha256']==retry['retry_owner_sha256']
        active=rows(refusal['trial'],'OLD_ENCLOSURE');assert any(l[1]=='T' and float(l[3])>0 for l in active)
        for key,t in retry['runs'].items():
            src=rows(t,'FMR_SOURCE','stdout');assert all(l[1:4]==['20001','8','work-limit'] for l in src)
            assert all(l[4:7]==['F','F','F'] for l in rows(t,'REFINE_ADMISSION','stdout'))
        for record in (r['trial'],diag['trial'],guards['trial'],refusal['trial'],*retry['runs'].values(),*trajectory['runs'].values(),*reference['runs'].values()):
            assert record['seconds']<20 and not record.get('timed_out')
        current=Path(reference['folder'])/'reference-16-policy0-write';previous=Path(oldref['folder'])/'reference-16-policy0-write'
        assert (current/'final.bin').exists() and (previous/'final.bin').exists()
        diffs=[p.name for p in current.glob('*.bin') if p.read_bytes()!=(previous/p.name).read_bytes()]
        assert diffs and sha(current/'final.bin')!=sha(previous/'final.bin')
        before=rows(oldref['runs']['reference-16-policy0-write'],'ARRIVAL_FMR_STATE','stdout');after=rows(reference['runs']['reference-16-policy0-write'],'ARRIVAL_FMR_STATE','stdout')
        assert len(before)==len(after)==16
        delta=max(abs(D(x)-D(y)) for l,m in zip(before,after) for x,y in zip(l[1:],m[1:]))
        profiles[opt]=dict(native=tree(r['folder']),ledgers=ledgers,stable_inventory=inventory([diag['trial']]),temporal=temporal,
            fixed=fixed,guards=g,recovery_native=tree(recovery['folder']),own21=r['result_owner_sha256'],own22=recovery['own19_sha256'],
            trajectory_native=tree(trajectory['folder']),trajectory_inventory=inventory(list(trajectory['runs'].values())),
            refusal_native={p.name:sha(p) for p in Path(refusal['folder']).glob('*.bin') if not p.name.startswith('point-')},
            retry_native=tree(retry['folder']),active_refusal_enclosures=active,
            reference_regression=dict(old_final=sha(previous/'final.bin'),new_final=sha(current/'final.bin'),changed_native_files=diffs,
                maximum_printed_state_difference=str(delta),new_inventory=inventory([reference['runs']['reference-16-policy0-write']])))
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_ALL_OLD_ENCLOSURE_21COMMIT_RECOVERY_NATIVE22_AND_ACTIVE26REJECTION_PASS_DEFAULT16_NATIVE_REFERENCE_CHANGED',profiles=profiles,
        contract=contract['status'],
        progress='24literal old/private rate,initial,past,young,reference and candidateowner bytes exact; allowance can decrease because inherited source is separately strictlycertifiedzero.15verbatim helperguards(1positive14negative) show no partialpublication and paid exhaustion. Original21commits with work15404/12326/13357, all3independentactualstock cell/CP/inventory gates pass including sourceerror. Own21cold22exact; actual temporal1.1527746985504073e-4within unchangedfixturetol1only.',
        recovery='Sameaccepted20cap15401true15402refusal, then accepted same/direct/ownrefusal-filecold halfretry13573fullnativeexact. Original20000selected128accepts25thenrefuses26. At genuine26 the new oldenclosure is active withpositive midpoint before20001refusal; same/direct/ownrefusal-filecold smallerretry allgenuinelyrefuse20001and preserve exactaccepted25owner. No accepted26or successful26smallerretry claim.',
        regression='Existingreference runner correctly stopped on changed policy0/default16finalnative hash. Its actual direct/owncold16files match eachother and O0/O2match, and stable inventorypasses, but incumbentbytepreservationgatefails. Remaining16policy2/32/64routes not launched after that failure. No productionintegration admitted. Determine whether existing explicit policy2 must own the new boundedsource selection; a required dispatch/interface change needs a fresh complete198dependentABI. Do not weaken the existing reference assertion or equate inventory with temporal/history qualification.',
        next='Resolve explicit source-policy dispatch and incumbent default16native preservation before productionintegration; then requalify selected candidate reference/time/history. Diagnose original26paidwork from its actual state only; no capraise or broadcampaign. Generalprocess/grid/canonical/originalday65/66/full481/finalcold/independentapplication remainopen.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
