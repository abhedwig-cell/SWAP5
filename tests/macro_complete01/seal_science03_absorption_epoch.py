"""Assess/preserve the finite-stock native epoch trajectory and refinements."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_absorption_epoch import RAW
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def run():
    cases=[];refinements=[]
    for seep in ('youngs','ernst'):
        a,b=[json.loads((RAW/(o+'-'+seep+'.json')).read_text()) for o in ('O0','O2')]
        assert a['final']==b['final'] and a['final_native_sha256']==b['final_native_sha256']
        assert a['boundary_native_sha256']==b['boundary_native_sha256']
        assert a['independent_fortran']==b['independent_fortran']
        assert a['trace']==b['trace']
        for r in (a,b):
            assert r['actual_absorption_winning_at_first_two_steps'] and r['active_fixed_work_rollback_retry_exact']
            assert r['own_warm_cold_before_and_after_activation_exact'] and r['old_codec_refused']
            assert r['initial_epoch_native_followup_exact'] and len(r['native_epoch_mutations_refused'])==5
            assert all(x=='EXACTLY_ONE_ROOT' for x in r['drain_root_statuses'])
            cases.append(r)
        a,b=[json.loads((RAW/(o+'-'+seep+'-refinement.json')).read_text()) for o in ('O0','O2')]
        assert a['rows']==b['rows'] and a['successive_changes']==b['successive_changes']
        refinements.extend((a,b))
    routes=[json.loads(p.read_text()) for p in RAW.glob('*-route.json')]
    assert len(routes)==8 and all(r['returncode']==0 and r['seconds']<20 for r in routes)
    steps=[x for r in cases for x in r['trace']]+[x for r in refinements for row in r['rows'] for x in row['trace']]
    assert all(x['info']['certificate']['status']=='EXACTLY_ONE_ROOT' for x in steps)
    q=dict(status='EXPLICIT_ABSORPTION_EPOCH_NATIVE_DRAIN_CYCLE_QUALIFIED_SELECTED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        contract='SCIENCE03_ABSORPTION_EPOCH_CONTRACT.json',implementation='tests/macro_complete01/science03_absorption_epoch.py',
        native='S3P00002',cases=4,refinement_routes=4,
        o0_o2_state_native_certificates_exact=True,
        actual_absorption_contribution_at_first_two_release_steps=True,
        closed_theoretical_reference_retained=cases[0]['closed_theoretical_contribution'],
        activation_reference_zero_without_large_counter_subtraction=True,
        physical_birth_frames_retained_and_clipped_only_by_actual_recession=True,
        own_native_before_and_after_activation_exact=True,
        actual_work_refusal_rollback_direct_retry_exact=True,missing_changed_epoch_state_and_old_codec_refused=True,
        max_separate_stock_residual=max(abs(x['info'][k]) for x in steps for k in ('matrix_residual','macro_residual')),
        max_owner_work=max(x['info']['work_evaluations'] for x in steps),work_cap=20000,
        max_root_certificate_boxes=max(x['info']['certificate']['boxes_used'] for x in steps),box_cap=256,
        independent_fortran='Actual native soil ABI plus256panel trapezoidal integration of pointwise wall max; no owner analytic crossing/root code reused.',
        max_independent_fortran_physical_difference=max(x['max_physical_difference'] for r in cases for x in r['independent_fortran']),
        max_independent_fortran_head_difference=max(x['head_difference'] for r in cases for x in r['independent_fortran']),
        max_independent_fortran_work=max(x['work'] for r in cases for x in r['independent_fortran']),
        temporal_refinement={r['seepage']:r['successive_changes'] for r in refinements if r['optimization']=='O2'},
        accuracy_scope='Decreasing4/8/16/32 differences after common resolved onset prefix; not a validated continuous-time bound or full-cycle grid study.',
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Use an actual own drained prefix for the next saturation event; T_active=0 with receding support gives a monotone cubic event equation. Then general active-theory/birth events, topology/history cost and field integration remain required.')
    assert q['max_separate_stock_residual']<2e-14 and q['max_owner_work']<=20000 and q['max_independent_fortran_work']<=20000
    (RECORD/'SCIENCE03_ABSORPTION_EPOCH_QUALIFICATION.json').write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for opt in ('O0','O2'):
        folder=Path(RES[opt]['path'])/'worker-science03-epoch-reference'
        for p in sorted(folder.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(folder).as_posix(),p)
    for name in ('science03_absorption_epoch.py','science03_epoch_reference.f90','run_science03_absorption_epoch.py',
                 'seal_science03_absorption_epoch.py','science03_unified_phase.py','science03_unified_contact.py','science03_native_interval.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for name in ('SCIENCE03_ABSORPTION_EPOCH_CONTRACT.json','SCIENCE03_ABSORPTION_EPOCH_QUALIFICATION.json'):
        add('records/'+name,RECORD/name)
    priors=[]
    for stem in ('SCIENCE03_UNIFIED_PHASE','SCIENCE03_DESATURATION_ONSET','SCIENCE03_NATIVE_ROOT','SCIENCE03_REFERENCE_BASIS'):
        r=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text());assert sha(RECORD/r['archive'])==r['sha256'];priors.append(r)
    # Actual imported DLL bytes are retained exactly once in the prior native
    # archive. Verify membership, not merely a regeneration/source claim.
    native_prior=next(x for x in priors if x['archive']=='SCIENCE03_NATIVE_ROOT_EVIDENCE.zip')
    with zipfile.ZipFile(RECORD/native_prior['archive']) as z:
        manifest=json.loads(z.read('MANIFEST.json'))
        for opt in ('O0','O2'):
            meta=json.loads((RAW/(opt+'-build.json')).read_text())['native']
            assert sha(meta['library'])==meta['library_sha256']
            item=next(x for x in manifest['files'] if x['sha256']==meta['library_sha256'])
            assert hashlib.sha256(z.read(item['member'])).hexdigest()==meta['library_sha256']
    archive=RECORD/'SCIENCE03_ABSORPTION_EPOCH_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=files,required_prior_archives=priors,source_checkpoint=q['source_checkpoint']),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_ABSORPTION_EPOCH_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['stage']='SCIENCE03_EXPLICIT_ABSORPTION_EPOCH_NATIVE_DRAIN_CYCLE_QUALIFIED_SELECTED'
    status['current_hypothesis']='The same intrinsic material/pressure components now support an explicit absorption activation epoch through wetting, initial saturation and forced finite-pore drainage. Closed theoretical contribution is retained separately; actual sorption wins on a thin wall strip at release. Full selected[-100,0] root certificates, independent actual-native Fortran wall integration, O0/O2 exact native/history/rollback/retry, and decreasing drain-step refinements pass. This remains a selected process cycle, not arbitrary event/topology or original field admission. Original day66 root remains UNKNOWN; whole production science RouteC.'
    status['next_action']=q['next']+' Preserve explicit activation/local-vs-closed counters and whole same-state/mass/native/work guards. No original field period before complete independent operator qualification; reconcile canonical before integration.'
    status['science03']['absorption_epoch_qualification']='SCIENCE03_ABSORPTION_EPOCH_QUALIFICATION.json'
    status['science03']['absorption_epoch_preservation']='SCIENCE03_ABSORPTION_EPOCH_PRESERVATION.json'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_owner_work','max_root_certificate_boxes','max_separate_stock_residual','max_independent_fortran_physical_difference','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
