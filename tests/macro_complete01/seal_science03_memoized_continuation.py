"""Preserve exact scalar memoization, refused control and qualified fourth step."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_memoized_continuation import RAW as WATER,PREVIOUS
from run_science03_memoized_flux_reference import RAW as FLUX
from run_science03_next_retention_gate import RAW as GATE
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    routes=[load(p) for root in (WATER,FLUX,GATE) for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    for label in ('second','third','fourth'):
        a,b=[load(WATER/(opt+'-'+label+'-result.json')) for opt in ('O0','O2')]
        assert a['status']==b['status']=='ACCEPTED' and a['final']==b['final'] and a['info']==b['info']
        if label!='fourth':assert a['complete_native_exact_to_uncached'] and b['complete_native_exact_to_uncached']
    q0,q2=[load(WATER/(opt+'-qualification.json')) for opt in ('O0','O2')]
    assert q0['retry_state']==q2['retry_state'] and q0['retry_info']==q2['retry_info']
    for r in (q0,q2):
        assert all(r[k] for k in ('refused_native_exact','direct_smaller_retry_exact','rejected_token_refused','proposal_cache_cleared','cold_own_fourth_exact'))
    gate0,gate2=[load(GATE/(opt+'-result.json')) for opt in ('O0','O2')]
    assert gate0['reason']==gate2['reason'] and gate0['work']==gate2['work']==20001
    assert gate0['native_unchanged'] and gate2['native_unchanged'] and gate0['trace']==gate2['trace']
    w=load(WATER/'O2-fourth-result.json');old=load(PREVIOUS/'O2-qualification.json')['third_state'];s=w['final'];independent=[]
    for n in (8,12):
        panels=[]
        for panel in (0,1):
            a,b=[load(FLUX/(f'{opt}-{n}-{panel}-result.json')) for opt in ('O0','O2')]
            assert a['values']==b['values'];panels.append(a)
        J=sum(p['values'][1] for p in panels);B=sum(p['values'][2] for p in panels)
        independent.append(dict(time_order=n,wall_order=4,exchange=J,boundary=B,
            difference_from_owner=[J-w['info']['integrated_exchange'],B-w['info']['integrated_boundary'],panels[0]['values'][3]-s['reference']],
            matrix_defect=s['matrix']-old['matrix']-B-J,macro_defect=s['macro']-old['macro']-.05*(s['time']-old['time'])+J,
            max_panel_work=max(p['values'][-1] for p in panels),time_event=panels[0]['values'][0]))
        assert max(abs(x) for x in independent[-1]['difference_from_owner'])<2e-14
        assert max(abs(independent[-1][k]) for k in ('matrix_defect','macro_defect'))<2e-14
    q=dict(status='SELECTED_FOURTH_OWN_CONTINUATION_QUALIFIED_WITH_EXACT_SCALAR_MEMOIZATION',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        contract='Each controller owns one immutable trial history. Exact binary64 scalar query keys reuse the identical common reference result, including future contributions. Scalar results do not replace interval enclosures. No cache crosses a trial/proposal, changes native identity or enters native payload. Uncached numerical operations and source law remain unchanged.',
        O0_O2_states_diagnostics_reference_exact=True,second_and_third_complete_native_exact_to_uncached=True,
        uncached_fourth_refusal=gate0,cached_fourth_time=s['time'],cached_fourth_head=s['head'],
        cached_fourth_work=w['info']['work_evaluations'],strict_subbudget_refusal=q0['refusal'],
        smaller_retry_direct_native_exact=True,rejected_token_refused=True,proposal_cache_cleared=True,
        cold_fourth_native_and_diagnostics_exact=True,independent_continuing_flux=independent,
        max_independent_difference=max(abs(x) for r in independent for x in r['difference_from_owner']),
        time8_to12_exchange_difference=abs(independent[1]['exchange']-independent[0]['exchange']),
        max_reference_panel_work=max(r['max_panel_work'] for r in independent),
        max_route_seconds=max(r['seconds'] for r in routes),work_cap=20000,route_cap=20,
        limitations=['Same selected static/growing unsaturated DRY context only; native retention seam remains closed.',
            'Finite exact memoization does not establish bounded runtime for arbitrary growing histories.',
            'Independent reference panels are separate bounded assessor routes, not one admitted proposal.',
            'No formal all-quadrature/IEEE proof, production integration or full-field admission.'],
        next='Bound the remaining completed-source history evaluation cost without changing or discarding nonlinear birth maps. Recenter derived source preparation at the current state with a uniform remainder and explicit past-query fallback, and independently check the whole finite source sum before the next own step. Retention/phase and time/grid/options gates remain open.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    assert max(q['cached_fourth_work'],q['max_reference_panel_work'])<=20000
    output=RECORD/'SCIENCE03_MEMOIZED_CONTINUATION_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for root in (WATER,FLUX,GATE):
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+root.name+'/'+p.relative_to(root).as_posix(),p)
    for opt in ('O0','O2'):
        root=Path(RES[opt]['path'])/'worker-science03-memoized-flux-reference'
        for p in sorted(root.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(root).as_posix(),p)
    names=('run_science03_next_retention_gate.py','science03_memoized_continuation.py',
        'run_science03_memoized_continuation.py','qualify_science03_memoized_continuation.py',
        'science03_memoized_flux_reference.f90','run_science03_memoized_flux_reference.py','seal_science03_memoized_continuation.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_CONTINUING_WATER_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_MEMOIZED_CONTINUATION_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_MEMOIZED_CONTINUATION_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['memoized_continuation_qualification']=output.name
    status['science03']['memoized_continuation_preservation']='SCIENCE03_MEMOIZED_CONTINUATION_PRESERVATION.json'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','cached_fourth_work','max_independent_difference','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
