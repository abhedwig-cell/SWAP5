"""Seal selected native material-reference evidence without field admission."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_material_reference import RAW,HERE,COMPONENT,load
from run_science03 import REPO,RECORD,sha


def run():
    values={opt:load(RAW/(opt+'-result.json')) for opt in ('O0','O2')}
    routes=[]
    for opt,v in values.items():
        assert v['status']=='NATIVE_GEOMETRY_WEIGHTED_MATERIAL_REFERENCE_ELEMENTARY_ORACLE_AND_SPLIT_CONTROLS_PASSED'
        assert v['runner_sha256']==sha(HERE/'run_science03_material_reference.py')
        assert v['component_sha256']==sha(COMPONENT)
        assert len(v['cases'])==14 and len(v['negative_controls'])==4 and all(v['negative_controls'].values())
        assert v['work_refusal']==dict(cap=20,work=21,status=2,increment_unpublished=True)
        for key in ('old','new'):
            assert sha(v['native_geometry_inputs'][key])==v['native_geometry_inputs'][key+'_sha256']
        for row in load(RAW/(opt+'-build.json'))['outputs'].values():
            assert sha(row['executable'])==row['executable_sha256']
            for path,digest in row['source_sha256'].items():assert sha(path)==digest
        route=load(RAW/(opt+'-route.json'))
        assert route['returncode']==0 and 0<route['seconds']<20
        routes.append(route)
    for key in ('cases','work_refusal','negative_controls','split_difference','split_error_allowance'):
        assert values['O0'][key]==values['O2'][key]
    q=dict(status='SELECTED_NATIVE_GEOMETRY_WEIGHTED_MATERIAL_REFERENCE_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native_component=str(COMPONENT.relative_to(REPO)).replace('\\','/'),
        equation='S0*P*(4/d)*L/(Fref*H) integral sqrt(1-V(t)/H) d sqrt(t-birth)',
        contract=dict(geometry='Actual shared cell capacity is affine on each declared epoch; nominal wall population P is distinct from actual per-domain capacity ratios.',
            material='One uniform surviving material patch, fixed length L and initial S0. Caller clips integration to actual birth/death and owns activation, accepted birth reference and closed memory.',
            reference='The increment is common theoretical sorption reference, not actual exchanged water. Fixed matrix normalization Fref*H; material support L included once.',
            clock='Stable positive root-age increment dt/(sqrt(age0)+sqrt(age1)); positive convex capacity interpolation in normalized root-age coordinates.',
            quadrature='Positive adaptive Simpson panels with an analytical frozen-real fourth-derivative remainder and explicit roundoff allowance; recursive positive pairwise summation.',
            refusal='No increment published on invalid input, actual source-work exhaustion, panel limit or insufficient arithmetic resolution. No state mutation.'),
        selected_cases=values['O2']['cases'],
        independent_reference='Separately compiled real128 elementary antiderivative with independent positive Gauss32/64 verification, original affine capacity evaluated from physical time. No native proposed bounds or quadrature values passed to oracle.',
        actual_geometry_input_scope='Four uniform patches from the qualified S3WG0001 two-domain/two-cell capacity followup. Physical-time epoch and uniform S0/age are declared fixture data; legacy theta_ref is never reinterpreted as a new common T.',
        O0_O2_all_reported_case_values_exact=True,
        maximum_absolute_reference_error=values['O2']['maximum_absolute_reference_error'],
        split_difference=values['O2']['split_difference'],split_error_allowance=values['O2']['split_error_allowance'],
        work_cap=20000,panel_cap=256,maximum_source_work=max(c['work'] for c in values['O2']['cases'].values()),
        actual_work_refusal=values['O2']['work_refusal'],negative_controls=values['O2']['negative_controls'],
        prior_failed_attempt='before-pairwise-reference-summation.zip preserves the previous source, binaries and raw refusal. Ordinary sum used an O(n) roundoff allowance and refused birth-within-epoch at 134 panels/work801. Pairwise sum reduces accumulation depth, keeping the tolerance, equations, work and panel caps unchanged.',
        route_cap_seconds=20,maximum_route_seconds=max(r['seconds'] for r in routes),
        limitation='Selected finite inputs and affine epochs only. Analytical remainder plus roundoff allowance is not a formal IEEE/libm enclosure proof. No arbitrary nonlinear geometry interpolation, complete contact-motion quadrature, coupled hydraulic root, nonlinear S0/Tbirth feedback, material owner, production codec or field qualification is claimed.',
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',
        whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        next='Bind material activation/birth reference and accumulated geometry epochs to the native accepted/trial owner; qualify actual rollback and fresh-process continuation without reinterpreting legacy scalar theta_ref. Keep history and source-work budgets explicit before full coupled operator and original field gates.')
    output=RECORD/'SCIENCE03_MATERIAL_REFERENCE_QUALIFICATION.json'
    output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    add('native-source/'+COMPONENT.name,COMPONENT)
    for name in ('run_science03_material_reference.py','science03_material_reference_probe.f90',
            'science03_material_reference_oracle.f90','science03_reference_gauss.f90',Path(__file__).name):
        add('source/'+name,HERE/name)
    for opt in ('O0','O2'):
        for kind,row in load(RAW/(opt+'-build.json'))['outputs'].items():
            add('native/'+opt+'/'+kind+'.exe',row['executable'])
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_WATER_SUPPORTED_GEOMETRY_PRESERVATION.json')
    assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_MATERIAL_REFERENCE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_MATERIAL_REFERENCE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['material_reference_qualification']=output.name
    status['science03']['material_reference_preservation']='SCIENCE03_MATERIAL_REFERENCE_PRESERVATION.json'
    status['stage']='NATIVE_AFFINE_GEOMETRY_MATERIAL_REFERENCE_QUALIFIED_ACCEPTED_OWNER_COMPOSITION_OPEN'
    status['current_hypothesis']='Native wall-weighted material reference now integrates actual affine capacity history over stable root age. Four supported-geometry patches plus birth/death, geometry-sign, old-age and split controls agree with independent real128 elementary/Gauss checks, O0/O2 exact. Actual work exhaustion refuses without publishing an increment. This is an explicit unwired primitive, not a complete material owner or field operator. Original day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next']
    status['interfaces_changed'].append('Explicit experimental native evaluate_material_reference_increment; default runtime unchanged.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_source_work','maximum_route_seconds','maximum_absolute_reference_error')}))
    print(json.dumps(receipt))


if __name__=='__main__':run()
