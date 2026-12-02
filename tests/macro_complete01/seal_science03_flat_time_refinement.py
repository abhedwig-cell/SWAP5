"""Seal selected time/source refinement, direct clock oracle and native controls.

This does not qualify the complete integrated exchange of the new multi-frame
trajectories against an independent solver or admit a field application.
"""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import zipfile
from run_science03_flat_time_refinement import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    cases=((2,8),(4,8),(8,8),(16,8),(16,16),(16,32))
    routes=[];results={};max_work=0;max_clock_error=0.;counter_work=0
    here=Path(__file__).parent
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-source-reference-build.json'))
        assert build['recipe']['returncode']==0
        assert sha(build['executable'])==build['executable_sha256']
        assert build['source_sha256']==sha(here/'science03_flat_source_reference.f90')
        for n,ns in cases:
            prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
            result=load(RAW/(prefix+'-result.json'));results[opt,n,ns]=result
            assert result['status']=='FLAT_ORIGINAL_LAW_TIME_TRAJECTORY_PASSED_PENDING_INDEPENDENT_QUALIFICATION'
            assert result['owner_sha256']==sha(here/'science03_flat_active_history.py')
            assert result['kernel_sha256']==sha(here/'science03_general_active_continuation.py')
            assert result['source_sha256']==sha(here/'run_science03_flat_time_refinement.py')
            assert result['host_initial_native_unchanged'] and len(result['trace'])==n
            for step,row in enumerate(result['trace'],1):
                path=RAW/(prefix+f'-step{step}.bin');assert sha(path)==row['native_sha256']
                state=json.loads(path.read_bytes()[40:])['state']
                assert len(state['epoch']['births'])==step
                assert state['epoch']['begin']==result['endpoint']['activation_time']
                assert state['parent']['time']==state['epoch']['begin']
                assert row['work']<=20000;max_work=max(max_work,row['work'])
                root=row['info']['root']
                assert max(abs(root['matrix_residual']),abs(root['macro_residual']))<2e-14
                if step>1:
                    assert max(map(abs,root['flux']['residual_cm']))<2e-15
                    assert float(root['proof']['residual_derivative_lower'])>0
                assert row['head']>=-.06953927745507811
            reference=load(RAW/(prefix+'-source-reference-result.json'))
            assert reference['status']=='DIRECT_REAL128_COMPLETE_RAW_ACTIVE_BIRTH_HISTORY_REFERENCE_PASSED'
            assert reference['source_native_sha256']==sha(RAW/(prefix+f'-step{n}.bin'))
            assert reference['source_sha256']==sha(here/'run_science03_flat_source_reference.py')
            assert reference['query_count']==1+4*n and reference['work']<=20000
            max_clock_error=max(max_clock_error,float(reference['max_reference_difference']))
            counter_work=max(counter_work,reference['work'])
            for suffix in ('-route.json','-source-reference-route.json'):
                r=load(RAW/(prefix+suffix));assert r['returncode']==0 and 0<r['seconds']<20;routes.append(r)
    controls={}
    for opt in ('O0','O2'):
        for mode in ('temporal','transactions','native','cold8','cold32'):
            value=load(RAW/(opt+'-'+mode+'-control.json'));controls[opt,mode]=value['details']
            assert value['status']=='FLAT_HISTORY_CONTROL_PASSED'
            assert value['source_sha256']==sha(here/'run_science03_flat_history_controls.py')
            assert value['owner_sha256']==sha(here/'science03_flat_active_history.py')
            r=load(RAW/(opt+'-'+mode+'-control-route.json'))
            assert r['returncode']==0 and 0<r['seconds']<20;routes.append(r)
    for mode in ('temporal','transactions','native','cold8','cold32'):
        assert controls['O0',mode]==controls['O2',mode]
    for n,ns in cases:
        a,b=(results[opt,n,ns] for opt in ('O0','O2'))
        assert a['endpoint']==b['endpoint'] and a['trace']==b['trace']
        prefix=f'-{n}'+(f'-source{ns}' if ns!=8 else '')
        for step in range(1,n+1):
            assert (RAW/('O0'+prefix+f'-step{step}.bin')).read_bytes()==(RAW/('O2'+prefix+f'-step{step}.bin')).read_bytes()
    ends={n:results['O2',n,8]['endpoint'] for n in (2,4,8,16)}
    differences=[abs(ends[b]['matrix']-ends[a]['matrix']) for a,b in ((2,4),(4,8),(8,16))]
    assert differences[0]>differences[1]>differences[2]>0
    orders=[math.log2(a/b) for a,b in zip(differences,differences[1:])]
    source_ends={ns:results['O2',16,ns]['endpoint'] for ns in (8,16,32)}
    for key in ('time','head','theta','matrix','macro','boundary','inflow','exchange','activation_time'):
        assert len({e[key] for e in source_ends.values()})==1
    cd=[abs(source_ends[a]['active_reference']-source_ends[b]['active_reference']) for a,b in ((8,16),(16,32))]
    assert cd[0]>cd[1]>0
    assert controls['O2','temporal']['rollback_native_exact'] and controls['O2','temporal']['direct_smaller_retry_exact']
    assert controls['O2','transactions']['real_refusal']['work']==2001
    assert len(controls['O2','native']['negative_controls'])==16
    q=dict(status='SELECTED_TIME_AND_SOURCE_CONTRACTION_RAW_HISTORY_REFERENCE_AND_COLD_CONTINUATION_PASSED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native_format='S3H00003',cases=[dict(steps=n,source_nodes=ns,endpoint=results['O2',n,ns]['endpoint'],
            maximum_proposal_work=max(row['work'] for row in results['O2',n,ns]['trace'])) for n,ns in cases],
        time_matrix_successive_differences_cm=differences,observed_time_orders=orders,
        source_counter_successive_differences_cm=cd,observed_source_order=math.log2(cd[0]/cd[1]),
        source_refinement_endpoint_water_and_head_bit_exact=True,O0_O2_water_clock_and_all_native_bytes_exact=True,
        independent_reference='Standalone Fortran real128 recomputes all raw source sums at every quarter-frame query and endpoint, without supplied counters, derivative bounds, interpolation or proposed clocks. This is a source-history reference, not a complete independent multi-frame flux/period oracle.',
        independent_source_maximum_difference_cm=max_clock_error,independent_source_maximum_work=counter_work,
        source_history='One immutable physical/closed parent, one absorption activation, chronological growing material frames; past nonlinear birth clocks reconstruct from the original positive source law. Only the current derived counter is stored. Active source quadrature is explicitly bound in native identity, separately from the closed parent source identity.',
        controls={mode:controls['O2',mode] for mode in ('temporal','transactions','native','cold8','cold32')},
        maximum_proposal_work=max_work,proposal_work_cap=20000,route_cap_seconds=20,
        maximum_route_seconds=max(r['seconds'] for r in routes),
        preserved_negative_diagnostics=['initial-exact-end-age-domain.zip','before-derived-proof-time-band.zip',
            'before-redundant-prefix-counter-removal.zip','before-active-source-resolution-binding.zip'],
        physical_law_changed=False,clock_reset=False,flux_reduction=False,root_or_water_criteria_relaxed=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['Selected static1cm process and explicit boundary forcing event, not original field geometry/forcing.',
            'Observed endpoint contraction is not absolute continuous ODE accuracy or a formal all-quadrature/IEEE proof.',
            'Independent complete integrated exchange/inventory assessment of the new multi-frame trajectories remains open.',
            'Physical matrix-grid convergence, general geometry/options, native Fortran host, canonical/day65/66/full applications remain open.'],
        next='Independently assess the complete integrated exchange and water inventories of the accepted refined history with bounded actual source work. Then resolve physical spatial/temporal integration and native host/field admission, preserving the original full migration objective.')
    output=RECORD/'SCIENCE03_FLAT_TIME_REFINEMENT_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    for name in ('science03_flat_active_history.py','science03_general_active_continuation.py',
            'science03_temporal_invariant.py','run_science03_flat_time_refinement.py',
            'science03_flat_source_reference.f90','run_science03_flat_source_reference.py',
            'run_science03_flat_history_controls.py',Path(__file__).name):add('source/'+name,here/name)
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-source-reference-build.json'));add('native/'+opt+'/reference.exe',Path(build['executable']))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_TEMPORAL_INVARIANT_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_FLAT_TIME_REFINEMENT_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_FLAT_TIME_REFINEMENT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['flat_time_refinement_qualification']=output.name
    status['science03']['flat_time_refinement_preservation']='SCIENCE03_FLAT_TIME_REFINEMENT_PRESERVATION.json'
    status['stage']='SELECTED_FLAT_HISTORY_TIME_SOURCE_CONTRACTION_PASSED_FULL_INDEPENDENT_EXCHANGE_OPEN'
    status['current_hypothesis']='Selected original-law time refinement2/4/8/16 and source8/16/32 contract; last observed matrix time order approaches2. Direct real128 raw source-history reconstruction and exact O0/O2 cold remaining4/8water steps pass. The incompatible large path still genuinely refuses with exact rollback/smaller retry. This does not qualify full independent multi-frame exchange, physical matrix-grid convergence or field admission. Original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','observed_time_orders','observed_source_order','maximum_proposal_work','maximum_route_seconds','independent_source_maximum_difference_cm')}))
    print(json.dumps(receipt))


if __name__=='__main__':run()
