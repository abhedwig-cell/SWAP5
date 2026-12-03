"""Private acceptedstep14: source interval, actual work, stock ledgers and recovery."""
import json,zlib
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
from audit_science03_sat_fd_runtime import compare_trees
ROOT=PREVIOUS.parent;RAW=ROOT/'young14-young-box'

def load(p):return json.loads(Path(p).read_text())
def rows(trial,label,stream='stderr'):
    return [l.split() for l in trial[stream].splitlines() if l.lstrip().startswith(label)]

def run():
    profiles={}
    for opt in ('O0','O2'):
        p=load(RAW/(opt+'-result.json'));u=load(ROOT/'young14-young-box-unit'/(opt+'-result.json'))
        d=load(ROOT/'young14-box-diagnostic'/(opt+'-result.json'));r=load(ROOT/'young14-box-recovery'/(opt+'-result.json'))
        g=load(ROOT/'young14-box-guards'/(opt+'-result.json'))
        assert p['public_module_bytes_exact'] and d['public_module_bytes_exact'] and d['all_prior_stdout_and_native_bytes_exact']
        for trial in [p['trial'],u['trial'],d['trial'],g['trial'],*r['runs'].values()]:assert trial['returncode']==0 and trial['seconds']<20
        assert p['result_owner_sha256']=='41276215807ad31c06eb5acc7922aa75ae274a25e65c4628d4fb7be24dc6c382'
        sr=rows(u['trial'],'STATIC_SEED_SOURCE_UNIT','stdout');assert sr[0][1:]==['T','1','5056','0','0','young-range-enclosed']
        fixed=list(map(D,load(ROOT/'young14-enclosure/audit.json')['profiles'][opt]['independent_rate_interval']))
        v=list(map(lambda s:D.from_float(float(s)),rows(u['trial'],'STATIC_SEED_SOURCE_VALUES','stdout')[0][1:7]))
        assert v[0]-v[4]<=fixed[0]<=fixed[1]<=v[0]+v[4]
        assert p['capture_sha256']==u['component_owner_sha256']
        tests=rows(g['trial'],'YOUNG_BOX_GUARD','stdout');assert len(tests)==9
        assert tests[0][2:4]==['T','T'] and all(t[2:4]==['F','F'] and float(t[4])==float(t[5])==0 for t in tests[1:])
        assert tests[-1][-2:]==['2','2']
        first_box=rows(p['trial'],'CURRENT_YOUNG_BOX')[0];assert tests[0][4:6]==first_box[3:5]
        accounting=rows(d['trial'],'YOUNG_BOX_PHYSICAL');assert [int(a[3]) for a in accounting]==[17691,15190,16381]
        temporal=rows(d['trial'],'YOUNG_BOX_ACTUAL_TEMPORAL');assert len(temporal)==1 and 0<float(temporal[0][3])<=float(temporal[0][4])
        ledgers=[]
        with localcontext() as ctx:
            ctx.prec=100;B=lambda x:D.from_float(float(x));F=B(.95)
            for data,a in zip(rows(d['trial'],'MATERIAL_INTERVAL_DIAGNOSTIC'),accounting):
                assert data[1:3]==['0','1'];vals=list(map(B,data[3:]));begin,end=vals[:2];dt=end-begin
                assert B(a[1])==begin and B(a[2])==dt and int(a[3])<=20000
                error=dt*B(a[4]);face=dt*F*(vals[7]-vals[6]-1)
                matrix=[F*(vals[8+i]-vals[4+i]) for i in range(2)]
                cell=[matrix[0]-face-dt*vals[14],matrix[1]+face-dt*vals[15]]
                cp=sum(vals[12+i]-vals[10+i] for i in range(2))-dt*(1-vals[14]-vals[15])
                inv=sum(matrix)+sum(vals[12+i]-vals[10+i] for i in range(2))-dt
                assert max(abs(x) for x in cell)+error<D('2e-15') and abs(cp)+error<D('2e-15') and abs(inv)<D('2e-14')
                ledgers.append(dict(begin=str(begin),end=str(end),physical_work=int(a[3]),source_error_cm=str(error),cell_cm=list(map(str,cell)),cp_cm=str(cp),actual_stock_inventory_cm=str(inv)))
        assert len(ledgers)==3 and len(inventory([d['trial']]))==3
        retry=r['runs']['retry-reject-retry'];rr=rows(retry,'FMR_SOURCE','stdout')
        assert rr[0][1:4]==['17689','10','work-limit'] and len(rows(retry,'CURRENT_YOUNG_BOX'))>0
        assert rows(retry,'REFINE_ADMISSION','stdout')[0][4:7]==['F','F','F']
        assert rows(retry,'REFINE_ADMISSION','stdout')[1][4:7]==['T','T','T']
        folder=Path(r['folder']);retry_sha=r['retry_owner_sha256']
        assert retry_sha!=p['initial_owner_sha256']
        for mode in ('direct','cold'):assert sha(folder/f'retry-{mode}/result-owner.bin')==retry_sha
        assert sha(folder/'retry-reject-retry/refusal014-owner.bin')==p['initial_owner_sha256']
        native_write=r['runs']['native-write'];native_read=r['runs']['native-read']
        assert sha(folder/'native-write/checkpoint.bin')==p['result_owner_sha256']==r['continuation_owner_sha256']
        assert '20001' in native_read['stdout'] and 'grown-young-cut' in native_read['stdout']
        assert rows(native_write,'REFINE_ADMISSION','stdout')[-1][4:7]==rows(native_read,'REFINE_ADMISSION','stdout')[-1][4:7]==['F','F','F']
        native={}
        for label,record in (('point',p),('diagnostic',d),('recovery',r)):
            for path in Path(record['folder']).rglob('*.bin'):
                if path.name.startswith('captured'):continue
                data=path.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
                native[label+'/'+path.relative_to(record['folder']).as_posix()]=sha(path)
        profiles[opt]=dict(native=native,source_status=sr[0][1:],source_rate=list(map(str,v)),guard_cases=tests,
            ledgers=ledgers,stable_retention_inventory=inventory([d['trial']]),temporal=temporal,
            retry_owner_sha256=retry_sha,own14owner_sha256=p['result_owner_sha256'],own15continuation='exact genuine arrival-sourceworkrefusal20001')
        reference=load(ROOT/'young14-box-reference'/(opt+'-result.json'));old_reference=load(ROOT/'two-sided-trajectory20'/(opt+'-result.json'))
        reference_files={}
        for key,c in reference['cases'].items():
            old=old_reference['cases'][key]
            assert all(x['returncode']==0 and x['seconds']<20 for x in c['runs'])
            assert c['final_sha256']==old['final_sha256']
            reference_files[key]=compare_trees(c['folder'],old['folder'])
        profiles[opt]['all_original16_32_native_files_exact']=reference_files
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_YOUNG_RANGE_STEP14_HOST_COMMIT_SOURCE_BOUNDS_STOCK_GATES_ACTIVE_REFUSAL_RETRY_NATIVE_PASS_STEP15_REFUSES',profiles=profiles,
        source='Private only; same physical pointwise max law/history and source/flux rules. Actual current-born integral enclosure after every incumbent derivative/cache/phase gate, explicit midpoint/outward uncertainty, unchanged2e-15row+source-error gate. Whole fixed source5056workand independent complete-source interval containment;8negative helper contracts refuse atomically. No production/source default/codec/state change.',
        host='Literal original ownstep13->14nowcommits with O0checked/trapped/O2exact. Actual physical work17691/15190/16381includes complete preflight/provider/vertical accounting. IndependentDecimal100actualtheta+macrostocks cell/CP/total inventory gates pass with exposed source-error amount; separate stable-retention inventory also passes. Original full/half temporal fixture tolerance1unchanged.',
        recovery='True active cap17688full refusal reports17689after10completed sources and preserves exact owner/no candidate. Same-workspace smaller retry accepts; separate direct and own refusal-file cold retries give identical full native accepted owners. Actual same-process own14commit/one15continuation and new-process own14checkpoint->15 agree exactly;15still genuinely refuses original arrival grown-young-cut work20001and preserves own14owner. No successful15claim.',
        temporal_limit='Actual external-full-half indicator3.68038423206438e-4within original controlled fixture tolerance1is NOT a global temporal/history/grid accuracy certificate. Independent conservative operator, original fieldday65/66, full macroprocess/options, canonical composition, complete481/finalcold/independentapplication gates remain open.',
        reference_preservation='Every actual original default16and explicitcandidate16/32native file, including all before/after owners, first-step own checkpoints and new-process cold continuations, remains byteexact O0/O2. Not merely an endpoint hash comparison.',
        next='Before integration: one own64trajectory/cold under same budgets, retaining any genuine arrival-source refusal. Diagnose same own15arrival-source work from existing direct/cold proof, with no wider campaign or cap/tolerance increase.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
