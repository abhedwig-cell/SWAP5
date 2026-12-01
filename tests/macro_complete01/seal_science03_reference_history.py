"""Preserve the component-native nonlinear reference functional."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_reference_history import RAW
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def run():
    a,b=[json.loads((RAW/(opt+'-result.json')).read_text()) for opt in ('O0','O2')]
    for key in ('anchor_sha256','first_reference','nonlinear_birth_samples','final','final_reference',
                'first_info','final_info','smaller_info','final_native_sha256'):
        assert a[key]==b[key],key
    for suffix in ('anchor','first','smaller','final'):
        assert (RAW/('O0-'+suffix+'.bin')).read_bytes()==(RAW/('O2-'+suffix+'.bin')).read_bytes()
    routes=[json.loads((RAW/(opt+'-route.json')).read_text()) for opt in ('O0','O2')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    for result in (a,b):
        assert result['cold_process_native_and_reference_exact'] and result['future_birth_references_unchanged_by_later_frame']
        assert result['direct_smaller_prescribed_path_native_exact'] and result['foreign_water_codec_refused']
        assert len(result['mutations_refused'])==5 and result['actual_work_refusal']['unchanged_native']
    q=dict(status='SELECTED_SELF_CONTAINED_REFERENCE_COMPONENT_QUALIFIED_NOT_WATER_OPERATOR',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        contract='SCIENCE03_ACTIVE_REFERENCE_BIRTH_MAP_CONTRACT.json',implementation='tests/macro_complete01/science03_reference_history.py',
        native='S3R00001',o0_o2_native_and_reference_exact=True,
        no_recursive_owner_or_external_history_file=True,anchor_identity_and_complete_material_sources_preserved=True,
        prefix_Tbirth_maps_unchanged=True,future_Tbirth_reconstructed_from_common_history=True,
        derived_current_reference_not_a_required_native_cache=True,
        cold_process_only_component_native_plus_normal_constitutive_parameters=True,
        unknown_law_missing_history_wrong_anchor_support_and_extra_cache_refused=True,
        true_component_work_refusal_and_direct_smaller_prescribed_extension_exact=True,
        counter_reconstruction_unchanged_by_later_material=True,
        max_extension_work=max(r[k]['work_evaluations'] for r in (a,b) for k in ('first_info','final_info','smaller_info')),
        work_cap=20000,work_policy='Public component calls charge native-anchor validation, material validations and each source quadrature point. Extension old/candidate validation and reconstruction share one counter. Fixed setup parameters/library identity are normal model initialization.',
        max_real128_reference_difference=max(r['independent_real128']['max_difference'] for r in (a,b)),
        independent='Separate Fortran real128 executable, direct geometric birth inversion and analytic age primitives, frozen actual prefix/future frames and calibration; no Python functional implementation imported.',
        max_observed_nonlinear_Tbirth_difference_from_endpoints=max(abs(x['difference']) for r in (a,b) for x in r['nonlinear_birth_samples']),
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        no_water_step_accepted=True,no_physical_event_claimed=True,
        limitations=['Only selected static growth with all old material surviving; no clipping/drying/rewetting or changing Gamma.',
            'This is a material/reference component native, not a complete water-owner restart qualification.',
            'Frozen quadrature functional verified; continuous-space/time accuracy and independent whole trajectory remain separate gates.',
            'No extension after a frame reaches thetaS; epoch closure/reactivation belongs to the water/phase owner.'],
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Use this exact self-contained reference component in one selected conservative time-integrated water candidate. Integrate native boundary and pointwise lateral flux on the same path, charge nested material/native work, and independently assess residual/event/root domains before any accepted native water transition.')
    assert q['max_extension_work']<=20000 and q['max_real128_reference_difference']<2e-15
    output=RECORD/'SCIENCE03_REFERENCE_HISTORY_QUALIFICATION.json'
    output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for opt in ('O0','O2'):
        folder=Path(RES[opt]['path'])/'worker-science03-reference-history'
        for p in sorted(folder.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(folder).as_posix(),p)
    for name in ('science03_reference_history.py','run_science03_reference_history.py','science03_reference_history_reference.f90','seal_science03_reference_history.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    priors=[]
    for stem in ('SCIENCE03_ACTIVE_REFERENCE_BIRTH_MAP','SCIENCE03_NATIVE_ROOT'):
        receipt=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text())
        assert sha(RECORD/receipt['archive'])==receipt['sha256'];priors.append(receipt)
    archive=RECORD/'SCIENCE03_REFERENCE_HISTORY_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_REFERENCE_HISTORY_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['science03']['reference_history_qualification']=output.name
    status['science03']['reference_history_preservation']='SCIENCE03_REFERENCE_HISTORY_PRESERVATION.json'
    status['next_action']=q['next']+' Existing production physics, all budgets and wider admission gates remain unchanged.'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_extension_work','max_real128_reference_difference','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
