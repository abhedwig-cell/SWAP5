"""Preserve native chronological clock reconstruction and its exact scope."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_history_reference import RAW,HERE,COMPONENT,load
from run_science03 import REPO,RECORD,sha


def run():
    values={};routes=[];build_times={}
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-build.json'));build_times[opt]=0
        for row in build['outputs'].values():
            assert sha(row['executable'])==row['executable_sha256']
            assert row['recipe']['returncode']==0;build_times[opt]+=row['recipe']['seconds']
            for path,digest in row['source_sha256'].items():assert sha(REPO/path)==digest
        for label in ('8','16','32','dynamic-held','dynamic-growing'):
            v=load(RAW/(opt+'-'+label+'-result.json'));values[opt,label]=v
            assert v['status']=='NATIVE_CHRONOLOGICAL_COMMON_REFERENCE_AND_ACTUAL_BIRTH_QUERIES_PASSED'
            assert v['runner_sha256']==sha(HERE/'run_science03_history_reference.py')
            assert sha(RAW/(opt+'-'+label+'-input.txt'))==v['input_sha256']
            assert v['total_native_work']<=20000 and v['partial_refusal']['work']==v['partial_refusal']['cap']+1
            assert all(v[k] for k in ('cache_perturbation_ignored','foreign_rule_and_drying_refused','direct_retry_exact'))
            p=v['provenance']
            if label.isdigit():
                assert sha(p['path'])==p['sha256'] and p['retained_python_work']<=20000
                assert sha(HERE/'science03_flat_active_history.py')==p['python_clock_sha256']
                assert len(v['answers'])==int(label)+2
            else:
                assert sha(p['old_geometry'])==p['old_sha256'] and sha(p['new_geometry'])==p['new_sha256']
                assert D(v['wrong_endpoint_wall_difference'])>D('1e-10')
            route=load(RAW/(opt+'-'+label+'-route.json'))
            assert route['returncode']==0 and 0<route['seconds']<20
            assert build_times[opt]+route['seconds']<20;routes.append((opt,route))
    for label in ('8','16','32','dynamic-held','dynamic-growing'):
        for key in ('answers','total_native_work','partial_refusal','wrong_endpoint_wall_difference'):
            assert values['O0',label][key]==values['O2',label][key]
    summary={label:{key:values['O2',label][key] for key in ('answers','maximum_absolute_reference_error',
        'total_native_work','partial_refusal','wrong_endpoint_wall_difference')} for label in ('8','16','32','dynamic-held','dynamic-growing')}
    q=dict(status='NATIVE_CHRONOLOGICAL_COMMON_REFERENCE_AND_BIRTH_QUERY_RECONSTRUCTION_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native_component=str(COMPONENT.relative_to(REPO)).replace('\\','/'),public_procedure='evaluate_history_reference',
        contract=['Common active T reconstructs from complete chronological raw theta/contact/actual-capacity frames; published endpoint T is a cache, never a past-time interpolation.',
            'Inherited wet support begins absorption at the active epoch. Physical wet age stays in owned patch records and is not reset by this reference query.',
            'Positive finite source nodes/weights remain exactly those of the selected source identity. Completed frames retain their source rule; partial frames rescale to the actual query time and nonlinear theta-at-birth.',
            'S0(theta_birth) is nonlinear; contribution integrates actual Gamma(s) over cohort root age, normalized by fixed matrix reference volume. Nominal domain wall populations remain distinct from hysteretic capacity ratios.',
            'Varying affine geometry pieces are shifted to cohort-age coordinates before native integration. No rounded absolute birth date is formed for their age bounds.',
            'When all shared capacities are constant, a direct positive source sum is mathematically equivalent and avoids redundant geometry quadrature. Positive contributions and error allowances use recursive pairwise sums.',
            'Return no reference on actual work exhaustion, unsupported history or insufficient analytical/roundoff allowance. All source and geometry queries share the same remaining budget.'],
        scope='Growing surviving wet support from a fixed cell bottom, one current absorption epoch per cell, affine theta/capacity/contact frames and constant configured soil/wall parameters during that epoch. Shrinking/drying/death or crossing activation/saturation events is explicitly refused here; those need their native event/closed-history owner. No arbitrary-geometry or complete-field claim.',
        original_retained_context='Existing qualified S3H00004 common-endpoint16step active histories, source orders8/16/32, directly read/hash-bound without rerunning the trajectory. Endpoint, last-frame midpoint and every last-frame source birth time are queried in native code; the retained Python source evaluator is an additional separate control.',
        dynamic_context='Two original native supported-capacity snapshots define the two-domain first-cell geometry change. Uniform inherited support and manufactured growing support/theta recipes independently exercise its Gamma history. These are reference-only fixtures, not a coupled hydraulic trajectory.',
        independent_reference='Separate real128 implementation of the same selected finite source rule; same binary real64 inputs promoted exactly. Constant geometry uses an independent direct source sum; variable geometry uses positive Gauss32/64 over root age with agreement below1e-27. No native proposed bounds or Simpson panel data are passed to it.',
        results=summary,O0_O2_all_reported_values_and_work_exact=True,
        uncertainty='Reported allowance combines the existing analytical affine-geometry remainder with exposed floating-point allowances. Observed real128 differences lie inside it on selected cases. This is not a formal IEEE/libm proof or a bound on continuous source quadrature/discretization error.',
        controls='Changing the endpoint cache by0.123 leaves every recalculated value unchanged. Foreign source identity and drying recipe refuse. Each context has a real late source-work refusal at cap+1 with no published reference; direct retry reproduces the original value.',
        wrong_endpoint_wall_control='Multiplying all historical root-age counters by final Gamma gives a different result in both dynamic cases; their differences are retained. The geometry-history integral cannot be replaced by this endpoint-wall shortcut.',
        source_work_cap=20000,maximum_native_query_batch_work=max(v['total_native_work'] for v in values.values()),
        route_cap_seconds=20,maximum_query_route_seconds=max(r['seconds'] for opt,r in routes),
        maximum_build_plus_query_route_seconds=max(build_times[opt]+r['seconds'] for opt,r in routes),
        work_definition='One source query per cohort/node; one geometry-frame query per visited affine piece plus actual native primitive work. Recipe/frame scans also count. Structural history readiness, arithmetic and pairwise summation are not source queries. Independent assessors have separate20000 caps and are never pooled into an admitted candidate budget.',
        runtime_default_behavior_changed=False,complete_coupled_native_provider_wired=False,production_codec_extended=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Use this native reconstruction when building actual candidate common T and per-point birth T for the material exchange provider. Preserve raw continuously born material recipes/source quadrature; do not homogenize them into uniform-age patches. Complete common same-state geometry/water/history construction, event ownership and source-work accounting before production persistence and original day65/66/full application gates.')
    output=RECORD/'SCIENCE03_HISTORY_REFERENCE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    for opt in ('O0','O2'):
        for kind,row in load(RAW/(opt+'-build.json'))['outputs'].items():
            add('native/'+opt+'/'+kind+'.exe',row['executable'])
            for path in row['source_sha256']:add('native-source/'+path,REPO/path)
    for name in ('run_science03_history_reference.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('source/science03_flat_active_history.py',HERE/'science03_flat_active_history.py')
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_MATERIAL_EXCHANGE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_HISTORY_REFERENCE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_HISTORY_REFERENCE_PRESERVATION.json';preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_history_reference_qualification']=output.name
    status['science03']['native_history_reference_preservation']=preservation.name
    status['stage']='NATIVE_CHRONOLOGICAL_NONLINEAR_REFERENCE_RECONSTRUCTION_QUALIFIED_FULL_CANDIDATE_PROVIDER_OPEN'
    status['current_hypothesis']='Native code now reconstructs actual nonlinear common reference and source-birth-time values from retained raw16step histories at source8/16/32, preserving the selected partial-frame rule; all reported values/work are exact O0/O2. Variable supported geometry also integrates Gamma history and agrees with independent real128 controls; endpoint-wall reweighting is demonstrably wrong. Actual late source refusals publish no reference and direct retries reproduce exactly. This is the growing-surviving current-epoch reference builder, not complete native event/coupled runtime or production persistence. Day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Explicit native chronological common-reference reconstruction with actual partial source rule and age-coordinate geometry integration; defaults unchanged.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_native_query_batch_work','maximum_build_plus_query_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
