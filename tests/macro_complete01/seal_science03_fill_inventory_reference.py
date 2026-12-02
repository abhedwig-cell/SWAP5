"""Preserve independent complete selected-root flux and inventory controls."""
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_fill_inventory_reference import RAW
from run_science03_partition_root import RAW as ROOT
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    a,b=[load(RAW/(opt+'-inventory.json')) for opt in ('O0','O2')]
    assert a['status']==b['status']=='INDEPENDENT_COMPLETE_SELECTED_FILL_WATER_INVENTORIES_PASSED'
    for key in ('exchange_numerical_interval_cm','matrix_inventory_cm','macro_inventory_cm','analytic_Darcy_inventory_cm','analytic_bulk_proof'):
        assert a[key]==b[key]
    assert Decimal(b['max_separate_inventory_difference_cm'])<Decimal('2e-14')
    routes=[load(p) for p in RAW.glob('*-route.json')];assert len(routes)==12
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    native=[]
    for kind in ('old','new'):
        for label in ('lower','upper'):
            for order in ((12,) if kind=='old' else (20,24)):
                a1,b1=[load(RAW/(f'{opt}-{kind}-{label}-{order}-result.json')) for opt in ('O0','O2')]
                assert a1['stdout']==b1['stdout'] and a1['values']==b1['values']
                assert b1['values'][-2]<=20000 and b1['returncode']==0
                native.append(dict(kind=kind,bound=label,time_tail_order=order,source_work=int(b1['values'][-2]),
                    native_queries=int(b1['values'][-1]),seconds=b1['seconds']))
    source_names=('science03_fill_old_reference.f90','science03_new_flux_reference.f90')
    for opt in ('O0','O2'):
        for kind,name in zip(('old','new'),source_names):
            build=load(RAW/(f'{opt}-{kind}-build.json'))
            assert build['source_sha256']==sha(Path(__file__).with_name(name))
            assert build['quadrature_sha256']==sha(Path(__file__).with_name('science03_reference_gauss.f90'))
            assert sha(build['executable'])==build['executable_sha256']
    root=load(ROOT/'O2-16-body12-result.json')
    q=dict(status='INDEPENDENT_COMPLETE_SELECTED_FILL_EXCHANGE_AND_WATER_INVENTORIES_PASSED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        input_native_sha256=b['source_native_sha256'],own_root_duration=b['target_duration'],reference_duration=b['reference_duration'],
        O0_O2_independent_native_stdout_exact=True,
        max_separate_inventory_difference_cm=b['max_separate_inventory_difference_cm'],inventory_quota_cm='2e-14',
        exchange_numerical_interval_cm=b['exchange_numerical_interval_cm'],
        matrix_inventory_minus_target_cm=b['matrix_inventory_minus_target_cm'],
        macro_inventory_minus_target_cm=b['macro_inventory_minus_target_cm'],
        joint_target_balance_cm=b['joint_target_balance_cm'],
        original_root_proposal_work=root['work'],independent_native_routes=native,
        max_reference_route_source_work=max(r['source_work'] for r in native),max_reference_route_seconds=max(r['seconds'] for r in routes),
        analytic_reference_source_work=b['analytic_reference_work'],
        analytic_Darcy_inventory_cm=b['analytic_Darcy_inventory_cm'],analytic_bulk_proof=b['analytic_bulk_proof'],
        native_Darcy_minus_analytic_cm=b['native_Darcy_minus_analytic_cm'],
        native_boundary_minus_analytic_cm=b['native_boundary_minus_analytic_cm'],
        max_old_time8_12_change_cm=b['max_old_time8_12_change_cm'],max_new_age12_20_change_cm=b['max_new_age12_20_change_cm'],
        max_new_time20_24_change_cm=b['max_new_time20_24_change_cm'],duration_transport_error_upper_cm=b['duration_transport_error_upper_cm'],
        method=['Two standalone Fortran real128programs independently integrate old and new positive exchange parts from input physics/history and bounding-clock parameters, never accepted Python flux values or contact roots.',
            'Old reference rebuilds both rational prefix material and all7nonlinear future birth-clock frames from the raw original native checkpoint. It independently computes and bounds the initial old-material corner and excludes other initial ages.',
            'New reference recomputes its growing stock path and both oldest-contact time events; integrates all pressure panels and profile knots, with its own quadrature/control resolutions.',
            'Flow Gauss-Legendre nodes/weights are generated natively in real128. Frozen32/8source-rule nodes remain original state inputs because they define the declared finite clock identity.',
            'A separate positive beta-series/log formulation bounds the full rational-retention Darcy and boundary integrals without pressure quadrature. Its geometric remainder is explicit.',
            'Independent lower/upper exchange integrals, analytic bulk/boundary and the already validated duration transport produce separate matrix and macro inventories at the actual own root. All reference budgets remain separate from the original19517work proposal.'],
        independence_limits=['The new-clock derivative enclosure coefficients and old future-clock bounds are supplied by the already qualified source preparation; the references independently evaluate the bounded flux laws. They are not an independent reinvention of that constitutive model.',
            'The old birth-reference history is independently reconstructed in real128. New-clock source inequalities and earlier raw-history point controls remain required dependencies.',
            'Native flux integrals and their refinement ranges are numerical controls, not formal all-quadrature/IEEE enclosures. Analytic bulk and source/transport remainder bounds are separate frozen-real statements.'],
        work_cap=20000,route_cap_seconds=20,accepted_fill_state=False,saturation_native_committed=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Implement the closed theoretical epoch and native saturated-contact phase state for this independently qualified selected root, retaining physical birth history and the actual nonlinear end reference. Qualify atomic commit, signed Darcy/boundary balance, genuine refusal/rollback/direct smaller retry and own cold restart with O0/O2 under the unchanged caps. Read the existing fill/desaturation/native contracts first. Full timestep/grid/source-resolution/options/geometry/architecture/canonical/day65/66/full applications remain.')
    output=RECORD/'SCIENCE03_FILL_INVENTORY_REFERENCE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    names=('science03_reference_gauss.f90','science03_fill_old_reference.f90','science03_new_flux_reference.f90',
        'run_science03_fill_inventory_reference.py','science03_fill_analytic_bulk.py','audit_science03_fill_inventory_reference.py',
        'seal_science03_fill_inventory_reference.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    for opt in ('O0','O2'):
        for kind in ('old','new'):
            build=load(RAW/(f'{opt}-{kind}-build.json'));add(f'native/{opt}-{kind}/reference.exe',Path(build['executable']))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_PARTITION_ROOT_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_FILL_INVENTORY_REFERENCE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_FILL_INVENTORY_REFERENCE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['fill_inventory_reference_qualification']=output.name
    status['science03']['fill_inventory_reference_preservation']='SCIENCE03_FILL_INVENTORY_REFERENCE_PRESERVATION.json'
    status['stage']='OWN_SELECTED_FILL_ROOT_INDEPENDENT_WATER_CONTROL_PASSED_NATIVE_PHASE_OPEN'
    status['current_hypothesis']='Independent real128old/new bound integrals and an analytic positive-series Darcy/boundary reference confirm both actual own-root inventories within8.39e-16cm. Native old/new flows use independently generated high-precision quadrature; O0/O2stdout exact. Maximum native reference route16402work, actual proposal19517work; no budget pooling. Native phase/epoch commit, rollback/retry and cold restart are next. No original field admission; day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_separate_inventory_difference_cm','max_reference_route_source_work','max_reference_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
