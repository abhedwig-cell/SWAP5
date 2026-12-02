"""Preserve first active epoch native memory and actual rollback/retry controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_active_release_native import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    modes=('direct-1024','direct-2048','reject','cold');routes=[]
    data={opt:{m:load(RAW/(opt+'-'+m+'-result.json')) for m in modes} for opt in ('O0','O2')}
    for opt in data:
        for mode in modes:
            value=data[opt][mode];r=load(RAW/(opt+'-'+mode+'-route.json'))
            assert r['returncode']==0 and 0<r['seconds']<20;routes.append(r)
            assert value['status']=='SELECTED_FIRST_ACTIVE_NATIVE_CONTROL_PASSED'
            assert value['kernel_sha256']==sha(Path(__file__).with_name('science03_active_release_native.py'))
        for mode in modes[:3]:
            d=data[opt][mode]['details'];assert d['info']['work']==10322<=20000
            assert d['info']['selected_active_native_state'] and d['proposal_atomicity_and_consumption_pass']
        reject=data[opt]['reject']['details'];failure=reject['real_active_refusal']
        assert failure['work']==1501 and failure['rate_queries']==47 and failure['age_root_queries']==987
        assert failure['active_progress']['active_counter']>0
        assert reject['rollback_native_exact'] and reject['direct_smaller_retry_exact']
        cold=data[opt]['cold']['details']
        assert cold['roundtrip_native_exact'] and cold['fresh_process_complete_memory_exact'] and cold['physical_parent_exact']
        assert len(cold['negative_native_controls'])==16 and cold['unqualified_continuation_refused_without_reset']
        assert (RAW/(opt+'-reject.bin')).read_bytes()==(RAW/(opt+'-direct-2048.bin')).read_bytes()
    for mode in modes:assert data['O0'][mode]['details']==data['O2'][mode]['details']
    for mode in modes[:3]:assert (RAW/('O0-'+mode+'.bin')).read_bytes()==(RAW/('O2-'+mode+'.bin')).read_bytes()
    assert load(RAW/'O0-memory.json')==load(RAW/'O2-memory.json')
    q=dict(status='SELECTED_FIRST_ACTIVE_EPOCH_NATIVE_AND_REJECTION_RETRY_QUALIFIED_WATER_CONTINUATION_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        O0_O2_native_provider_and_all_active_bytes_exact=True,native_format='S3A00001',
        source_native_sha256=data['O2']['direct-2048']['source_native_sha256'],
        first_active_native_sha256=data['O2']['direct-2048']['details']['native_sha256'],
        work_per_accepted_proposal=10322,work_cap=20000,route_cap_seconds=20,max_route_seconds=max(r['seconds'] for r in routes),
        ownership='One typed first active absorption epoch binds exact activation time and theta_s, inherited physical wet level, actual new-birth geometry and the published nonlinear finite8node source counter. The complete saturated parent, original physical wet-birth history and closed absorption history remain immutable. Inherited physical wet age is retained separately from activation age; inherited S0_activation=0,Tbirth_active=0. New births use actual nonlinear Tbirth=K*b^p.',
        same_state='Published counter is reconstructed bit-for-bit from actual represented theta and native birth width. Pressure/native retention, separate current and cumulative matrix/macro/forcing inventories are checked. Full exchange/root independent controls are inherited only from SCIENCE03_RELEASE_FLUX_QUALIFICATION.json on these exact candidate values.',
        true_active_refusal=data['O2']['reject']['details']['real_active_refusal'],
        rollback_native_exact=True,direct_smaller_retry_exact=True,
        capability_controls='Accepted host changes only on a single-use HMAC-bound proposal for the exact accepted base and local sequence. Foreign, changed, repeated and consumed proposals are refused.',
        fresh_process_native_roundtrip_and_memory_exact=True,
        cold_memory=load(RAW/'O2-memory.json'),negative_native_controls=data['O2']['cold']['details']['negative_native_controls'],
        active_water_continuation_qualified=False,
        initial_negative_control='The first cold test attempted to change a physical birth begin to0, which was already its true value. This no-op was accepted as an unchanged valid checkpoint, so the control failed. The initial source/results are retained in initial-noop-negative-control.zip. The corrected test changes bytes to1e-4and explicitly verifies every forged record differs; all16negative controls then refuse. No physical/kernel change was needed.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['Selected same1cmprocess and explicit boundary forcing jump; no original full-profile/day66 result.',
            'Only the first active epoch endpoint and complete native memory reconstructability are qualified. No accepted active water followup or full cold-start trajectory is claimed.',
            'The owner explicitly refuses active continuation rather than silently resetting the activation. Implement and qualify that continuation next.',
            'Prototype state/codec/transaction code is Python with isolated native hydraulic providers; full native Fortran host architecture integration remains.',
            'Underlying numerical quadrature/IEEE and full time/source/grid/topology/options/general geometry limits remain.'],
        next='Implement integrated active continuation from this exact own checkpoint, retaining physical birth profiles, existing activation and nonlinear common reference. Establish bounded root/contact/clock guards, independently verify complete exchange and inventories, then qualify actual followup and own cold restart without reactivation. Full migration gates remain.')
    output=RECORD/'SCIENCE03_ACTIVE_RELEASE_NATIVE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        content=path.read_bytes();digest=hashlib.sha256(content).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(content)));blobs[member]=content
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('science03_active_release_native.py','run_science03_active_release_native.py','seal_science03_active_release_native.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_RELEASE_FLUX_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_ACTIVE_RELEASE_NATIVE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,content in blobs.items():z.writestr(member,content)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            content=z.read(row['member']);assert len(content)==row['bytes'] and hashlib.sha256(content).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_ACTIVE_RELEASE_NATIVE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['active_release_native_qualification']=output.name
    status['science03']['active_release_native_preservation']='SCIENCE03_ACTIVE_RELEASE_NATIVE_PRESERVATION.json'
    status['stage']='SELECTED_FIRST_ACTIVE_EPOCH_NATIVE_AND_RETRY_PASSED_ACTIVE_WATER_CONTINUATION_OPEN'
    status['current_hypothesis']='First integrated drainage now has a typed active native endpoint with immutable physical wet/closed-source parent history. Active source counter reconstructs exactly, real active refusal rolls back byte-exact and smaller retry matches direct; new process restores complete memory identically. Accepted active water continuation remains unqualified and is explicitly refused without resetting activation. Original day66 UNKNOWN, science RouteC; full migration remains open.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','work_per_accepted_proposal','max_route_seconds','fresh_process_native_roundtrip_and_memory_exact')}));print(json.dumps(receipt))


if __name__=='__main__':run()
