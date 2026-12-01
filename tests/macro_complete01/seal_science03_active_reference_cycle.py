"""Preserve the selected active-reference event and its accuracy limitation."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_active_reference_cycle import RAW
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def run():
    cases=[]
    for seep in ('youngs','ernst'):
        a,b=[json.loads((RAW/(opt+'-'+seep+'-result.json')).read_text()) for opt in ('O0','O2')]
        for key in ('prefix','proposal','diagnostics','retry','retry_diagnostics','tail','tail_diagnostics'):
            assert a[key]==b[key],key
        for suffix in ('prefix','saturated','retry','direct','final'):
            assert (RAW/('O0-'+seep+'-'+suffix+'.bin')).read_bytes()==(RAW/('O2-'+seep+'-'+suffix+'.bin')).read_bytes()
        for result in (a,b):
            assert result['native_cold'] and result['direct_smaller_retry_equal'] and result['foreign_codec_refused']
            assert result['refusal']['unchanged_native']
            cases.append(result)
    routes=[json.loads((RAW/(opt+'-'+seep+'-route.json')).read_text()) for opt in ('O0','O2') for seep in ('youngs','ernst')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    refinements=[]
    for n in (2,4,8,16,32,64):
        r=json.loads((RAW/('refinement-'+str(n)+'.json')).read_text())
        route=json.loads((RAW/('refinement-'+str(n)+'-route.json')).read_text())
        assert route['returncode']==0 and route['seconds']<20
        refinements.append(dict(n=n,event_time=r['events'][0]['time'],macro=r['final']['macro'],
            closed_reference=r['final']['closed_reference'],seconds=route['seconds'],
            max_work=max(step['work_evaluations'] for step in r['steps'])))
    steps=[r[k] for r in cases for k in ('diagnostics','retry_diagnostics','tail_diagnostics')]
    qualification=dict(status='SELECTED_ACTIVE_REFERENCE_EVENT_NATIVE_AND_STOCK_QUALIFIED_TEMPORAL_ACCURACY_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        cases=4,native='S3P00004',o0_o2_state_native_certificates_exact=True,
        selected_prefix_physical_predecessor_exact=True,foreign_predecessor_codec_refused=True,
        genuine_work_refusal_rollback_direct_smaller_retry_exact=True,own_native_before_and_after_event_exact=True,
        original_material_births_and_closed_reference_retained=True,new_wet_birth_reference_witness=True,
        event_time=cases[0]['diagnostics']['events'][0]['time'],
        root_certificate='Complete selected stock-admissible duration domain: positive upper-exchange exclusion before neutral stock, outward actual age-Gauss value/derivative proof after neutral stock.',
        root_limit='Frozen real coefficient quadrature equations; IEEE/libm errors not formally enclosed. Ordinary unsaturated roots remain provisional numerical roots.',
        max_separate_stock_residual=max(abs(s[k]) for s in steps for k in ('matrix_residual','macro_residual')),
        max_proposal_work=max(s['work_evaluations'] for s in steps),work_cap=20000,
        independent='Standalone real128 Fortran: direct birth inversion/age mapping, common theoretical closure, pointwise max and scalar bisection; receives preserved native/calibration/quadrature/physical prefix, imports no Python equation helper.',
        max_independent_event_duration_difference=max(r['independent_real128']['duration_difference'] for r in cases),
        max_independent_reference_exchange_difference=max(r['independent_real128']['max_reference_exchange_difference'] for r in cases),
        independent_iteration_cap=128,owner_iteration_cap=64,interval_box_cap=256,
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        time_refinement=dict(rows=refinements,qualification='NOT_QUALIFIED',
            finding='Transition time and accumulated theory shift materially under refinement. Final two event times differ by more than .007day; no convergence order or accuracy tolerance is established.',
            disposition='No128route:64route already approaches20second cap. No budget or physics change. Establish a source-grounded transient reference/error contract before further scaling.'),
        absolute_clock_covariance_pilot='Constitutive-only translation probe retained; at65536day origin candidate physical differences reach3.76e-14. Existing absolute-clock law unchanged; no shifted native trajectory admission.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Diagnose fixed-prefix time-discretization error versus wall quadrature/history error using preserved refinement traces and source equations; define an independently checkable transient/error contract without extending route or work budgets. Then changing-capacity, topology, physical options and production/canonical/field gates.')
    assert qualification['max_separate_stock_residual']<2e-14 and qualification['max_proposal_work']<=20000
    assert max(r['max_work'] for r in refinements)<=20000
    (RECORD/'SCIENCE03_ACTIVE_REFERENCE_CYCLE_QUALIFICATION.json').write_text(json.dumps(qualification,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for opt in ('O0','O2'):
        folder=Path(RES[opt]['path'])/'worker-science03-active-reference'
        for p in sorted(folder.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(folder).as_posix(),p)
    for name in ('science03_active_reference_event.py','science03_active_reference_cycle.py',
                 'science03_active_reference_root.f90','run_science03_active_reference_cycle.py',
                 'audit_science03_active_reference_refinement.py','seal_science03_active_reference_cycle.py',
                 'science03_unified_contact.py','science03_unified_phase.py','science03_absorption_epoch.py','science03_resaturation_cycle.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for name in ('SCIENCE03_ACTIVE_REFERENCE_EVENT_CONTRACT.json','SCIENCE03_ACTIVE_REFERENCE_PREFIX_SELECTION.json',
                 'SCIENCE03_ACTIVE_REFERENCE_PREFIX_O2.bin','SCIENCE03_ACTIVE_REFERENCE_CYCLE_QUALIFICATION.json'):
        add('records/'+name,RECORD/name)
    priors=[]
    for stem in ('SCIENCE03_RESATURATION_CYCLE','SCIENCE03_NATIVE_ROOT','SCIENCE03_REFERENCE_BASIS'):
        p=RECORD/(stem+'_PRESERVATION.json')
        receipt=json.loads(p.read_text());assert sha(RECORD/receipt['archive'])==receipt['sha256'];priors.append(receipt)
    archive=RECORD/'SCIENCE03_ACTIVE_REFERENCE_CYCLE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=files,required_prior_archives=priors),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_ACTIVE_REFERENCE_CYCLE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['stage']=qualification['status']
    status['current_hypothesis']='Selected nonzero active-theory saturation with old and new material births now has a complete duration root certificate, independent real128 confirmation and exact O0/O2 native/refusal/retry composition. Fixed-prefix temporal refinement shows substantial phase-time and theory sensitivity, so process accuracy remains open and production admission remains closed. Full original day66 root UNKNOWN; science RouteC.'
    status['next_action']=qualification['next']
    status['science03']['active_reference_cycle_qualification']='SCIENCE03_ACTIVE_REFERENCE_CYCLE_QUALIFICATION.json'
    status['science03']['active_reference_cycle_preservation']='SCIENCE03_ACTIVE_REFERENCE_CYCLE_PRESERVATION.json'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:qualification[k] for k in ('status','event_time','max_separate_stock_residual','max_proposal_work','max_independent_reference_exchange_difference','max_route_seconds')}))
    print(json.dumps(receipt))


if __name__=='__main__':run()
