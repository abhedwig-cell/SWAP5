"""Preserve selected phase native bytes, refusals and independent references."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_closed_fill_phase import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    modes=('fill-direct','fill-reject','saturated','cold','reference');routes=[]
    results={opt:{m:load(RAW/(opt+'-'+m+'-result.json')) for m in modes} for opt in ('O0','O2')}
    for opt in results:
        for mode in modes:
            route=load(RAW/(opt+'-'+mode+'-route.json'));assert route['returncode']==0 and 0<route['seconds']<20
            routes.append(route)
        d=results[opt]['fill-direct']['details'];r=results[opt]['fill-reject']['details'];s=results[opt]['saturated']['details'];c=results[opt]['cold']['details']
        assert d['work']==19823<=20000 and d['accepted_host_unchanged_before_commit'] and d['repeated_commit_rejected']
        assert max(map(abs,d['info']['residual_cm']))<2e-15
        assert r['rollback_native_exact'] and r['native_sha256']==d['native_sha256']
        assert r['real_budget_refusal']['work']==19401 and r['real_budget_refusal']['stage']=='COMPLETE_CONTINUOUS_FLUX'
        assert r['real_budget_refusal']['progress']['completed_queries']==95 and r['real_budget_refusal']['progress']['started_queries']==96
        assert s['real_budget_refusal']['work']==181 and s['real_budget_refusal']['stage']=='SATURATED_ROOT'
        assert s['real_budget_refusal']['progress']['root_evaluations']==40
        assert s['rollback_native_exact'] and s['direct_smaller_retry_exact'] and s['foreign_and_altered_commit_rejected']
        for info in (s['info'],s['second_info']):
            assert info['work']<=20000 and max(abs(info['matrix_residual']),abs(info['macro_residual']))<2e-14
            assert info['closed_epoch_unchanged'] and info['exchange']<0<info['boundary'] and info['residual_derivative_lower']>0
        assert c['fresh_process_both_followups_native_exact'] and c['closed_epoch_unchanged'] and c['physical_wet_frames']==2
        assert len(c['negative_native_controls'])==15
        ref=results[opt]['reference'];assert ref['status']=='SELECTED_CLOSED_CLOCK_AND_SATURATED_REFERENCE_PASSED' and ref['work']==1200
        assert ref['source_visits']==128
        for row in ref['own_refinement']:assert row['closed_epoch_unchanged'] and max(row['work'])<=20000
        build=load(RAW/(opt+'-reference-build.json'))
        assert build['source_sha256']==sha(Path(__file__).with_name('science03_closed_phase_reference.f90'))
        assert sha(build['executable'])==build['executable_sha256']
    for mode in modes:
        key='details' if mode!='reference' else 'stdout'
        assert results['O0'][mode][key]==results['O2'][mode][key]
    for suffix in ('fill-direct','fill-reject','saturated-first','saturated-second'):
        assert (RAW/('O0-'+suffix+'.bin')).read_bytes()==(RAW/('O2-'+suffix+'.bin')).read_bytes()
    first=results['O2']['fill-direct']['details'];sat=results['O2']['saturated']['details'];reference=results['O2']['reference']
    q=dict(status='SELECTED_INTEGRATED_FILL_CLOSED_EPOCH_NATIVE_AND_SATURATED_CONTINUATION_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_native_sha256=results['O2']['fill-direct']['source_native_sha256'],
        selected_context='Same original layer1 hydraulic/Parlange parameters in selected static1cm,C=.05process. This is not the original full-profile field geometry.',
        O0_O2_native_provider_and_all_state_bytes_exact=True,fill_work=first['work'],work_cap=20000,route_cap_seconds=20,
        max_route_seconds=max(r['seconds'] for r in routes),fill_residual_cm=first['info']['residual_cm'],
        fill_arrival_head_cm=first['info']['arrival_head'],saturated_right_head_cm=first['info']['saturated_right_head'],
        closed_reference=first['info']['closed_reference'],physical_birth_frames_at_fill=first['info']['physical_births_retained'],
        native_time_duration=first['info']['native_duration'],fill_native_sha256=first['native_sha256'],
        closure='True theta_s endpoint retained, no theta nudge. Binary64 native end time is admitted only after transport of the actual integrated excess to that duration. Original physical birth maps and common nonlinear theoretical recipes are retained in a typed closed absorption epoch; active counter0and no active activation are explicit. Algebraic saturated pressure owns the right limit; stocks stay continuous.',
        saturated_law='M=F*theta_s; h=(g*bh+E*z^2/2)/(g+E*z); J=E*(z^2/2-h*z),B=g*(bh-h); B+J=0. Conservative AVF of the same law along the declared linear macro-stock path; independent24point pressure/Darcy quadrature verifies signed exchange. No unsaturated Phi is extended into saturation.',
        saturated_followups=[sat['info'],sat['second_info']],
        true_fill_refusal=results['O2']['fill-reject']['details']['real_budget_refusal'],
        true_saturated_refusal=sat['real_budget_refusal'],rollback_native_exact=True,
        direct_smaller_saturated_retry_exact=True,fill_retry_against_direct_same_fill_exact=True,
        fresh_process_cold_restart_both_followups_exact=True,
        negative_native_controls=results['O2']['cold']['details']['negative_native_controls'],
        proposal_controls='Only an unaltered HMAC-bound proposal for the exact accepted base and local sequence may commit once. Foreign, changed, repeated and consumed proposals are refused. Native records carry no transient capability.',
        independent_closed_counter_difference=reference['closed_counter_difference'],independent_reference_work=reference['work'],
        independent_closed_source_visits=reference['source_visits'],
        saturated_native_real128_AVF_errors_cm=reference['avf_errors_from_continuous_cm'],
        saturated_native_real128_error_ratios=reference['error_ratios'],
        independent_continuous_time_checks=reference['exact_travel_quadrature_errors_days'],
        saturated_own_step_refinement=reference['own_refinement'],
        native_reference_scope='Standalone real128 Fortran O0/O2 computes the closed counter from raw original material/source nodes, continuous saturated endpoint from an analytic rational travel integral, independently checks time with native16/32Gauss, then independently computes AVF1/2/4/8. Prototype proposal/codec/transaction code remains Python; O0/O2 providers are isolated stable-fit native hydraulics, not a full native app integration.',
        earlier_controls_preserved='initial-controls.zip retains first successful variant and its source/native/results before adding strict missing-field rejection and detailed refusal-stage instrumentation. Physics, root and state bytes remained unchanged.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['Selected same-state integrated process qualification; underlying complete flux quadrature/error and IEEE/libm limits remain as documented by prior whole-root records.',
            'Only one closed absorption epoch and positive growing saturated support. Desaturation/new activation, overflow, topology/options, arbitrary physical geometry and bounded long-history cost remain open.',
            'Saturated second-order AVF time control is not full unsaturated/common-source timestep or spatial/source-resolution qualification.',
            'No original day66/root, full481, final coldstart, independent field application, production architecture or canonical admission.'],
        next='Implement and independently qualify physical release/new absorption activation with inherited wet material and a fresh zero active reference, using the current integrated max law. Preserve same-state water/transaction/native budgets. Then complete full source/time/grid/geometry/options/native architecture and canonical/original full applications.')
    output=RECORD/'SCIENCE03_CLOSED_FILL_PHASE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('science03_closed_fill_phase.py','run_science03_closed_fill_phase.py','science03_closed_phase_reference.f90',
            'run_science03_closed_phase_reference.py','science03_reference_gauss.f90','seal_science03_closed_fill_phase.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for opt in ('O0','O2'):add('native/'+opt+'/reference.exe',Path(load(RAW/(opt+'-reference-build.json'))['executable']))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_FILL_INVENTORY_REFERENCE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_CLOSED_FILL_PHASE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_CLOSED_FILL_PHASE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['closed_fill_phase_qualification']=output.name
    status['science03']['closed_fill_phase_preservation']='SCIENCE03_CLOSED_FILL_PHASE_PRESERVATION.json'
    status['stage']='SELECTED_CLOSED_FILL_NATIVE_AND_SATURATED_CONTINUATION_PASSED_DESATURATION_OPEN'
    status['current_hypothesis']='Selected integrated own fill now closes the absorption epoch without losing physical wet-birth history. Typed native phase state, signed saturated followups, actual late budget refusals, exact rollback/retry and fresh-process two-step continuation pass O0/O2. Fill19823work, all routes<20s. Independent raw-source closed counter and saturated real128 time refinement pass. Original day66 UNKNOWN, science RouteC; production/full field not admitted.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','fill_work','max_route_seconds','saturated_right_head_cm','independent_closed_counter_difference','saturated_native_real128_error_ratios')}))
    print(json.dumps(receipt))


if __name__=='__main__':run()
