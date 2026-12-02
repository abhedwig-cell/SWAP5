"""Preserve full-budget temporal refusal and invariant-bound native contracts."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_temporal_invariant import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    modes=('direct','refusal','cold','native-controls');routes=[]
    cases={opt:{m:load(RAW/(opt+'-'+m+'-result.json')) for m in modes} for opt in ('O0','O2')}
    for opt in cases:
        for mode in modes:
            value=cases[opt][mode];r=load(RAW/(opt+'-'+mode+'-route.json'))
            assert r['returncode']==0 and 0<r['seconds']<20;routes.append(r)
            assert value['status']=='SELECTED_TEMPORAL_ADMISSIBILITY_CONTROL_PASSED'
            assert value['kernel_sha256']==sha(Path(__file__).with_name('science03_temporal_invariant.py'))
        direct=cases[opt]['direct']['details'];assert direct['all_physical_source_and_water_fields_exactly_unchanged']
        for info in (direct['first_info'],direct['next_info']):
            assert info['continuous_temporal_invariant_checked'] and info['work']<=20000
        failure=cases[opt]['refusal']['details'];r=failure['real_full_budget_temporal_refusal']
        assert r['work']==10334<20000 and r['trial_head']==-.0905606837121494 and r['rate_queries']==384
        assert r['active_progress']['active_counter']>0
        assert failure['rollback_native_exact'] and failure['direct_smaller_retry_exact'] and failure['retry_then_followup_exact']
        cold=cases[opt]['cold']['details'];assert cold['actual_cold_water_followup_exact'] and cold['original_activation_preserved']
        for value in cases[opt]['native-controls']['details'].values():assert value
    for mode in modes:assert cases['O0'][mode]['details']==cases['O2'][mode]['details']
    for suffix in ('first','next'):assert (RAW/('O0-'+suffix+'.bin')).read_bytes()==(RAW/('O2-'+suffix+'.bin')).read_bytes()
    diagnosis=load(RECORD/'SCIENCE03_ACTIVE_TIME_INVARIANT_DIAGNOSIS.json')
    refusal=cases['O2']['refusal']['details']['real_full_budget_temporal_refusal']
    assert refusal['continuous_proof']['head_lower_cm']==diagnosis['original_continuous_head_lower_bound']
    direct=cases['O2']['direct']['details']
    q=dict(status='SELECTED_CONTINUOUS_TEMPORAL_INVARIANT_ENFORCED_FULL_BUDGET_REFUSAL_AND_COLD_RETRY_PASSED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_native_sha256=cases['O2']['direct']['source_native_sha256'],O0_O2_native_provider_and_all_checkpoint_bytes_exact=True,
        first_native_format='S3A00003',continued_native_format='S3A00004',
        temporal_contract='For this actual activation/forcing/constitutive box, derive a continuous-time max-law head barrier from positive water/source bounds and inward face fluxes. A fully evaluated integrated time path outside that necessary invariant is refused. No clipping, smoothing, threshold shift, clock reset, flux reduction, residual relaxation or work increase occurs.',
        continuous_head_lower_cm=diagnosis['original_continuous_head_lower_bound'],
        real_full_budget_temporal_refusal=refusal,
        normal_proposal_work_cap=20000,refused_proposal_used_full_normal_budget=True,
        accepted_first_proposal_work=direct['first_info']['work'],accepted_continued_proposal_work=direct['next_info']['work'],
        route_cap_seconds=20,max_route_seconds=max(r['seconds'] for r in routes),
        rollback_native_exact=True,direct_smaller_retry_exact=True,retry_then_actual_followup_exact=True,
        actual_fresh_process_cold_water_followup_exact=True,all_accepted_physical_source_and_water_fields_exactly_unchanged=True,
        native_binding='New typed format identities require the continuous temporal contract. Foreign old formats and missing binding are refused. Re-encoding the physically incompatible legacy large state with the new valid format/identity/checksum still fails the actual temporal gate; the native loader cannot bypass it.',
        native_controls=cases['O2']['native-controls']['details'],
        physical_law_changed=False,root_criteria_changed=False,water_criteria_changed=False,work_or_route_caps_increased=False,
        independent_evidence='SCIENCE03_ACTIVE_TIME_INVARIANT_DIAGNOSIS.json establishes the continuous barrier independently from existing native outputs. The accepted two-half-step state fields are exactly the earlier independently verified original nonlinear-clock flux/water states; only temporal admission and native format binding change.',
        temporal_accuracy_convergence='NOT_QUALIFIED; necessary invariant preservation is not a timestep accuracy proof.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['Selected1cmprocess context and explicit forcing event; no field-wide invariant or original day66 qualification.',
            'Frozen-real source/constitutive bounds remain distinct from full IEEE/libm proof.',
            'Only one active continuation is implemented; bounded general history and4/8step/source/spatial refinement remain open.',
            'No production temporal controller, dtmin policy, full native Fortran host or canonical admission is changed.'],
        next='Extend the original-law active history with bounded source preparation and complete contact guards enough for targeted4/8step comparison at this same physical endpoint. Qualify actual temporal convergence and source/spatial resolution; retain the continuous invariant and genuine full-budget refusal/retry/cold contracts. Preserve all full migration requirements.')
    output=RECORD/'SCIENCE03_TEMPORAL_INVARIANT_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('science03_temporal_invariant.py','run_science03_temporal_invariant.py','seal_science03_temporal_invariant.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_ACTIVE_TIME_INVARIANT_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_TEMPORAL_INVARIANT_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_TEMPORAL_INVARIANT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['temporal_invariant_qualification']=output.name
    status['science03']['temporal_invariant_preservation']='SCIENCE03_TEMPORAL_INVARIANT_PRESERVATION.json'
    status['stage']='SELECTED_CONTINUOUS_TIME_INVARIANT_ENFORCED_PHYSICAL_TIME_CONVERGENCE_OPEN'
    status['current_hypothesis']='A fully converged conservative large time path was shown to violate the selected continuous max-law head barrier. Versioned prototype native owners now enforce that necessary temporal contract: full-normal-budget physical refusal, exact rollback, smaller retry and actual cold followup pass O0/O2with unchanged accepted state/source/water fields. No physical law or budget change.4/8step accuracy/source/spatial/general-history and production/field gates remain open. Original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','accepted_first_proposal_work','accepted_continued_proposal_work','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
