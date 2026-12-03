"""Private step18 source-law equivalence, actual budget and independent ledgers."""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
from run_science03 import sha
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-private'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label,stream='stderr'):return [l.split() for l in t[stream].splitlines() if l.lstrip().startswith(label)]
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));diag=load(ROOT/'refinement128-private-diagnostic'/(opt+'-result.json'))
        points=load(ROOT/'refinement128-point-equivalence'/(opt+'-result.json'))
        assert r['public_module_bytes_exact'] and diag['public_module_bytes_exact'] and diag['all_prior_stdout_and_native_bytes_exact']
        assert r['trial']['seconds']<20 and diag['trial']['seconds']<20
        assert r['initial_owner_sha256']!=r['result_owner_sha256']
        assert rows(r['trial'],'REFINE_ADMISSION','stdout')[0][4:7]==['T','T','T']
        accounting=rows(diag['trial'],'REFINE128_PHYSICAL');assert [int(a[3]) for a in accounting]==[18215,14783,15075]
        temporal=rows(diag['trial'],'REFINE128_TEMPORAL');assert len(temporal)==1 and float(temporal[0][3])<1
        assert len(points['cases'])==8
        fixed={}
        for label,case in points['cases'].items():
            assert len(case['physical_values_exact'])==6
            for kind in ('original','private'):
                t=case[kind];assert t['seconds']<20 and t['returncode']==0
                prefix=int(rows(t,'REFINE128_STANDALONE_PREFIX_WORK','stdout')[0][1])
                source=rows(t,'STATIC_SEED_SOURCE_UNIT','stdout')[0]
                assert source[1:3]==['T','1'] and prefix+int(source[3])<=20000
            fixed[label]=dict(physical_values=case['physical_values_exact'],original_status=rows(case['original'],'STATIC_SEED_SOURCE_UNIT','stdout'),
                private_status=rows(case['private'],'STATIC_SEED_SOURCE_UNIT','stdout'))
        ledgers=[]
        with localcontext() as c:
            c.prec=100;B=lambda v:D.from_float(float(v));F=B(.95)
            for data,a in zip(rows(diag['trial'],'MATERIAL_INTERVAL_DIAGNOSTIC'),accounting):
                assert data[1:3]==['0','1'];vals=list(map(B,data[3:]));begin,end=vals[:2];dt=end-begin
                assert B(a[1])==begin and B(a[2])==dt
                error=dt*B(a[4]);face=dt*F*(vals[7]-vals[6]-1)
                matrix=[F*(vals[8+i]-vals[4+i]) for i in range(2)]
                cell=[matrix[0]-face-dt*vals[14],matrix[1]+face-dt*vals[15]]
                cp=sum(vals[12+i]-vals[10+i] for i in range(2))-dt*(1-vals[14]-vals[15])
                total=sum(matrix)+sum(vals[12+i]-vals[10+i] for i in range(2))-dt
                assert max(map(abs,cell))+error<D('2e-15') and abs(cp)+error<D('2e-15') and abs(total)<D('2e-14')
                ledgers.append(dict(begin=str(begin),end=str(end),physical_work=int(a[3]),cell_cm=list(map(str,cell)),cp_cm=str(cp),inventory_cm=str(total),source_error_cm=str(error)))
        assert len(ledgers)==len(inventory([diag['trial']]))==3
        files={p.name:sha(p) for p in Path(r['folder']).glob('*.bin')}
        profiles[opt]=dict(native_files=files,fixed_points=fixed,ledgers=ledgers,stable_retention_inventory=inventory([diag['trial']]),temporal=temporal,
            initial_owner_sha256=r['initial_owner_sha256'],accepted18_sha256=r['result_owner_sha256'])
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_UNIFORM_OLD_DARCY_CERTIFICATE_STEP18_HOST_RATE_AND_LEDGER_PROGRESS_PASS',profiles=profiles,
        method='Private sufficient uniform oldsupport Darcy certificate before expensive perbirth reference refinement. Existing positive-cohort global derivative proof is charged and query-local. Inherited Phi and extrema over all oldgrown ages are bounded with explicit reference/time/rounding allowances. Strict proof skips only zero oldexcess/refinement work. Exact original young cut/positivequadrature/source law and cache error remain unchanged. Supported computed globalM can be reused by existing later fallback without duplicate scans; it does not switch the young source path.',
        evidence='8literal nonlinear candidatepoints with the same constructed prefix: original/private complete source rate, inherited/past/young components, cache error and reference values are byteexact, candidate owner words unchanged. Each standalone point includes its own prefix preparation within20000, distinct from the host shared proposal budget. Private host18commits with actualfull/halfwork18215/14783/15075, all3independent actualtheta+macrostock cell/CP/total gates and stable-retention inventory pass.',
        limits='This is private targeted progress only. Original128route still genuinely refuses18; no complete128time/history convergence or productionintegration claim. Newcertificate unsupported/seed/strictboundary/nonfinite/proof/budget guards, active rejection/rollback/directretry, own18nativecontinuation and incumbenttrajectory preservation remain required. Actual temporal indicator1.2510819891584091e-4is only within unchangedfixture tolerance1, notglobaladmission.',
        next='Qualify negative sufficient-proof/family/binding/budget cases and true active rejection/rollback/directsmallerretry, plus own18native continuation, using this same original17owner. Compare existingreference and current64native trajectories before integrating. Do not waive original proof fallbacks or raise caps; no broadercampaign.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
