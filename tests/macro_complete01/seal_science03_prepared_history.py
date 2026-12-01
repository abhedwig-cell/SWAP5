"""Preserve fifth-step preparation and the next native retention contract."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_prepared_history import RAW as WATER,PREVIOUS
from run_science03_prepared_flux_reference import RAW as FLUX
from run_science03_recentered_sources import RAW as SOURCES
from run_science03_prepared_retention_gate import RAW as NEXT
from assess_science03_prepared_retention import RAW as RETENTION,ORIGINAL,MANUAL
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    routes=[load(p) for root in (WATER,FLUX,SOURCES,NEXT,RETENTION) for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    w0,w=[load(WATER/(opt+'-result.json')) for opt in ('O0','O2')]
    assert w0['final']==w['final'] and w0['info']==w['info'] and w['status']=='FIFTH_OWN_STEP_ACCEPTED'
    for opt in ('O0','O2'):
        q=load(WATER/(opt+'-qualification.json'));source=load(SOURCES/(opt+'-result.json'))
        assert all(q[k] for k in ('refused_native_exact','direct_smaller_retry_exact','rejected_token_refused','proposal_cache_cleared','cold_own_fifth_exact'))
        assert source['all_direct80digit_values_enclosed'] and source['work']<=20000 and source['real128_max_difference']<2e-15
    s=w['final'];old=load(PREVIOUS/'O2-fourth-result.json')['final'];independent=[]
    for n in (8,12):
        panels=[]
        for panel in (0,1):
            a,b=[load(FLUX/(f'{opt}-{n}-{panel}-result.json')) for opt in ('O0','O2')]
            assert a['values']==b['values'];panels.append(a)
        J=sum(p['values'][1] for p in panels);B=sum(p['values'][2] for p in panels)
        independent.append(dict(time_order=n,wall_order=4,exchange=J,boundary=B,
            differences_from_owner=[J-w['info']['integrated_exchange'],B-w['info']['integrated_boundary'],panels[0]['values'][3]-s['reference']],
            matrix_defect=s['matrix']-old['matrix']-B-J,macro_defect=s['macro']-old['macro']-.05*(s['time']-old['time'])+J,
            max_panel_work=max(p['values'][-1] for p in panels)))
        assert max(abs(x) for x in independent[-1]['differences_from_owner'])<2e-14
        assert max(abs(independent[-1][k]) for k in ('matrix_defect','macro_defect'))<2e-14
    r0,r=[load(RETENTION/(opt+'-result.json')) for opt in ('O0','O2')]
    assert r0['native_rows']==r['native_rows'] and r0['native_one_sided_theta_jump']==r['native_one_sided_theta_jump']
    n0,n=[load(NEXT/(opt+'-result.json')) for opt in ('O0','O2')]
    assert n0['final']==n['final'] and n0['info']==n['info'] and n['status']=='ACCEPTED'
    retention=dict(status='NEXT_NATIVE_RETENTION_SEAM_CLOSED_PENDING_STABLE_EQUIVALENT_FIT',
        original_source_sha256=r['original_source_sha256'],manual_text_sha256=r['manual_text_sha256'],
        manual='Report2780 section2.2.2 explicitly requires continuity of retention and differential moisture capacity near saturation. It describes a cubic spline; actual selected4.3.1source instead uses a rational extension, so the exact source form is recorded rather than silently calling it a cubic.',
        actual='DRY normalized MvG below1.05*h_entry; rational theta=theta_s+ab*h/(1+a*h) above that seam for h<0; K retains modified MvG until h_entry then caps atKsat. These are constitutive seams, not the physical saturated-contact epoch at h=0.',
        intended_fit='At h0=1.05*h_entry, d=theta_DRY(h0)-theta_s and C=theta_DRY_prime(h0): a=(d-C*h0)/(C*h0^2), ab=d^2/(C*h0^2). This preserves theta and C algebraically. Rational inverse h=(theta-theta_s)/(ab-a*(theta-theta_s)); known branch endpoints need a clamp to avoid crossing on rounding.',
        demonstrated_numerical_defect='Original b numerator expands the squared deficit as t105^2-2*t105*theta_s+theta_s^2. Loss of significant digits perturbs ab; the actualO0/O2 native curve has a small downward jump, so exact global monotonicity/continuity cannot simply be inherited across this seam.',
        native_one_sided_theta_jump=r['native_one_sided_theta_jump'],frozen_coefficient_theta_jump=r['frozen_coefficient_theta_jump'],
        stable_equivalent_a=r['stable_equivalent_a'],stable_equivalent_ab=r['stable_equivalent_ab'],
        next_selected_state_time=n['final']['time'],next_selected_state_head=n['final']['head'],
        selected_following_end=r['selected_next_end'],closed_gate=r['closed_gate'],gate_state_unchanged=True,
        scope='No claim that this tiny constitutive fitting defect causes the original day66 failure. No production/source-provider change or cross-seam water admission.',
        next='Qualify the algebraically equivalent factored deficit square in an isolated original-provider copy, O0/O2, keeping the pristine native bytes as negative control. Check fitted theta/C seams, constitutive inverse and untouched branches before deriving the piecewise full-flux/cut proof. Do not widen residual/mass/native tolerances or reuse phase proofs from another source law.')
    cp=RECORD/'SCIENCE03_PREPARED_RETENTION_CONTRACT.json';cp.write_text(json.dumps(retention,indent=2)+'\n')
    source=load(SOURCES/'O2-result.json');qualification=load(WATER/'O2-qualification.json')
    q=dict(status='SELECTED_FIFTH_PREPARED_HISTORY_WATER_NATIVE_RETRY_QUALIFIED',source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native='S3W00003',explicit_codec_migration_physical_and_history_exact=True,foreign_codecs_refused_both_directions=True,
        preparation='Represent all completed sources at the current time using the same fixed material nodes. Twelve binomial moments for age>=8*maximum_elapsed, other points explicit; uniform13thterm remainder. Base enclosure includes both the real finite sum and published clock. Past queries fall back to the full retained nonlinear birth history; new trial sources remain separate. No original anchor, material map or epoch is reset.',
        source_preparation=source['preparation'],source_direct80digit_queries=source['queries'],source_all_values_enclosed=True,
        source_direct80digit_max_rounded_difference=source['max_direct80digit_rounded_difference'],source_real128_max_difference=source['real128_max_difference'],
        O0_O2_water_state_and_diagnostics_exact=True,fifth_time=s['time'],fifth_head=s['head'],fifth_work=w['info']['work_evaluations'],
        real_refusal=qualification['refusal'],refusal_state_exact=True,direct_smaller_retry_exact=True,
        cold_fifth_state_native_and_diagnostics_exact=True,rejected_token_refused=True,proposal_cache_cleared=True,
        independent_flux=independent,max_independent_difference=max(abs(x) for p in independent for x in p['differences_from_owner']),
        time8_to12_exchange_difference=abs(independent[1]['exchange']-independent[0]['exchange']),
        max_reference_panel_work=max(p['max_panel_work'] for p in independent),
        sixth_probe=dict(time=n['final']['time'],head=n['final']['head'],work=n['info']['work_evaluations'],O0_O2_exact=True,
            scope='Short own-forward numerical probe only; not independently flux/native-retry qualified like the fifth step.'),
        retention_contract=cp.name,max_route_seconds=max(r['seconds'] for r in routes),work_cap=20000,route_cap=20,
        limitations=['Same selected static/growing DRY process geometry only, not original Andelst/day66 geometry.',
            'Source preparation bounds the represented finite material sum, not its continuum quadrature error or arbitrary history cost.',
            'Reference panels are separate bounded assessor routes; no combined-budget water proposal claim.',
            'No formal all-quadrature/IEEE proof, cross-retention/phase or time/grid/options/full-field/canonical admission.'],
        next=retention['next'],production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    assert max(q['fifth_work'],q['max_reference_panel_work'],q['sixth_probe']['work'])<=20000
    output=RECORD/'SCIENCE03_PREPARED_HISTORY_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for root in (WATER,FLUX,SOURCES,NEXT,RETENTION):
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+root.name+'/'+p.relative_to(root).as_posix(),p)
    for opt in ('O0','O2'):
        root=Path(RES[opt]['path'])/'worker-science03-prepared-flux-reference'
        for p in sorted(root.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(root).as_posix(),p)
    names=('science03_recentered_sources.py','run_science03_recentered_sources.py','science03_prepared_history.py',
        'run_science03_prepared_history.py','qualify_science03_prepared_history.py','science03_prepared_flux_reference.f90',
        'run_science03_prepared_flux_reference.py','run_science03_prepared_retention_gate.py','assess_science03_prepared_retention.py','seal_science03_prepared_history.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    add('original/MOD_MvG_functions.f90',ORIGINAL)
    for p in (output,cp):add('records/'+p.name,p)
    prior=load(RECORD/'SCIENCE03_MEMOIZED_CONTINUATION_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_PREPARED_HISTORY_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_PREPARED_HISTORY_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['prepared_history_qualification']=output.name
    status['science03']['prepared_history_preservation']='SCIENCE03_PREPARED_HISTORY_PRESERVATION.json'
    status['science03']['prepared_retention_contract']=cp.name
    status['stage']='SELECTED_FIFTH_PREPARED_HISTORY_NATIVE_RETRY_QUALIFIED_RETENTION_SEAM_CLOSED'
    status['current_hypothesis']='Selected static/growing source-history water owner has five real accepted steps; fifth independently flux/native/retry qualified and sixth own-forward numerical probe accepted. Full old nonlinear birth maps remain native; derived source preparation reduces work within unchanged caps. Next retention seam has a demonstrated tiny native fitting cancellation defect; no cross-seam/phase admission. Original full day66 root UNKNOWN; science RouteC and no production/full-period/canonical admission.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','fifth_work','max_independent_difference','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
