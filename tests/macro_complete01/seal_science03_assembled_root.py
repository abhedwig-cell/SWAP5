"""Preserve one genuinely budgeted complete own root and its remaining gates."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_assembled_fill import RAW as FIXED
from run_science03_assembled_root import RAW as ROOT
from audit_science03_assembled_root_direct import RAW as DIRECT
from audit_science03_assembled_bulk import RAW as BULK
from seal_science03_old_continuous import middle_coverage,late_coverage
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def inventory_error(event):
    inv=event['inventories']
    return max(abs(value-inv[target]) for key,target in (('matrix_from_flux_cm','matrix_target_cm'),('macro_from_flux_cm','macro_target_cm')) for value in inv[key])


def verify_guards(event):
    base=event.get('reference_evaluation',event);middle=base['middle_guard'];late=base['late_guard']
    assert middle['status']=='CONTINUOUS_OLD_MIDDLE_ALL_DARCY_CERTIFIED' and late['status']=='CONTINUOUS_OLD_LATE_SINGLE_CUT_CERTIFIED'
    assert middle['interval_boxes']+late['interval_boxes']==event['interval_boxes']<=256
    middle_coverage(dict(middle,cohorts=list(range(middle['cohort_count']))));late_coverage(late)


def run():
    roots=(FIXED,ROOT,DIRECT,BULK);summaries=[]
    for label in ('8','12','16','16-body12'):
        a,b=[load(ROOT/(opt+'-'+label+'-result.json')) for opt in ('O0','O2')]
        assert a['status']==b['status']=='OWN_DURATION_ROOT_NUMERICALLY_LOCALIZED_PHASE_NOT_ADMITTED'
        assert a['event']==b['event'] and a['work']==b['work']<=20000 and a['host_native_unchanged'] and b['host_native_unchanged']
        assert a['kernel_sha256']==sha(Path(__file__).with_name('science03_assembled_fill.py'))
        for r in (a,b):
            assert r['event']['full_residual_within_quota'] and max(map(abs,r['event']['residual_cm']))<2e-15
            assert inventory_error(r['event'])<2e-14;verify_guards(r['event'])
        e=b['event'];base=e['reference_evaluation']
        summaries.append(dict(tail_time_order=b['tail_time_order'],body_time_order=b['body_time_order'],
            duration=e['duration'],work=b['work'],max_residual_cm=max(map(abs,e['residual_cm'])),
            max_separate_inventory_difference_cm=inventory_error(e),macro_target_cm=e['inventories']['macro_target_cm'],
            reference_duration=base['duration'],transport_error_upper_cm=e['duration_transport']['inventory_transport_error_upper']))
    final=load(ROOT/'O2-16-body12-result.json');event=final['event'];base=event['reference_evaluation']
    a,direct=[load(DIRECT/(opt+'-result.json')) for opt in ('O0','O2')]
    assert a['event']==direct['event'] and a['work']==direct['work']<=20000
    assert a['status']==direct['status']=='DIRECT_FLUX_CONFIRMS_TRANSPORTED_OWN_ROOT'
    assert direct['direct_exchange_within_transported_interval'] and inventory_error(direct['event'])<2e-14
    a,fixed=[load(FIXED/(opt+'-result.json')) for opt in ('O0','O2')]
    assert a['event']==fixed['event'] and fixed['work']<=20000
    assert max(map(abs,fixed['event']['residual_cm']))>2e-14
    a,bulk=[load(BULK/(opt+'-result.json')) for opt in ('O0','O2')]
    assert a['inventory_difference_cm']==bulk['inventory_difference_cm'] and abs(bulk['inventory_difference_cm'])<2e-15
    routes=[load(p) for root in roots for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    with zipfile.ZipFile(ROOT/'before-duration-transport.zip') as z:
        failed=json.loads(z.read('O2-result.json'))
        assert hashlib.sha256(z.read('science03_assembled_fill.py')).hexdigest()==failed['kernel_sha256']
        assert max(map(abs,failed['event']['residual_cm']))>2e-15
    with zipfile.ZipFile(ROOT/'before-dropping-old-time-diagnostic.zip') as z:
        for label in ('8','12'):
            old=json.loads(z.read('O2-'+label+'-result.json'));now=load(ROOT/('O2-'+label+'-result.json'))
            for key in ('duration','exchange_cm','residual_cm'):assert old['event'][key]==now['event'][key]
            assert old['work']-now['work']==576
    q=dict(status='OWN_COMPLETE_SELECTED_FILL_ROOT_NUMERICALLY_QUALIFIED_NATIVE_PHASE_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        input_native_sha256=final['source_native_sha256'],O0_O2_native_provider_results_exact=True,host_native_unchanged=True,
        actual_root_proposal=dict(duration=event['duration'],source_work=final['work'],work_cap=20000,interval_boxes=event['interval_boxes'],
            residual_cm=event['residual_cm'],separate_inventories=event['inventories'],
            max_separate_inventory_difference_cm=inventory_error(event),
            derivation='One immutable original history preparation. Solve Darcy-only duration, then an explicitly approximate affine-clock pilot initializes the physical evaluation. Recompute all continuous old guards, analytic startup and aligned old/new clock-envelope integrals under the same counter. Correct duration using an outward bound for the full positive-excess derivative; max is1-Lipschitz. No component result/proof/flux or earlier root duration is read by the proposal.'),
        duration_transport=event['duration_transport'],
        direct_full_flux_control=dict(work=direct['work'],direct_residual_cm=direct['event']['residual_cm'],
            direct_exchange_cm=direct['event']['exchange_cm'],within_transported_interval=True,
            max_separate_inventory_difference_cm=inventory_error(direct['event']),
            scope='Fresh full evaluation, shared equation implementation, separate assessor budget. This is a transport control, not an independent-code water oracle.'),
        time_refinement=summaries,
        tail12_to16_macro_stock_change_cm=summaries[2]['macro_target_cm']-summaries[1]['macro_target_cm'],
        body8_to12_macro_stock_change_cm=summaries[3]['macro_target_cm']-summaries[2]['macro_target_cm'],
        whole_Darcy_time16_24_difference_cm=bulk['inventory_difference_cm'],
        analytic_boundary_comparison_difference_cm=bulk['independent_analytic_boundary_difference_cm'],
        initial_and_late_new_contact_events=base['new_endpoint_contact_heads_cm'],
        removed_redundant_old_time_diagnostic=dict(source_work_saved=576,used_flux_and_root_values_exactly_unchanged=True,
            rationale='The old time8rule is used in acceptance and already has independent4/8/12controls. Omit its unused per-proposal time4diagnostic, preserving the actual flux and all budget rules.'),
        negative_controls=dict(original_sampled_duration=fixed['event']['duration'],
            actual_full_residual_at_original_sampled_duration_cm=fixed['event']['residual_cm'],
            pilot_without_duration_transport_residual_cm=failed['event']['residual_cm'],
            notes='The earlier sampled duration does not close the complete flux. The untransported affine pilot also failed the unchanged2e-15cmresidual quota. Initial oldest-new contact and far-pressure time refinement were added before any phase admission; prior source/route capsules retained.'),
        remaining_general_new_contact_scans=sum(r['mode']=='GENERAL_CONTACT_SCAN_NOT_TOPOLOGY_CERTIFICATE' for r in base['new_rows']),
        max_route_seconds=max(r['seconds'] for r in routes),max_single_proposal_work=max(r['work'] for r in summaries),
        accepted_fill_state=False,saturation_native_committed=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        next='Replace the remaining general new-age scans with a complete bounded partition, preferably batching the8hard cases to keep the shared work budget below20000. Qualify an independent complete exchange/inventory reference. Then implement the active/closed theoretical epoch and native saturated-contact phase state with retained physical birth history, true refusal/rollback/retry and own restart. Full time/grid/source-resolution/options/geometry/architecture/canonical/day65/66/full applications remain.',
        limitations=['Only the selected1cmoriginal process checkpoint; no original full-profile day66 root statement.',
            'O0/O2isolation concerns the native constitutive provider. The new assembled process operator remains test Python until native/architecture integration.',
            'Frozen-real source/support/transport bounds and numerical quadrature controls do not establish a formal IEEE/libm or all-quadrature proof.',
            'Eight general new-contact scans still need complete topology control at these actual queries.',
            'Independent raw-history Fortran controls exist for prior old-wall and selected new-wall components, not yet the complete current root water inventory.',
            'Separate direct/reference assessor work is not pooled into the actual proposal. No native phase state was committed.'])
    output=RECORD/'SCIENCE03_ASSEMBLED_FILL_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for root in roots:
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+root.name+'/'+p.relative_to(root).as_posix(),p)
    names=('science03_fill_old_integrals.py','science03_assembled_fill.py','science03_fill_duration_transport.py',
        'science03_fast_clock_flux.py','run_science03_assembled_fill.py','run_science03_assembled_root.py',
        'audit_science03_assembled_root_direct.py','audit_science03_assembled_bulk.py','seal_science03_assembled_root.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_NEW_FLUX_ASSEMBLY_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_ASSEMBLED_FILL_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_ASSEMBLED_FILL_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['assembled_fill_diagnosis']=output.name
    status['science03']['assembled_fill_preservation']='SCIENCE03_ASSEMBLED_FILL_PRESERVATION.json'
    status['stage']='OWN_COMPLETE_SELECTED_FILL_ROOT_NUMERICALLY_QUALIFIED_NATIVE_PHASE_OPEN'
    status['current_hypothesis']='Own fill duration0.0024458805543087197daycloses the complete selected process residual within5.19e-16cm. Pilot, continuous old guards, analytic corner, aligned new/old integrals and duration transport use19877of20000source units and63boxes. O0/O2exact; a fresh complete evaluation confirms transport, and tail12/16plus body8/12time controls stabilize stocks. General new-age scan completion, independent full inventory and native phase/epoch publication remain open. No original field admission; day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_route_seconds','max_single_proposal_work','tail12_to16_macro_stock_change_cm','body8_to12_macro_stock_change_cm')}));print(json.dumps(receipt))


if __name__=='__main__':run()
