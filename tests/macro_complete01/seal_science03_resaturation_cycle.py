"""Assess and preserve the own native wet/saturated/drained/resaturated cycle."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_resaturation_cycle import RAW
from run_science03_absorption_epoch import RAW as PREVIOUS
from science03_original_soil import Soil
from science03_absorption_epoch import EpochModel
from run_science03_common_contact_reference import SOILS
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def run():
    cases=[]
    for seep in ('youngs','ernst'):
        a,b=[json.loads((RAW/(o+'-'+seep+'.json')).read_text()) for o in ('O0','O2')]
        assert a['trace']==b['trace'] and a['final']==b['final']
        assert a['final_native_sha256']==b['final_native_sha256']
        assert a['independent_references']==b['independent_references']
        for r in (a,b):
            assert r['old_qualified_prefix_physical_state_exact'] and r['old_changed_forcing_payload_refused']
            assert r['own_native_before_and_after_resaturation_exact'] and r['three_actual_work_refusals_rollback_retry_exact']
            assert r['saturated_new_births_have_zero_active_reference'] and r['closed_reference_preserved']
            assert len(r['epoch_mutations_refused'])==3 and r['changed_forcing_native_refused']
            event=r['trace'][-2]['info']['events'][0]
            assert event['certificate']['status']=='EXACTLY_ONE_RESATURATION_ROOT_REAL_REACTIVATED_RECEDING_PREFIX'
            assert event['stock_jump']==event['theoretical_total_jump']==0
            assert r['trace'][-3]['info']['segments'][0]['certificate']['status']=='EXACTLY_ONE_ROOT'
            assert r['trace'][-3]['info']['next_saturation_certificate'] is not None
            cases.append(r)
    # Refactoring the boundary accessor and native tag leaves the predecessor
    # numerical law and its exact recorded own native extension unchanged.
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    expected=json.loads((RECORD/'SCIENCE03_ABSORPTION_EPOCH_PREMISES.json').read_text())['output_native_sha256']
    for opt in ('O0','O2'):
        model=EpochModel(Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1),calibration)
        old=model.restore((PREVIOUS/(opt+'-youngs-final.bin')).read_bytes());state,_=model.advance(old,1.321)
        assert hashlib.sha256(model.native(state)).hexdigest()==expected
    routes=[json.loads(p.read_text()) for p in RAW.glob('*-route.json')]
    assert len(routes)==4 and all(r['returncode']==0 and r['seconds']<20 for r in routes)
    build_costs=[sum(row['seconds'] for row in json.loads((RAW/(opt+'-build.json')).read_text())['build']) for opt in ('O0','O2')]
    assert max(build_costs)<20
    new_steps=[x for r in cases for x in r['trace'][-3:]]
    q=dict(status='SAME_OWNER_WET_SATURATED_DRAINED_RESATURATED_NATIVE_CYCLE_QUALIFIED_SELECTED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        contract='SCIENCE03_RESATURATION_CYCLE_CONTRACT.json',implementation='tests/macro_complete01/science03_resaturation_cycle.py',
        native='S3P00003',cases=4,seepage_options=['youngs','ernst'],
        o0_o2_state_native_certificates_exact=True,old_physical_prefix_exact=True,
        predecessor_native_and_recorded_followup_unchanged=True,foreign_old_codec_and_changed_return_forcing_refused=True,
        own_native_restarts_in_drainage_rewetting_and_saturated_tail_exact=True,
        actual_work_refusals_rejected_token_rollback_direct_retry_exact=True,
        active_epoch_deactivated_only_at_proved_saturation=True,closed_reference_and_material_history_preserved=True,
        saturated_new_wet_births_zero_active_reference=True,
        max_separate_stock_residual=max(abs(x['info'][k]) for x in new_steps for k in ('matrix_residual','macro_residual')),
        max_proposal_work=max(x['info']['work_evaluations'] for x in new_steps),work_cap=20000,
        independent_references='Actual original native soil ABI with pointwise wall trapezoids for Hb=.5; independent real128 cubic event and Youngs quadratic/Ernst quartic saturated stock.',
        max_independent_reference_physical_difference=max(x['max_physical_difference'] for r in cases for x in r['independent_references']),
        max_independent_event_duration_difference=max(x['duration_difference'] for r in cases for x in r['independent_references'] if 'duration_difference' in x),
        independent_policy='Owner64numerical-root iterations unchanged; standalone real128 reference uses at most128bisections per independent polynomial root. Native/trapezoid reference source and wall queries<=20000. All routes<20seconds.',
        max_route_seconds=max(x['seconds'] for x in routes),route_cap=20,
        max_compile_link_seconds=max(build_costs),
        accuracy_scope='Selected interval root/phase and native composition proof plus independent algebra/kernel controls. Full-cycle time/grid convergence and all physical options not inherited.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Qualify saturation from an existing unsaturated prefix with nonzero active theoretical reference and continuing/new wet births; current zero-active-theory cubic cannot be inherited. Then multi-cell/perched-attached/empty-overflow and bounded-history/full-option gates before field integration.')
    assert q['max_separate_stock_residual']<2e-14 and q['max_proposal_work']<=20000
    (RECORD/'SCIENCE03_RESATURATION_CYCLE_QUALIFICATION.json').write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for opt in ('O0','O2'):
        folder=Path(RES[opt]['path'])/'worker-science03-resaturation-reference'
        for p in sorted(folder.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(folder).as_posix(),p)
    for name in ('science03_resaturation_cycle.py','science03_resaturation_reference.f90','run_science03_resaturation_cycle.py',
                 'seal_science03_resaturation_cycle.py','science03_absorption_epoch.py','audit_science03_resaturation_prefix.py',
                 'science03_unified_phase.py','science03_unified_contact.py','science03_epoch_reference.f90'):
        add('source/'+name,Path(__file__).with_name(name))
    for name in ('SCIENCE03_RESATURATION_CYCLE_CONTRACT.json','SCIENCE03_RESATURATION_CYCLE_QUALIFICATION.json','SCIENCE03_RESATURATION_PREFIX_PROOF.json'):
        add('records/'+name,RECORD/name)
    priors=[]
    for stem in ('SCIENCE03_ABSORPTION_EPOCH','SCIENCE03_UNIFIED_PHASE','SCIENCE03_NATIVE_ROOT'):
        r=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text());assert sha(RECORD/r['archive'])==r['sha256'];priors.append(r)
    archive=RECORD/'SCIENCE03_RESATURATION_CYCLE_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=files,required_prior_archives=priors,source_checkpoint=q['source_checkpoint']),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_RESATURATION_CYCLE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['stage']='SCIENCE03_SAME_OWNER_RESATURATION_NATIVE_CYCLE_QUALIFIED_SELECTED'
    status['current_hypothesis']='The intrinsic material/epoch owner now completes its selected wet/saturated/draining/resaturated native trajectory under both Youngs/Ernst seepage options. Actual own pre-return physics is unchanged, positive-boundary rewetting has its own full selected-head certificate, the next saturation duration is proved, and the saturated tail retains closed theory/material births. O0/O2 state/native/refusal/retry and independent source-native/cubic-polynomial controls pass. General active-reference/new-birth saturation and full spatial/topology/options/integration remain open. Original full day66 root remains UNKNOWN; whole production science RouteC.'
    status['next_action']=q['next']+' Preserve same-state, independent mass, complete native state and budget contracts. No original field period before complete independent operator qualification; reconcile canonical before integration.'
    status['science03']['resaturation_cycle_qualification']='SCIENCE03_RESATURATION_CYCLE_QUALIFICATION.json'
    status['science03']['resaturation_cycle_preservation']='SCIENCE03_RESATURATION_CYCLE_PRESERVATION.json'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_proposal_work','max_separate_stock_residual','max_independent_reference_physical_difference','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
