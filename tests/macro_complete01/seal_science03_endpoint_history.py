"""Preserve complete selected BE history, independent period and cold controls."""
from decimal import Decimal as D
import hashlib
import json
import math
from pathlib import Path
import subprocess
import zipfile
from run_science03_endpoint_history import RAW
from run_science03_flat_time_refinement import RAW as AVERAGED
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    here=Path(__file__).parent;cases=((1,8),(2,8),(4,8),(8,8),(16,8),(16,16),(16,32))
    results={};controls={};routes=[];maxwork=0;refwork=0;period_error=D(0);source_error=D(0)
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-reference-build.json'))
        assert build['recipe']['returncode']==0 and sha(build['executable'])==build['executable_sha256']
        assert build['source_sha256']==sha(here/'science03_endpoint_history_reference.f90')
        assert build['module_sha256']==sha(here/'science03_reference_gauss.f90')
        for n,ns in cases:
            prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
            v=load(RAW/(prefix+'-result.json'));results[opt,n,ns]=v
            assert v['status']=='SELECTED_ENDPOINT_HISTORY_TRAJECTORY_PASSED_PENDING_INDEPENDENT_QUALIFICATION'
            assert v['source_sha256']==sha(here/'run_science03_endpoint_history.py')
            assert v['kernel_sha256']==sha(here/'science03_endpoint_continuation.py')
            assert v['owner_sha256']==sha(here/'science03_endpoint_history.py')
            assert v['original_native_parent_unchanged'] and len(v['trace'])==n
            for k,row in enumerate(v['trace'],1):
                path=RAW/(prefix+f'-step{k}.bin');assert sha(path)==row['native_sha256']
                state=json.loads(path.read_bytes()[40:])['state'];assert len(state['epoch']['births'])==k
                assert state['epoch']['begin']==v['endpoint']['activation_time']==state['parent']['time']
                assert row['head']>=-.06953927745507811
                work=row['info']['work'];assert work<=20000;maxwork=max(maxwork,work)
                root=row['info']['root'];r=root['flux']['residual']
                assert max(map(abs,r if isinstance(r,list) else [r]))<2e-15
                assert max(abs(root['matrix_residual']),abs(root['macro_residual']))<2e-14
                assert float(root['proof']['residual_derivative_lower'])>0
            ref=load(RAW/(prefix+'-reference-result.json'))
            assert ref['status']=='INDEPENDENT_COMPLETE_ENDPOINT_HISTORY_PERIOD_EXCHANGE_AND_INVENTORY_PASSED'
            assert ref['source_sha256']==sha(here/'run_science03_endpoint_history_reference.py')
            assert ref['reference_source_sha256']==build['source_sha256']
            assert ref['maximum_assessment_work']<=20000;refwork=max(refwork,ref['maximum_assessment_work'])
            if n==2:assert ref['direct_actual_nonlinear_clock_crosschecks']==1
            errors=[abs(D(x)) for key in ('period_matrix_residual','period_macro_residual') for x in ref[key]]
            errors.append(abs(D(ref['period_boundary_ledger_difference'])));period_error=max(period_error,*errors)
            assert max(errors)<D('2e-14')
            source_error=max(source_error,*[abs(D(x['source_counter_difference'])) for x in ref['records']])
            for suffix in ('-route.json','-reference-route.json'):
                route=load(RAW/(prefix+suffix));assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
        for mode in ('transactions','native','cold8','cold32','legacy','reference'):
            v=load(RAW/(opt+'-'+mode+'-control.json'));controls[opt,mode]=v['details']
            assert v['status']=='SELECTED_ENDPOINT_HISTORY_CONTROL_PASSED'
            assert v['source_sha256']==sha(here/'run_science03_endpoint_history_controls.py')
            assert v['owner_sha256']==sha(here/'science03_endpoint_history.py')
            route=load(RAW/(opt+'-'+mode+'-control-route.json'));assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
    for mode in ('transactions','native','cold8','cold32','legacy','reference'):assert controls['O0',mode]==controls['O2',mode]
    assert len(controls['O2','native']['negative_controls'])==18
    assert controls['O2','transactions']['real_budget_refusal']['work']==1001
    assert controls['O2','transactions']['real_budget_refusal']['rate_queries']>0
    for n,ns in cases:
        a,b=(results[opt,n,ns] for opt in ('O0','O2'))
        assert a['endpoint']==b['endpoint'] and a['trace']==b['trace']
        prefix=f'-{n}'+(f'-source{ns}' if ns!=8 else '')
        for k in range(1,n+1):assert (RAW/('O0'+prefix+f'-step{k}.bin')).read_bytes()==(RAW/('O2'+prefix+f'-step{k}.bin')).read_bytes()
        refs=[load(RAW/(opt+prefix+'-reference-result.json')) for opt in ('O0','O2')]
        for key in ('records','period_matrix_residual','period_macro_residual','period_exchange'):assert refs[0][key]==refs[1][key]
    ends={n:results['O2',n,8]['endpoint'] for n in (1,2,4,8,16)}
    differences=[abs(ends[b]['matrix']-ends[a]['matrix']) for a,b in ((1,2),(2,4),(4,8),(8,16))]
    assert all(a>b>0 for a,b in zip(differences,differences[1:]))
    orders=[math.log2(a/b) for a,b in zip(differences,differences[1:])]
    sources={ns:results['O2',16,ns]['endpoint'] for ns in (8,16,32)}
    for key in ('time','head','theta','matrix','macro','boundary','inflow','exchange','activation_time'):
        assert len({s[key] for s in sources.values()})==1
    cd=[abs(sources[a]['active_reference']-sources[b]['active_reference']) for a,b in ((8,16),(16,32))]
    assert cd[0]>cd[1]>0
    avf={n:load(AVERAGED/(f'O2-{n}-result.json'))['endpoint'] for n in (8,16)}
    be_limit=2*ends[16]['matrix']-ends[8]['matrix'];avf_limit=(4*avf[16]['matrix']-avf[8]['matrix'])/3
    contract=dict(
        water='M_end-M_old=dt*(B_end+J_end), W_end-W_old=dt*(R-J_end), common h_end/theta_end/W_end; one J on both signed ledgers.',
        history='One unchanged activation, immutable physical/closed parent, chronological raw material frames; T and every past birth reference reconstruct by the original positive nonlinear source rule. Endpoint residuals use bounds on that actual clock, not a replacement physical interpolation.',
        root='On positive deficitbox[d_old/2,d_old+dt*Q/F], source partial-clock and endpoint-Phi monotonicity hold; only E(d) supplies a negative exchange derivative. A full flux upper bound excludes0..d_old/2. F-dt*max|Eprime|*fullDarcyGeometry>0 proves the frozen-real root derivative bound.',
        contact='Every old patch has endpoint age>=dt; its whole-Darcy status is proved using d/T upper and E/H lower bounds over the complete admitted root box. Only new young material can have a Phi excess. Actual source derivative bounds enclose T_end-T_birth between Llower*age and Lupper*age; a strict transformed-age derivative proves one cut. The entire residual enclosure must meet the unchanged2e-15cm criterion.',
        independent='Fortran real128 independently reconstructs all raw sources and their actual derivative bounds. Positive excess support is bounded by amax=(A*(d+Tend)^alpha/(2*E*H))^2<dt. New Phi lies between A*d^alpha/(2sqrt(age)) and A*(d+Lmax*amax)^alpha/(2sqrt(age)); the analytic infinite-age excess P^2/D encloses the finite actual endpoint rate. Older material is wholly Darcy. A direct nonlinear raw-clock cut/quadrature on the2step context lies strictly inside those independent bounds.',
        scope='Selected positive growing static1cm process only. Original geometry/topology/saturated laws, full IEEE/quadrature proof and complete field operator are not inherited from these bounds.')
    q=dict(status='SELECTED_COMMON_ENDPOINT_HISTORY_TIME_SOURCE_CONTRACTION_INDEPENDENT_PERIOD_AND_COLD_CONTINUATION_PASSED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),native_format='S3H00004',
        explicit_contract=contract,cases=[dict(steps=n,source_nodes=ns,endpoint=results['O2',n,ns]['endpoint']) for n,ns in cases],
        time_matrix_successive_differences_cm=differences,observed_time_orders=orders,
        source_counter_successive_differences_cm=cd,observed_source_order=math.log2(cd[0]/cd[1]),
        source_refinement_endpoint_water_and_head_bit_exact=True,O0_O2_water_clock_reference_and_all_native_bytes_exact=True,
        maximum_proposal_work=maxwork,proposal_work_cap=20000,maximum_independent_reference_work=refwork,
        route_cap_seconds=20,maximum_route_seconds=max(x['seconds'] for x in routes),
        maximum_independent_complete_period_error_cm=str(period_error),maximum_raw_source_counter_error_cm=str(source_error),
        independent_period_criterion_cm='2e-14',root_enclosure_criterion_cm='2e-15',
        cross_temporal_comparison=dict(BE_first_order_Richardson_matrix=be_limit,averaged_path_second_order_Richardson_matrix=avf_limit,
            difference_cm=be_limit-avf_limit,scope='Observed consistency of extrapolations at finite resolution, not an absolute continuous ODE error certificate.'),
        controls={mode:controls['O2',mode] for mode in ('transactions','native','cold8','cold32','legacy','reference')},
        O0_O2_scope='Candidate/history/native encoding remains Python with qualified isolated native hydraulic providers; independent actual source/flux reference is Fortran real128 O0/O2. Not a complete Fortran hydraulic/native owner or productionS5MAC006 qualification.',
        physical_law_changed=False,clock_reset_or_birth_reference_interpolated=False,flux_reduction=False,
        root_water_or_budget_criteria_relaxed=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['One explicit selected boundary event and static1cm process, no original field geometry/forcing.',
            'Observed first-order contraction and independent inventories do not establish full continuous-trajectory absolute accuracy or physical matrix-grid convergence.',
            'Whole-old-Darcy/growing/positive-deficit certificates are required; other regimes refuse and are not silently approximated.',
            'Real budget refusal uses explicit cap1000in the same active context; no genuine default20000physical refusal is claimed for this candidate.',
            'Complete dynamic geometry/contact, nonlocal GWL storage-floor physics, bounded long history, native Fortran host, canonical/day65/66/full applications remain open.'],
        next='Use this qualified temporal/history primitive without further selected solver sweeps. Resolve the remaining original dynamic-geometry/contact and nonlocal GWL minimum-storage physical contracts in existing native contexts, select the complete conservative operator, then compose it in the existing Fortran Richards/provider/native architecture and retain all full-application gates.')
    output=RECORD/'SCIENCE03_ENDPOINT_HISTORY_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    for name in ('science03_endpoint_continuation.py','science03_endpoint_history.py','science03_flat_active_history.py',
            'science03_endpoint_history_reference.f90','science03_reference_gauss.f90','run_science03_endpoint_history.py',
            'run_science03_endpoint_history_reference.py','run_science03_endpoint_history_controls.py',Path(__file__).name):add('source/'+name,here/name)
    for opt in ('O0','O2'):add('native/'+opt+'/reference.exe',Path(load(RAW/(opt+'-reference-build.json'))['executable']))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_ENDPOINT_RELEASE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_ENDPOINT_HISTORY_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_ENDPOINT_HISTORY_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['endpoint_history_qualification']=output.name
    status['science03']['endpoint_history_preservation']='SCIENCE03_ENDPOINT_HISTORY_PRESERVATION.json'
    status['stage']='SELECTED_COMMON_ENDPOINT_HISTORY_QUALIFIED_FULL_GEOMETRY_STORAGE_OPERATOR_OPEN'
    status['current_hypothesis']='Selected original-law common-endpoint history now passes1/2/4/8/16time and8/16/32source contraction, independent real128 whole-period inventories, genuine active-source budget rejection, exact transactional retry and fresh-process remaining4/8water steps. Typed versioned history remains a Python prototype; native Fortran host and complete geometry/topology/floor physics are not qualified. No production change. Original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','observed_time_orders','maximum_proposal_work','maximum_route_seconds','maximum_independent_complete_period_error_cm')}));print(json.dumps(receipt))


if __name__=='__main__':run()
