"""Private enclosure source containment, two physical ledgers and true rollback."""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement21-private'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label,stream='stderr'):return [l.split() for l in t[stream].splitlines() if l.lstrip().startswith(label)]
def run():
    oracle=load(ROOT/'refinement21-diagnostic/cut-contract-audit.json');profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));diag=load(ROOT/'refinement21-private-diagnostic'/(opt+'-result.json'))
        points=load(ROOT/'refinement21-private-points'/(opt+'-result.json'));old=load(ROOT/'refinement21-points'/(opt+'-result.json'))
        assert r['public_module_bytes_exact'] and diag['public_module_bytes_exact'] and diag['all_prior_stdout_and_native_bytes_exact']
        assert r['trial']['seconds']<20 and diag['trial']['seconds']<20 and r['trial']['returncode']==0
        assert r['initial_owner_sha256']==r['result_owner_sha256']=='9d6a26903edaeffc31618903232396010f4c6111d816fe4657ed5a45b2910928'
        source=rows(r['trial'],'FMR_SOURCE','stdout');assert source[-1][1:4]==['20001','6','work-limit']
        assert rows(r['trial'],'REFINE_ADMISSION','stdout')[0][4:7]==['F','F','F']
        physical=rows(diag['trial'],'REFINE128_PHYSICAL');assert [int(a[3]) for a in physical]==[15404,12326]
        assert len(rows(diag['trial'],'REFINE128_TEMPORAL'))==0
        cases=[];ledgers=[]
        with localcontext() as c:
            c.prec=100;B=lambda v:D.from_float(float(v));F=B(.95)
            for expected in oracle['profiles'][opt]['cases']:
                key='point-'+str(expected['paid_prefix']);new=points['cases'][key];previous=old['cases'][key]
                assert new['candidate_sha256']==previous['candidate_sha256']==expected['candidate_sha256']
                assert new['trial']['seconds']<20 and new['standalone_prefix_work']+new['source_work']<=20000
                rate,initialpart,pastpart,young,error,ref=map(B,new['physical_values']);original_young=B(previous['physical_values'][3])
                lo,hi=map(D,expected['young_source_interval'])
                assert initialpart==pastpart==0 and lo<=young<=hi and abs(young-original_young)<=error
                assert new['physical_values'][5]==previous['physical_values'][5]
                cases.append(dict(candidate_sha256=new['candidate_sha256'],source_work=new['source_work'],
                    standalone_prefix_work=new['standalone_prefix_work'],young=str(young),error=str(error),difference=str(young-original_young)))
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
        assert len(ledgers)==2 and len(cases)==9
        native={p.name:sha(p) for p in Path(r['folder']).glob('*.bin')}
        profiles[opt]=dict(native=native,cases=cases,ledgers=ledgers,stable_retention_inventory=inventory([diag['trial']]),
            source_lines=source,owner=r['result_owner_sha256'])
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_TIGHT_YOUNG_CUT_POINT_ENCLOSURE_AND_TWO_PHYSICAL_STEPS_PASS_TRANSACTION_STILL_REFUSES',profiles=profiles,
        method='Private conditional tight cut/amplitude bounds use the original positive frozen flux rule, supported paid global clock envelope and original source-amount gate. Unsupported or wide/invalid bounds retain original exact path and all spent work. No production source change.',
        findings='All9literal original21candidatepoints: nativeowner/reference unchanged, original youngsource inside new midpoint+publishedallowance, new midpoint inside independentDecimal100interval. Actual full21and firsthalf physicalsteps finish with work15404/12326; both independent actualtheta+macrostock cell/CP/inventory gates and stable-retention inventory pass. O0checked/trapped/O2exact.',
        negative='Secondhalf still exhausts at20001after6completed sources, legacy-reference-retry. Whole transaction genuinelyrefused, all3before/after/result nativefiles exactlyoriginalaccepted20owner; no temporalassessment, accepted21, own21checkpoint or successfulsmallerretry claim. Private diagnostic sourcecost rises to9242preyoung at one secondhalfsource; exact underlying oldreference/fallback cause remains to be traced from this original state.',
        next='Diagnose only secondhalf original21reference-cost/refinement path on the captured accepted20context; retain full/half gates, final same-state refreshes and exact source fallback. Boundary/helper/budget/recovery/native/incumbent/temporal qualification required before production integration. Broader migration gates remainopen.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
