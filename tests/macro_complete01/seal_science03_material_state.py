"""Preserve native owned history with exact qualification boundaries."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_material_state import RAW,HERE,SOURCES
from run_science03 import REPO,RECORD,sha


def load(p):return json.loads(Path(p).read_text())


def run():
    values={opt:load(RAW/(opt+'-result.json')) for opt in ('O0','O2')};routes=[]
    for opt,v in values.items():
        assert v['status']=='OPTIONAL_NATIVE_MATERIAL_HISTORY_OWNERSHIP_AND_PARTIAL_REFERENCE_REFUSAL_PASSED'
        assert v['runner_sha256']==sha(HERE/'run_science03_material_state.py')
        assert v['identity_and_shape_controls']==25 and v['reported_fields'][:5]==['25','6','12','184','812']
        assert sha(v['checkpoint'])==v['checkpoint_sha256'] and sha(v['executable'])==v['executable_sha256']
        for path,digest in v['source_sha256'].items():assert sha(REPO/path)==digest
        regression=load(RAW/(opt+'-regression-result.json'))
        assert regression['status']=='EXISTING_NATIVE_GEOMETRY_PROVIDER_DEFAULT_REGRESSION_PASSED'
        assert sha(regression['executable'])==regression['executable_sha256']
        assert regression['runner_sha256']==sha(HERE/'run_science03_supported_geometry_regression.py')
        for path,digest in regression['source_sha256'].items():assert sha(REPO/path)==digest
        for label in ('ownership','regression'):
            row=load(RAW/(opt+'-'+label+'-route.json'))
            assert row['returncode']==0 and 0<row['seconds']<20;routes.append(row)
    assert values['O0']['reported_fields']==values['O2']['reported_fields']
    statepath='src/runtime/mod_macropore_continuation_state.f90'
    guardpaths=['src/runtime/mod_macropore_single_column_runtime.f90',
        'src/runtime/mod_macropore_standard_rate_adapter.f90',
        'src/process/macropore/mod_ppa_wu05a6_sorptivity_history.f90']
    for p in guardpaths:
        assert 'if(allocated(accepted_macro%material_history)' in (REPO/p).read_text()
    q=dict(status='OPTIONAL_NATIVE_MATERIAL_HISTORY_OWNERSHIP_QUALIFIED_PROVIDER_AND_PRODUCTION_CODEC_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native_state=statepath,optional_member='material_history',schema=1,
        new_types=['macropore_material_history_t','macropore_material_patch_t',
            'macropore_material_frame_t','macropore_material_closed_epoch_t'],
        owned_history=['Per-cell common T, fixed reference volume and active epoch/begin time',
            'Per-patch domain/node/stable physical material ID, source-frame ID, physical wet birth, absorption activation, S0, actual birth reference and support interval',
            'Disposition and closing time/reference, plus separate closed-epoch reference records',
            'Raw chronological per-cell theta, capacity and contact endpoint frames; geometry/source-rule meaning bound by immutable external identities',
            'Physical time, physics/source identities, lineage and revision'],
        ownership_contract='Optional member participates in initialize/clear, readiness, intrinsic deep assignment/copy, bitwise same_values and logical payload bytes. No legacy scalar is reinterpreted or converted.',
        validation_scope='Structural and declared-history consistency: finite/nonnegative values, dimensions, chronological frames ending at accepted time, explicit frame/epoch references, active birth T<=common T, closed epoch records, and ordered material/activation identity. This does not independently reconstruct or prove actual S0/Tbirth from nonlinear hydraulic history.',
        physical_contact_activation='Same physical material ID may survive a saturation closure and reactivate with a later absorption epoch, retaining exact physical wet birth and fixed support. Reuse after dry or geometry death is refused. Reopened zero S0 is retained as explicit state.',
        history_bound=dict(maximum_records_per_array=20000,meaning='New exact-memory allocation ceiling, not an increase of a solver/source-work budget. No truncation or moment compression.',
            validation_complexity='Linear frame/patch ordering checks and indexed frame lookup; binary closed-epoch lookup, avoiding pairwise history scans.'),
        native_controls=dict(identity_shape_and_bitwise_mutation_controls=25,deep_copy_no_alias=True,
            closed_epoch_copy_and_reference_change_detected=True,physical_contact_survives_saturation_reactivation=True,
            clear_and_legacy_initialize_remove_optional_history=True,legacy_array_payload_bytes=184,optional_fixture_payload_bytes=812),
        selected_reference_proposal=dict(input='Actual qualified two-domain/two-cell S3WG0001 geometry; explicitly declared uniform material patches and a fixed-capacity 1->1.01day reference increment.',
            rejection='Actual source cap5: first patch reference accumulated only in a local candidate; second patch query exhausts budget at work6. Candidate remains unpublished, accepted complete state bitwise exact.',
            retry='Cap20000 computes4patches/work12; direct and retried typed candidates, including raw appended frames, common reference, time and revision, are bitwise identical.',
            limitation='Reference-only proposal in the qualification probe, not a production provider or a real coupled hydraulic rejection/step. No actual-water exchange or mass claim.'),
        legacy_guards=dict(source_sha256={p:sha(REPO/p) for p in guardpaths},
            source_verified='Old runtime, scalar adapter and scalar history update explicitly refuse the optional new-law state until an explicit new provider is wired.',
            empirical_new_history_full_runtime_test=False),
        default_regression='Existing tests/fpm/test_ppa_wu05_migmac02_provider_geometry.f90 compiled and executed O0checked/O2 with changed native state; passes. This is the geometry/provider regression, not every application or a new-law full runtime test.',
        O0_O2_reported_fields_exact=True,reported_fields=values['O2']['reported_fields'],
        route_cap_seconds=20,maximum_route_seconds=max(r['seconds'] for r in routes),source_work_cap=20000,
        runtime_legacy_default_behavior_changed=False,new_history_rate_provider_wired=False,
        production_codec_extended=False,full_native_restart_qualified=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Implement the native common-reference evaluation/provider against the owned accepted history, preserving actual source quadrature and nonlinear birth T. Exercise it through same-state candidate construction and actual coupled acceptance. Extend the production persistence adapter with explicit identity/schema and qualify fresh-process continuation; then advance the original application gates.')
    output=RECORD/'SCIENCE03_MATERIAL_STATE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    for opt,v in values.items():
        add('native/'+opt+'/ownership.exe',v['executable'])
        regression=load(RAW/(opt+'-regression-result.json'))
        add('native/'+opt+'/regression.exe',regression['executable'])
        for path in regression['source_sha256']:add('native-source/'+path,REPO/path)
    for p in SOURCES:add('native-source/'+str(p.relative_to(REPO)).replace('\\','/'),p)
    for p in guardpaths:add('native-source/'+p,REPO/p)
    for name in ('run_science03_material_state.py','run_science03_supported_geometry_regression.py',
            Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_MATERIAL_OWNER_CONTRACT_PRESERVATION.json')
    assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_MATERIAL_STATE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_MATERIAL_STATE_PRESERVATION.json';preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_material_state_qualification']=output.name
    status['science03']['native_material_state_preservation']=preservation.name
    status['stage']='OPTIONAL_NATIVE_MATERIAL_HISTORY_OWNED_COMMON_REFERENCE_PROVIDER_AND_CODEC_OPEN'
    status['current_hypothesis']='Distributed material history is now an optional typed member of the native macro state, carried through copy/equality/clear/readiness/payload; closed saturation epochs preserve physical contact identity. Actual partial reference-work refusal and exact retry/direct candidates pass O0/O2, and existing geometry/provider regression passes. Legacy operator explicitly refuses the new-law state. Full same-state provider, nonlinear birth reconstruction, production codec and original field gates remain open; day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Optional native macropore material history ownership; legacy scalar runtime explicitly refuses this new-law state until the new provider is wired.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_route_seconds','O0_O2_reported_fields_exact')}));print(json.dumps(receipt))


if __name__=='__main__':run()
