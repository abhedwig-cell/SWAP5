"""Combine independent native bound integrals and analytic bulk into inventories."""
import json
from pathlib import Path
from science03_native_interval import I,D
from science03_fill_analytic_bulk import analytic_bulk
from run_science03_fill_inventory_reference import RAW
from run_science03_partition_root import RAW as ROOT
from run_science03_split_time_water import RAW as SOURCE
from run_science03_stable_retention_fit import RAW as BUILDS,StableSoil
from run_science03 import sha


def load(p):return json.loads(p.read_text())


def native(opt,kind,label,order):
    path=RAW/(f'{opt}-{kind}-{label}-{order}-result.json');r=load(path)
    assert r['returncode']==0 and r['values'][-2]<=20000
    return [D(x) for x in r['stdout'].split()],sha(path)


def run():
    cases=[]
    for opt in ('O0','O2'):
        root_path=ROOT/(opt+'-16-body12-result.json');event=load(root_path)['event'];reference=event['reference_evaluation']
        payload=(SOURCE/(opt+'-final.bin')).read_bytes();body=json.loads(payload[40:]);old=body['state'];identity=body['identity']['reference']
        oldlo,oldlo_sha=native(opt,'old','lower',12);oldhi,oldhi_sha=native(opt,'old','upper',12)
        newlo,newlo_sha=native(opt,'new','lower',24);newhi,newhi_sha=native(opt,'new','upper',24)
        coarse_lo,_=native(opt,'new','lower',20);coarse_hi,_=native(opt,'new','upper',20)
        c=StableSoil(load(BUILDS/(opt+'-build.json')),1).coefficients();used=[1]
        def tick():
            used[0]+=1
            if used[0]>20000:raise RuntimeError('Analytic reference work cap')
        bulk=analytic_bulk(c,.405-old['theta'],old['macro']/.05,event['duration'],identity['normalized_range'],identity['calibration']['factor'],identity['calibration']['alpha'],tick)
        startup=I(min(oldlo[3],oldhi[3]),max(oldlo[4],oldhi[4]))
        excess=I(oldlo[1],oldhi[1])+I(newlo[1],newhi[1])+startup
        transport=D(event['duration_transport']['inventory_transport_error_upper'])
        exchange=bulk['exchange']+excess+I(-transport,transport)
        matrix=I(old['matrix'])+bulk['boundary']+exchange
        macro=I(old['macro'])+I(.05)*event['duration']-exchange
        matrix_target=I(event['inventories']['matrix_target_cm']);macro_target=I(event['inventories']['macro_target_cm'])
        matrix_error=matrix-matrix_target;macro_error=macro-macro_target
        assert matrix_error.lo<0<matrix_error.hi and macro_error.lo<0<macro_error.hi
        max_error=max(abs(matrix_error.lo),abs(matrix_error.hi),abs(macro_error.lo),abs(macro_error.hi))
        assert max_error<D('2e-14')
        body_balance=matrix_target+macro_target-I(old['matrix'])-old['macro']-I(.05)*event['duration']-bulk['boundary']
        assert max(abs(body_balance.lo),abs(body_balance.hi))<D('2e-14')
        q=dict(optimization=opt,status='INDEPENDENT_COMPLETE_SELECTED_FILL_WATER_INVENTORIES_PASSED',
            root_result_sha256=sha(root_path),source_native_sha256=sha(SOURCE/(opt+'-final.bin')),
            target_duration=event['duration'],reference_duration=reference['duration'],
            exchange_numerical_interval_cm=exchange.record(),matrix_inventory_cm=matrix.record(),macro_inventory_cm=macro.record(),
            matrix_inventory_minus_target_cm=matrix_error.record(),macro_inventory_minus_target_cm=macro_error.record(),
            max_separate_inventory_difference_cm=str(max_error),joint_target_balance_cm=body_balance.record(),
            analytic_Darcy_inventory_cm=bulk['exchange'].record(),analytic_boundary_inventory_cm=bulk['boundary'].record(),analytic_bulk_proof=bulk['proof'],
            native_Darcy_minus_analytic_cm=[str(newlo[4]-bulk['exchange'].hi),str(newhi[4]-bulk['exchange'].lo)],
            native_boundary_minus_analytic_cm=[str(newlo[5]*D.from_float(event['duration'])/D.from_float(reference['duration'])-bulk['boundary'].hi),str(newhi[5]*D.from_float(event['duration'])/D.from_float(reference['duration'])-bulk['boundary'].lo)],
            old_startup_inventory_cm=startup.record(),old_late_inventory_cm=[str(oldlo[1]),str(oldhi[1])],new_inventory_cm=[str(newlo[1]),str(newhi[1])],
            max_old_time8_12_change_cm=str(max(abs(oldlo[2]),abs(oldhi[2]))),
            max_new_age12_20_change_cm=str(max(abs(newlo[2]),abs(newhi[2]))),
            max_new_time20_24_change_cm=str(max(abs(newlo[1]-coarse_lo[1]),abs(newhi[1]-coarse_hi[1]))),
            duration_transport_error_upper_cm=str(transport),analytic_reference_work=used[0],
            native_result_sha256=[oldlo_sha,oldhi_sha,newlo_sha,newhi_sha],
            scope='Separate Fortran real128 old/new lower/upper flux integrations with independently generated high-precision flow quadrature; original raw old birth history reconstructed. The unchanged nonlinear new clock is enclosed by source-derived derivative curves supplied as parameters. An independent positive-series analytic Darcy/boundary integral and the verified duration transport complete both inventories. This is a numerical reference interval; native quadrature/IEEE errors are controlled numerically, not a formal all-error enclosure.')
        (RAW/(opt+'-inventory.json')).write_text(json.dumps(q,indent=2)+'\n');cases.append(q)
    for key in ('exchange_numerical_interval_cm','matrix_inventory_cm','macro_inventory_cm','analytic_Darcy_inventory_cm'):
        assert cases[0][key]==cases[1][key]
    print(json.dumps([{k:c[k] for k in ('optimization','status','max_separate_inventory_difference_cm','max_old_time8_12_change_cm','max_new_age12_20_change_cm','max_new_time20_24_change_cm','analytic_reference_work')} for c in cases],indent=2))


if __name__=='__main__':run()
