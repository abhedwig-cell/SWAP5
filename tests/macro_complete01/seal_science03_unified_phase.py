"""Preserve actual one-way phase qualification and its narrow proof scope."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_unified_phase import RAW
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def run():
    rows=[]
    for seep in ('youngs','ernst'):
        a,b=[json.loads((RAW/(o+'-'+seep+'.json')).read_text()) for o in ('O0','O2')]
        assert a['whole']==b['whole'] and a['final']==b['final']
        assert a['whole_native_sha256']==b['whole_native_sha256'] and a['final_native_sha256']==b['final_native_sha256']
        assert a['ray_certificate']==b['ray_certificate'] and a['independent_fortran']==b['independent_fortran']
        for r in (a,b):
            assert r['fixed_work_rollback_retry_exact'] and r['own_unsaturated_and_saturated_native_followup_exact']
            assert r['common_counter_frozen_only_after_saturation'] and r['unsupported_prefix_and_overflow_refused']
            for d in (r['diagnostics'],r['followup']):
                assert d['work_evaluations']<=20000
                assert max(abs(d['matrix_residual']),abs(d['macro_residual']))<2e-14
                for segment in d['segments']:
                    if segment['phase']=='SATURATED':
                        signs=segment['certificate']['endpoint_signs']
                        assert float(signs[0]['residual'][1])<0<float(signs[1]['residual'][0])
            with zipfile.ZipFile(RAW/'before-outward-endpoint-proof.zip') as before:
                previous=json.loads(before.read('raw/'+r['optimization']+'-'+seep+'.json'))
                assert r['whole_native_sha256']==previous['whole_native_sha256']
                assert r['final_native_sha256']==previous['final_native_sha256']
            rows.append(r)
    routes=[json.loads(p.read_text()) for p in RAW.glob('*-route.json')]
    assert len(routes)==4 and all(r['returncode']==0 and r['seconds']<20 for r in routes)
    q=dict(status='ONE_WAY_INITIAL_DRY_SATURATION_AND_PRESSURE_PHASE_QUALIFIED_SELECTED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        contract='SCIENCE03_UNIFIED_PHASE_CONTRACT.json',implementation='tests/macro_complete01/science03_unified_phase.py',
        same_owner='PhaseModel extends existing material-wall Model and State/Birth. No production provider or second production runtime introduced.',
        cases=4,seepage_options=['youngs','ernst'],o0_o2_state_native_exact=True,
        o0_o2_frozen_equation_certificates_exact=True,
        initial_ray_root='EXACTLY_ONE_ROOT_REAL_FROZEN_QUADRATURE_INITIAL_DRY_RAY',
        initial_ray_time_bracket=rows[0]['ray_certificate']['time_bracket'],
        ray_scope=rows[0]['ray_certificate']['limitation'],
        saturated_root='Full selected physical z bracket has outward positive derivative bound and outward strict opposite endpoint signs; exactly one root in declared real equation.',
        strengthened_endpoint_proof_native_postimages_unchanged=True,
        max_normalized_native_quadrature_difference=max(x['maximum_difference'] for r in rows for x in r['normalized_quadrature_controls']),
        independent_reference='Fortran real128 Youngs quadratic and Ernst quartic; saturated segment only, actual same post-event stock and native Ksat.',
        max_independent_fortran_difference=max(r['independent_fortran_max_difference'] for r in rows),
        max_separate_stock_residual=max(abs(d[k]) for r in rows for d in (r['diagnostics'],r['followup']) for k in ('matrix_residual','macro_residual')),
        max_proposal_work=max(d['work_evaluations'] for r in rows for d in (r['diagnostics'],r['followup'])),work_cap=20000,
        max_route_seconds=max(x['seconds'] for x in routes),route_cap=20,
        continuous_stocks_reference_and_material_history_at_saturation=True,
        pressure_left_zero_right_algebraic=True,
        native_before_and_after='Own active unsaturated continuation and own active saturated continuation exact. Initial dry payload crosses the event exactly. No active noninitial-unsaturated payload crossing saturation claim.',
        actual_initial_and_active_work_refusal_immutable=True,smaller_retry_direct_restored_exact=True,
        completed_proposal_rejection_and_replay_refusal=True,foreign_seepage_native_refused=True,
        unsupported_arbitrary_prefix_saturation_and_overflow_refused=True,
        desaturation='NOT_IMPLEMENTED_NOT_QUALIFIED',
        temporal_and_spatial_accuracy='Not established for a complete mixed phase cycle. Existing unsaturated refinements and independent saturated algebraic controls are scoped separately.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',
        whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_UNIFIED_PHASE_QUALIFICATION.json').write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for opt in ('O0','O2'):
        folder=Path(RES[opt]['path'])/'worker-science03-unified-phase-reference'
        for p in sorted(folder.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(folder).as_posix(),p)
    for name in ('science03_unified_phase.py','science03_saturation_ray.py','science03_phase_reference.f90',
                 'run_science03_unified_phase.py','seal_science03_unified_phase.py','science03_unified_contact.py',
                 'science03_native_interval.py','science03_coupled_path.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for name in ('SCIENCE03_UNIFIED_PHASE_CONTRACT.json','SCIENCE03_UNIFIED_PHASE_QUALIFICATION.json'):
        add('records/'+name,RECORD/name)
    priors=[]
    for stem in ('SCIENCE03_LATERAL_BASIS','SCIENCE03_UNIFIED_CONTACT','SCIENCE03_NATIVE_ROOT'):
        r=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text());assert sha(RECORD/r['archive'])==r['sha256'];priors.append(r)
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=files,required_prior_archives=priors,
                  source_checkpoint=q['source_checkpoint'])
    prior_archive=RECORD/'SCIENCE03_UNIFIED_PHASE_EVIDENCE.zip'
    priors.append(dict(archive=prior_archive.name,sha256=sha(prior_archive),scope='Immutable earlier qualification, before stronger endpoint signs'))
    archive=RECORD/'SCIENCE03_UNIFIED_PHASE_R1_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_UNIFIED_PHASE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    later_progress={k:status[k] for k in ('stage','current_hypothesis','next_action')} if status['science03'].get('desaturation_memory_contract') else {}
    status['stage']='SCIENCE03_INITIAL_DRY_SATURATION_RAY_AND_SATURATED_PRESSURE_PHASE_QUALIFIED_SELECTED'
    status['current_hypothesis']='The intrinsic-basis material owner now crosses its certified initial-dry saturation ray without stock/reference/history jumps and continues under one saturated pressure/stock owner with both explicit Youngs/Ernst unit-cell dry-wall options. O0/O2 native/history/rollback/retry are exact, and independent real128 saturated polynomials agree. The proof covers declared real quadrature equations only; arbitrary-prefix saturation, desaturation, overflow, topology, complete accuracy and field integration remain open. Original full day66 root remains UNKNOWN; whole production science RouteC.'
    status['next_action']='Close the absorption activation-epoch/reference contract for desaturation while retaining physical wet-birth history and accumulated common T. Qualify an independently derived drainage-onset limit before cycle implementation. Then establish arbitrary-prefix event/root guards, complete phase-cycle accuracy/topology and bounded history cost before canonical/full-profile integration. No original field period has been repeated.'
    status['science03']['unified_phase_qualification']='SCIENCE03_UNIFIED_PHASE_QUALIFICATION.json'
    status['science03']['unified_phase_preservation']='SCIENCE03_UNIFIED_PHASE_PRESERVATION.json'
    status['science03']['unified_phase_outward_endpoint_signs']=True
    status.update(later_progress)
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_proposal_work','max_separate_stock_residual','max_independent_fortran_difference','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
