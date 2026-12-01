"""Preserve the rejected seventh numerical candidate and time-seam diagnosis."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_piecewise_water import RAW as FAILED
from run_science03_centered_sources import RAW as SOURCES
from run_science03_centered_water import RAW as WATER
from run_science03_centered_flux_reference import RAW as UNSPLIT
from run_science03_constitutive_time_reference import RAW as SPLIT
from run_science03_piecewise_tight_values import RAW as PRIMITIVES
from audit_science03_piecewise_proposal import RAW as AUDIT
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    roots=(FAILED,SOURCES,WATER,UNSPLIT,SPLIT,PRIMITIVES,AUDIT)
    routes=[load(p) for root in roots for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r.get('seconds',0)<20 for r in routes)
    for opt in ('O0','O2'):
        reg=load(AUDIT/(opt+'-regression.json'))
        assert reg['old_complete_fifth_native_exact']
        assert reg['current_preparation_source_sha256']==sha(Path(__file__).with_name('science03_prepared_history.py'))
        assert reg['current_kink_source_sha256']==sha(Path(__file__).with_name('science03_flux_kink_control.py'))
        source=load(SOURCES/(opt+'-result.json'));assert source['all_direct80digit_values_enclosed'] and source['work']<=20000
        assert source['kernel_sha256']==sha(Path(__file__).with_name('science03_centered_sources.py'))
        fail=load(FAILED/(opt+'-result.json'));assert fail['work']==20001 and fail['unchanged_native']
        trial=load(AUDIT/(opt+'-fixed-trial.json'));assert not trial['accepted'] and trial['host_native_unchanged'] and trial['work']<=20000
    w0,w=[load(WATER/(opt+'-result.json')) for opt in ('O0','O2')]
    assert w0['final']==w['final'] and w0['info']==w['info'] and w['status']=='SEVENTH_OWN_STEP_ACCEPTED'
    assert w['info']['work_evaluations']<=20000
    references=[]
    for family,root,panels,orders in (('unsplit',UNSPLIT,(0,1),(8,10)),('constitutive_split',SPLIT,(0,1,2,3),(8,10))):
        for n in orders:
            rows=[]
            for panel in panels:
                a,b=[load(root/(f'{opt}-{n}-{panel}-result.json')) for opt in ('O0','O2')]
                assert a['values']==b['values'] and a['values'][-1]<=20000;rows.append(a)
            J=sum(r['values'][1] for r in rows);B=sum(r['values'][2] for r in rows)
            references.append(dict(family=family,time_order=n,wall_order=4,exchange=J,boundary=B,
                exchange_difference_from_candidate=J-w['info']['integrated_exchange'],boundary_difference_from_candidate=B-w['info']['integrated_boundary'],
                max_panel_work=max(r['values'][-1] for r in rows)))
    fine=[load(SPLIT/(f'{opt}-12-2-result.json')) for opt in ('O0','O2')]
    assert fine[0]['values']==fine[1]['values'] and fine[0]['values'][-1]<=20000
    ten=load(SPLIT/'O2-10-2-result.json')['values'];fine_change=abs(fine[0]['values'][1]-ten[1])
    source=load(SOURCES/'O2-result.json');truth=references[-1]
    matrix_defect=w['info']['matrix_residual']-truth['exchange_difference_from_candidate']-truth['boundary_difference_from_candidate']
    macro_defect=w['info']['macro_residual']+truth['exchange_difference_from_candidate']
    assert max(abs(matrix_defect),abs(macro_defect))>2e-14
    q=dict(status='SEVENTH_NUMERICAL_CANDIDATE_REJECTED_BY_CONSTITUTIVE_TIME_QUADRATURE',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        physical_law='The selected wall operator is max(Phi,Darcy). Young wall uses Phi where it exceeds Darcy; the remaining wall uses Darcy. Do not substitute min. Whole-wall Darcy plus nonnegative absorption excess is an equivalent decomposition.',
        prototype_context='Same original layer1 hydraulic/Parlange data in the selected process geometry.05andF.95; not an original day66field state.',
        retained_work_refusal=load(FAILED/'O2-result.json'),preseam_fifth_complete_native_regression_exact=True,
        interval_primitive_tightening='Monotone endpoint evaluation removes repeated-variable dependency in rational retention/inverse values. Positive simplified derivatives retained;88points/24boxes repeat with O0/O2exact.',
        weighted_source_time_proof='For r in[0,1],q=1-v^2 and.5<=alpha<=1, f(r)=(1-q*r)^(alpha-1)*(1.5-(1.5+alpha)*q*r) decreases, since fprime=-q*alpha*(1-q*r)^(alpha-2)*(2.5-(1.5+alpha)*q*r)<=0. The positive weighted sum at r=1 bounds the complete finite current-source time derivative; requiring every individual bracket positive was unnecessarily strong.',
        old_support_proof='Uniform Phi upper bound and Darcy lower bound on each completed old frame; only the youngest active frame needs nonlinear birth-reference shape. Current clock derivative uses completed sources at the current time; T_B derivative is bounded on its actual youngest prior birth interval.',
        source_preparation=source['preparation'],source_direct80digit_queries=source['queries'],source_all_values_enclosed=True,
        source_direct80digit_max_difference=source['max_direct80digit_rounded_difference'],source_real128_max_difference=source['real128_max_difference'],
        numerical_native='S3W00005',numerical_candidate_time=w['final']['time'],numerical_candidate_head=w['final']['head'],
        numerical_candidate_work=w['info']['work_evaluations'],numerical_candidate_trace=w['info']['root_trace'],
        numerical_candidate_matrix_residual=w['info']['matrix_residual'],numerical_candidate_macro_residual=w['info']['macro_residual'],
        O0_O2_numerical_candidate_and_references_exact=True,independent_references=references,
        split_panel2_time10_to12_exchange_difference=fine_change,
        split_time8_to10_exchange_difference=abs(references[3]['exchange']-references[2]['exchange']),
        independent_split_matrix_defect=matrix_defect,independent_split_macro_defect=macro_defect,
        independent_split_external_defect=-truth['boundary_difference_from_candidate'],
        accepted_for_further_own_trajectory=False,scientifically_qualified=False,
        finding='Numerical stock closure with the same unsplit quadrature is insufficient. Both retention and K transitions occur inside the time step. Independent split integration is stable and demonstrates a flux discrepancy and a boundary-ledger discrepancy above admission tolerances. The old numerical candidate must not become a qualified checkpoint.',
        reference_scope='Every panel is a separate20k/20second fixed-endpoint assessor route. Neither their work nor the separately budgeted rejected-trial assessor is pooled into an admitted proposal.',
        next='Implement constitutive time cuts in both the boundary/stock ledger and exchange integration. Use the equivalent whole-wall Darcy plus absorption-excess decomposition so cheap native Darcy quadrature and more expensive source-history excess quadrature can be controlled separately. Qualify centered finite-source preparation with a sufficient derived remainder, then the same original seventh attempt with independent split-time reference, real rejection/retry and own native restart. Do not raise caps, loosen tolerances, publish the rejected candidate or launch field periods.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    output=RECORD/'SCIENCE03_CONSTITUTIVE_TIME_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for root in roots:
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+root.name+'/'+p.relative_to(root).as_posix(),p)
    for opt in ('O0','O2'):
        for name in ('centered-flux-reference','constitutive-time-reference'):
            root=Path(RES[opt]['path'])/('worker-science03-'+name)
            for p in sorted(root.rglob('*')):
                if p.is_file():add('build/'+opt+'/'+name+'/'+p.relative_to(root).as_posix(),p)
    names=('science03_flux_kink_control.py','science03_prepared_history.py','science03_piecewise_hydraulics.py',
        'science03_piecewise_water.py','run_science03_piecewise_water.py','run_science03_piecewise_tight_values.py',
        'audit_science03_piecewise_proposal.py','science03_centered_sources.py','run_science03_centered_sources.py',
        'run_science03_centered_water.py','science03_centered_flux_reference.f90','run_science03_centered_flux_reference.py',
        'science03_constitutive_time_reference.f90','run_science03_constitutive_time_reference.py','seal_science03_constitutive_time.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_PIECEWISE_HYDRAULICS_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_CONSTITUTIVE_TIME_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_CONSTITUTIVE_TIME_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['constitutive_time_diagnosis']=output.name
    status['science03']['constitutive_time_preservation']='SCIENCE03_CONSTITUTIVE_TIME_PRESERVATION.json'
    status['stage']='SEVENTH_NUMERICAL_CANDIDATE_REJECTED_BY_CONSTITUTIVE_TIME_QUADRATURE'
    status['current_hypothesis']='Fifth own step remains independently qualified; sixth remains a forward probe. Piecewise constitutive/source bounds permit a numerical seventh root within18862work, but independent time-seam refinement rejects its flux and boundary ledger. No seventh scientific/native/trajectory admission. Correct constitutive temporal integration before further solver/trajectory work. Full original day66 root UNKNOWN; science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','numerical_candidate_work','independent_split_matrix_defect','split_time8_to10_exchange_difference')}));print(json.dumps(receipt))


if __name__=='__main__':run()
