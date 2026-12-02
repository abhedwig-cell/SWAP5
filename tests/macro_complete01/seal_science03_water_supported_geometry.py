"""Preserve native water-supported geometry and its precise composition scope."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_water_supported_geometry import RAW,HERE,TYPED,REFERENCE
from run_science03 import REPO,RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    values={opt:load(RAW/(opt+'-result.json')) for opt in ('O0','O2')};routes=[]
    for opt,v in values.items():
        assert v['status']=='SELECTED_NATIVE_WATER_SUPPORTED_GEOMETRY_AND_ORIGINAL_CAPACITY_COMPARISON_PASSED'
        assert v['source_sha256']==sha(HERE/'run_science03_water_supported_geometry.py')
        assert v['probe_sha256']==sha(HERE/'science03_water_supported_geometry_probe.f90')
        assert v['actual_component_fresh_process_stock_transfer_followup_exact']
        assert len(v['component_codec_negative_controls'])==4 and all(v['component_codec_negative_controls'].values())
        assert len(v['cases'])==7 and v['controls']==[[12,18]]
        for case in v['cases']:
            assert case['work']<=20000 and max(map(abs,(case['values'][0],case['values'][4],case['values'][5])))<2e-14
        for label in ('geometry-direct-next.bin','geometry-cold-next.bin'):
            assert sha(RAW/(opt+'-'+label))==v['followup_sha256']
        assert sha(RAW/(opt+'-geometry-state.bin'))==v['component_checkpoint_sha256']
        for p,digest in v['typed_source_sha256'].items():assert sha(REPO/p)==digest
        b=load(RAW/(opt+'-build.json'));assert sha(b['executable'])==b['executable_sha256']
        r=load(RAW/(opt+'-route.json'));assert r['returncode']==0 and 0<r['seconds']<20;routes.append(r)
        regression=load(RAW/(opt+'-regression-result.json'))
        assert regression['status']=='EXISTING_NATIVE_GEOMETRY_PROVIDER_DEFAULT_REGRESSION_PASSED'
        assert regression['runner_sha256']==sha(HERE/'run_science03_supported_geometry_regression.py')
        assert sha(regression['executable'])==regression['executable_sha256']
        for p,digest in regression['source_sha256'].items():assert sha(REPO/p)==digest
        r=load(RAW/(opt+'-regression-route.json'));assert r['returncode']==0 and 0<r['seconds']<20;routes.append(r)
    for key in ('cases','controls','component_checkpoint_sha256','followup_sha256','component_codec_negative_controls'):
        assert values['O0'][key]==values['O2'][key]
    cases=values['O2']['cases'];assert cases[1]['values'][6:8]==list(reversed(cases[6]['values'][6:8]))
    assert cases[1]['values'][-1]==cases[6]['values'][-1]
    assert cases[3]['values'][1]>0 and cases[3]['values'][2]==0
    name=TYPED[2];current=(REPO/name).read_text()
    previous=subprocess.check_output(['git','show','HEAD:'+name],text=True)
    stripped=current.replace('  use, intrinsic :: ieee_arithmetic, only: ieee_is_finite\n','')
    stripped=stripped.replace('  public :: retain_water_supported_macropore_geometry\n','')
    begin=stripped.index('  subroutine retain_water_supported_macropore_geometry(')
    end=stripped.index('  end subroutine retain_water_supported_macropore_geometry',begin)+len('  end subroutine retain_water_supported_macropore_geometry')
    stripped=stripped[:begin]+stripped[end:]
    assert stripped.split()==previous.split()
    q=dict(status='NATIVE_WATER_SUPPORTED_GEOMETRY_ORIGINAL_CAPACITY_AND_CONSERVATIVE_COMPOSITION_PASSED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native_component=name,public_procedure='retain_water_supported_macropore_geometry',
        component_added=True,runtime_default_behavior_changed=False,existing_procedure_tokens_unchanged=True,
        geometry_contract=dict(
            prediction='Original soil shrinkage/subsidence and nominal domain partition provide an equilibrium candidate. They do not uniquely define the accepted capacity when existing water limits closure.',
            accepted_state='Keep actual accepted per-domain/per-cell capacities as hysteresis state, in addition to water. Do not regenerate them from current theta or force an equilibrium domain ratio after a water-supported event.',
            closure='For each standard pooled domain, compare the common candidate water total with predicted capacity. If it is larger, restore only positive losses of accepted capacity, using the original top-down prefix and proportional lost-capacity rule. Refuse an unrecoverable shortage or nonphysical total void volume; do not create an unbooked opening or matrix exchange.',
            common_state='The caller supplies the same candidate domain water used in its residual. Geometry support is not independent post-convergence clipping. It must be recomputed as part of that coupled candidate before same-state acceptance.',
            transfer='Capacity changes are not water transfers. Existing standard-storage composition retains domain water and redistributes it bottom-up. A local old water pocket exceeding a new cell capacity need not leave the domain if total capacity suffices.',
            shared_cell_geometry='Actual cell void volume is the sum of supported domain capacities. The cell wall correction follows that actual total. Nominal domain weights remain distinct from hysteretic actual volume ratios; their material-wall interpretation must be bound explicitly in the coupled history owner.',
            scope='Standard pooled domains, qualified here on surviving one/two-cell topologies. MB kinematic-wave geometry and arbitrary topology recovery are not qualified by these controls.',
            diagnostics='As in original MPVOLUME(2), predicted subsidence/surface-entry diagnostics are carried separately from the restored capacity. No claim is made that a water-supported state satisfies the unconstrained single-valued theta-to-capacity formula. The selected owner must bind surface connectivity and geometry-reference epochs explicitly.'),
        source_comparison='Actual unmodified original MPVOLUME(2) is linked to each native witness. Symmetric/asymmetric domain water, prefix restoration, enough total capacity despite local overflow, reopening and domain permutation agree in capacity within roundoff.',
        O0_O2_scope='New native component and probe compiled O0/O2; original macropore object uses its named O0/O2 variant, unchanged original donor dependency pool is O2. This is not a full native Richards trajectory.',
        O0_O2_all_reported_values_and_component_checkpoint_bytes_exact=True,cases=cases,
        maximum_original_capacity_difference_cm=max(c['values'][0] for c in cases),
        maximum_zero_exchange_inventory_error_cm=max(abs(c['values'][4]) for c in cases),
        contrasting_geometry_return='The existing return-to-matrix closure transfers0.01cm in case4 although each domain still has enough total predicted capacity. The water-supported pooled closure retains the water and redistributes it within the domain. Both closures can conserve their own ledgers; they are different physical models.',
        work_cap=20000,maximum_component_work=max(c['work'] for c in cases),
        actual_partial_geometry_work_refusal=dict(cap=11,work=12,invalid_output_unpublished=True,
            accepted_state_exact=True,retry_capacity_exact_to_direct=True),
        rejected_controls=['Unrecoverable opening beyond accepted lost capacity','Nonfinite candidate water',
            'Replacing actual accepted capacity by equilibrium capacity before the next transfer'],
        component_restart=dict(format='S3WG0001_fixture_only',
            actual_fresh_process_followup_exact=True,all_current_typed_continuation_fields_preserved=True,
            prescribed_stock_transfer_to_matrix_cm=.001,missing_geometry_history_control_refused=True,
            negative_controls=values['O2']['component_codec_negative_controls'],
            limitation='This checks geometry/stock-transfer composition with the current typed scalar history fields. It is not the production S5MAC006 codec, a complete physical time step, or a full material/sorption-history restart qualification.'),
        default_native_geometry_regression=dict(test='tests/fpm/test_ppa_wu05_migmac02_provider_geometry.f90',
            O0_O2_passed=True,unchanged_return_model_controls_retained=True),
        route_cap_seconds=20,maximum_route_seconds=max(r['seconds'] for r in routes),
        material_Gamma_history_and_complete_hydraulic_root_qualified=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Compose the actual supported cell/domain capacities and contact motion with the nonlinear common material reference. Integrate Gamma(s) over source age instead of multiplying an old counter by the new wall factor; keep physical wet age, absorption activation, accepted birth reference and closed contribution distinct. Port and qualify the history primitive in the existing native owner before selecting the complete operator and original field application gates.')
    output=RECORD/'SCIENCE03_WATER_SUPPORTED_GEOMETRY_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    for path in TYPED:add('native-source/'+Path(path).name,REPO/path)
    for file in ('science03_water_supported_geometry_probe.f90','run_science03_water_supported_geometry.py',
            'run_science03_supported_geometry_regression.py',Path(__file__).name):add('source/'+file,HERE/file)
    for opt in ('O0','O2'):
        add('native/'+opt+'/probe.exe',Path(load(RAW/(opt+'-build.json'))['executable']))
        add('native/'+opt+'/regression.exe',Path(load(RAW/(opt+'-regression-result.json'))['executable']))
    add('original-source/macropore.f90',REFERENCE/'build/swap-selected/macropore.f90')
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_STORAGE_REACTION_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_WATER_SUPPORTED_GEOMETRY_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_WATER_SUPPORTED_GEOMETRY_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['water_supported_geometry_qualification']=output.name
    status['science03']['water_supported_geometry_preservation']='SCIENCE03_WATER_SUPPORTED_GEOMETRY_PRESERVATION.json'
    status['stage']='NATIVE_WATER_SUPPORTED_GEOMETRY_COMPONENT_QUALIFIED_COMMON_MATERIAL_HISTORY_COMPOSITION_OPEN'
    status['current_hypothesis']='Native standard-domain geometry can retain lost accepted capacity for candidate water, matching original MPVOLUME(2) on selected symmetric/asymmetric and prefix controls without an invented matrix transfer. Existing owner composes conserved water; real partial-work refusal/retry and fresh-process component transfer reproduce exactly O0/O2. Accepted capacities are required hysteresis state. The API is explicit and unwired; default native geometry regression passes. Material Gamma/common-reference coupling and full hydraulic/native/field gates remain open. Original day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status.setdefault('interfaces_changed',[]).append('Explicit experimental native retain_water_supported_macropore_geometry component; existing runtime default unchanged.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_original_capacity_difference_cm','maximum_component_work','maximum_route_seconds','runtime_default_behavior_changed')}));print(json.dumps(receipt))


if __name__=='__main__':run()
