"""Preserve first common-endpoint activation and independent source/flux checks."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from decimal import Decimal as D
from run_science03_endpoint_release import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    here=Path(__file__).parent;cases={};routes=[];max_error=D(0)
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-reference-build.json'))
        assert build['recipe']['returncode']==0 and sha(build['executable'])==build['executable_sha256']
        assert build['source_sha256']==sha(here/'science03_endpoint_release_reference.f90')
        for den in (1024,2048):
            v=load(RAW/(f'{opt}-{den}-result.json'));r=load(RAW/(f'{opt}-{den}-reference-result.json'));cases[opt,den]=v
            assert v['owner_unchanged'] and not v['native_commit_or_restart_claim']
            assert v['source_sha256']==sha(here/'run_science03_endpoint_release.py')
            assert v['kernel_sha256']==sha(here/'science03_endpoint_release.py')
            assert v['info']['work']==633 and abs(v['info']['flux']['residual'])<2e-15
            assert r['source_sha256']==sha(here/'run_science03_endpoint_release_reference.py')
            assert r['reference_source_sha256']==build['source_sha256']
            assert r['status']=='SELECTED_FIRST_ENDPOINT_ORIGINAL_MAX_NONLINEAR_CLOCK_AND_INVENTORY_REFERENCE_PASSED'
            assert r['exchange24_48_difference_cm'] in ('0E-48','0E-49')
            for row in r['results']:
                assert row['work']<=20000
                max_error=max(max_error,*[abs(D(row['errors'][k])) for k in ('matrix','macro','exchange','boundary')])
            for suffix in ('-route.json','-reference-route.json'):
                route=load(RAW/(f'{opt}-{den}'+suffix));assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
    for den in (1024,2048):
        for key in ('state','info'):assert cases['O0',den][key]==cases['O2',den][key]
    q=dict(status='SELECTED_FIRST_COMMON_ENDPOINT_MAX_LAW_AND_INDEPENDENT_INVENTORY_PASSED_CONTINUATION_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        host_contract='SCIENCE03_HOST_TEMPORAL_CONTRACT.json',
        temporal_change='Actual water uses dt*J_endpoint and dt*B_endpoint on both ledgers, with common current matrix theta and macro water. The max(Phi,Darcy) law, original selected material source quadrature and nonlinear first-activation T(f)=K*f**(alpha+1.5) remain explicit.',
        scientific_route='C; selected temporal candidate, no full production operator adoption',
        cases=[dict(denominator=den,state=cases['O2',den]['state'],work=cases['O2',den]['info']['work'],
            structural_root_proof=cases['O2',den]['info']['proof'],
            matrix_residual=cases['O2',den]['info']['matrix_residual'],macro_residual=cases['O2',den]['info']['macro_residual']) for den in (1024,2048)],
        O0_O2_native_hydraulic_provider_candidate_and_source_results_exact=True,
        independent_reference='Standalone Fortran real128 recomputes endpoint spatial max-law exchange with actual nonlinear birth clock, analytic inherited-contact excess and independently generated24/48point contact quadratures. The selected native hydraulic provider is used by the Python candidate; this is not yet a full Fortran hydraulic owner.',
        maximum_independent_water_or_flux_error_cm=str(max_error),route_cap_seconds=20,
        maximum_route_seconds=max(x['seconds'] for x in routes),proposal_work_cap=20000,maximum_proposal_work=633,
        temporal_head_barrier_passed=True,accepted_original_parent_native_unchanged=True,
        native_publication_or_restart_admitted=False,transactional_commit_qualified=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['Only first positive growing desaturation frame from the same selected closed parent; no full field geometry/forcing.',
            'First full and half proposals have different final times; they do not establish temporal convergence.',
            'Full nonlinear arbitrary-history continuation, source/time/grid convergence and actual native transaction/restart remain open.',
            'Frozen-real monotonicity and observed quadrature agreement are distinct from a full IEEE or quadrature-remainder proof.'],
        next='Extend the common-endpoint law to the same actual flat nonlinear source history, qualify2/4/8/16steps to the identical physical endpoint and source8/16/32as warranted, with independent exchange/inventory and unchanged limits. Only then compose typed native rollback/restart and the existing Richards provider; retain all geometry/topology/full-application admission gates.')
    output=RECORD/'SCIENCE03_ENDPOINT_RELEASE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    for name in ('science03_endpoint_release.py','run_science03_endpoint_release.py','science03_endpoint_release_reference.f90',
            'run_science03_endpoint_release_reference.py','audit_science03_host_temporal_contract.py',Path(__file__).name):add('source/'+name,here/name)
    add('records/'+output.name,output);add('records/SCIENCE03_HOST_TEMPORAL_CONTRACT.json',RECORD/'SCIENCE03_HOST_TEMPORAL_CONTRACT.json')
    for opt in ('O0','O2'):add('native/'+opt+'/reference.exe',Path(load(RAW/(opt+'-reference-build.json'))['executable']))
    prior=load(RECORD/'SCIENCE03_FLAT_EXCHANGE_REFERENCE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_ENDPOINT_RELEASE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_ENDPOINT_RELEASE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['endpoint_release_qualification']=output.name
    status['science03']['endpoint_release_preservation']='SCIENCE03_ENDPOINT_RELEASE_PRESERVATION.json'
    status['stage']='SELECTED_FIRST_COMMON_ENDPOINT_INDEPENDENTLY_ASSESSED_NONLINEAR_HISTORY_CONTINUATION_OPEN'
    status['current_hypothesis']='Selected first common-endpoint backward-Euler max-law proposals pass the continuous temporal barrier, unchanged root/water criteria and independent real128 nonlinear-source/exchange assessment. O0/O2exact;633proposalwork and no production publication. This temporal candidate aligns with the native Richards endstep balance and damps the exact frozen stiff limit, but full nonlinear time/source/grid, history continuation, native composition and field gates remain open. Original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_independent_water_or_flux_error_cm','maximum_proposal_work','maximum_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
