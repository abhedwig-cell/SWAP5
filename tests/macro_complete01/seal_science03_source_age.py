"""Preserve the qualified source rule, complete selected root and next kink gate."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_integrated_reference_candidate import AGE_RAW as CANDIDATES
from run_science03_integrated_flux_reference import SOURCE
from run_science03_source_age_queryset import RAW as QUERIES
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def run():
    qrows=[]
    for n in (16,32,64):
        a,b=[json.loads((QUERIES/(opt+'-'+str(n)+'-result.json')).read_text()) for opt in ('O0','O2')]
        assert a['rows']==b['rows'];qrows.append(a['rows'])
    errors=[max(abs(x[1]-y[1]) for x,y in zip(qrows[i],qrows[i+1])) for i in (0,1)]
    a,b=[json.loads((CANDIDATES/(opt+'-result.json')).read_text()) for opt in ('O0','O2')]
    for key in ('candidate','info','certificate','combined_work','real_equation_binding','reference_native_sha256'):
        assert a[key]==b[key],key
    native=[json.loads((CANDIDATES/(opt+'-native-result.json')).read_text()) for opt in ('O0','O2')]
    assert native[0]['independent_query_set']==native[1]['independent_query_set']
    assert all(r['cache_and_uncached_exact'] and r['cold_native_and_reference_exact'] and r['old_source_identity_refused'] for r in native)
    routes=[]
    for root in (SOURCE,QUERIES,CANDIDATES):
        routes.extend(json.loads(p.read_text()) for p in root.glob('*-route.json'))
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    q=dict(status='ANCHOR_AGE_SOURCE32_AND_SELECTED_INTEGRATED_ROOT_QUALIFIED_FLUX_KINK_GATE_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        implementation='tests/macro_complete01/science03_source_age_history.py',
        numerical_identity='Explicit old-source sqrt(age at immutable anchor) rule with32source points; future strip8point rule unchanged. New identity refuses old material-quadrature component payloads.',
        physical_equations_changed=False,production_changed=False,
        source_rationale='With u=sqrt(anchor-birth), dx=2u*birth_speed du. The theoretical age primitive sqrt(elapsed+u^2)-u has no material-coordinate square-root corner. Original birth theta/reference/geometry maps are retained.',
        source_query_count=73,source_orders=[16,32,64],observed_source16_to32_error=errors[0],observed_source32_to64_error=errors[1],
        source_accuracy_scope='All actual fixed-candidate query fractions only, observed quadrature comparisons; no continuum/time-uniform theorem or full trajectory claim.',
        o0_o2_state_native_source_and_certificate_exact=True,cold_component_native_exact=True,
        cache_and_uncached_source_exact=True,max_independent_real128_source_difference=max(r['max_fortran_difference'] for r in native),
        prepared_source_values=a['prepared_source_values'],
        preparation_policy='Derived cache is local to this proposal and keyed by full source identity and immutable anchor. All preparation and cache misses count; cold native reconstructs from complete sources without the cache. No external runtime/history oracle.',
        complete_selected_head_root_count='EXACTLY_ONE_ROOT',
        proof='Stock-width derivative negative makes admissible growing heads connected. Positive residual derivative over that entire physical intersection plus opposite signs at two valid interior heads proves existence and uniqueness. Upper theta follows the integrated-boundary stock bound; no native retention seam reached.',
        certificate_boxes=a['certificate']['boxes_used'],interval_box_cap=256,numerical_iteration_cap=64,
        own_root_bracket=True,old_end_rate_root_not_used=True,
        root_head=a['candidate']['head'],root_reference=a['candidate']['reference'],
        max_separate_stock_residual=max(abs(r['info'][k]) for r in (a,b) for k in ('matrix_residual','macro_residual')),
        max_numeric_to_real_equation_binding=max(r['real_equation_binding']['max_native_difference'] for r in (a,b)),
        max_combined_proposal_work=max(r['combined_work'] for r in (a,b)),work_cap=20000,
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        open_gate='Independent fixed-path8/16flux difference remains near3.60e-10 after source correction. Source reference accuracy is improved, but pointwise max kinks and the initial age transient still need controlled wall/time integration before physical trajectory admission.',
        no_accepted_water_step=True,no_complete_water_native_claim=True,
        next='Implement the selected old/new Phi-Darcy crossover and initial-time flux-event discriminator described in SCIENCE03_FLUX_KINK_CONTRACT.json. Resolve and independently bound wall/time integration error under unchanged budgets, then complete the transactional water/native owner and its rollback/retry/continuation qualification.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    assert errors[1]<5e-15 and q['max_combined_proposal_work']<=20000 and q['max_separate_stock_residual']<2e-14
    output=RECORD/'SCIENCE03_SOURCE_AGE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    contract=dict(status='SELECTED_FLUX_KINK_CONTRACT_DERIVED_NOT_IMPLEMENTED',
        context='Same actual own.5prefix and small static-growth path; source32 common reference. No new field/model-period selection.',
        need='A pointwise max must be integrated after its crossover is localized; raising unsplit Gaussian order alone has not established accuracy. Also retain the early-time old-wall Phi layer which coarse time nodes may miss.',
        old_material='On a prefix frame, B=(T1-T0)/(end-begin)>=0, A=thetaS-theta(t)+T(t)-T0-B*(t-begin). With age=t-birth, Sact=Smax*((A+B*age)/range)^alpha and Phi=Gamma*Sact/(2sqrt(age)). The sign of dPhi/dage is the sign of (2alpha-1)*B*age-A. Prove it negative over each selected frame; x decreases and Darcy increases with age, giving at most one crossover. If this premise fails, subdivide/prove or refuse; never generalize from sampled dominance.',
        new_material='For u=sqrt(t-birth), gap=d(t)+T(t)-T(t-u^2), d=thetaS-theta(t)>0. Phi=Gamma*Smax*(gap/range)^alpha/(2u), Darcy=E*(-h+birth_speed*u^2). If 0<=Tdot<=L and2alpha*age_max*L<d, Phi strictly decreases and Darcy increases with u. Prove endpoint signs and localize the unique crossing under64iterations; otherwise retain explicit refusal.',
        source_derivative_bound='Old-source32 Tdot is bounded at anchor by Gamma/(2F)*sum(source_weight*S0/sqrt(source_age)); these fixed age nodes are positive. For the new linear-theta/growing frame, a sufficient positive-derivative premise is1.5-alpha*DeltaTheta/d_end>0. An upper bound is1.5*Gamma/F*birth_speed*sqrt(age_max)*S0_old*sum(weight*v^2). Enclose coefficients outward; distinguish this frozen quadrature law from a continuum theorem.',
        wall_integrals='Use u=sqrt(age) on Phi pieces: the1/u factor cancels the Jacobian2u. Integrate the smooth remaining Gamma*Sact*birth_speed. Integrate Darcy pieces analytically in x: E*((z-h)*(xr-xl)-(xr^2-xl^2)/2). Shared crossover flux has no physical jump. Do not silently replace the pointwise max by a max of whole-wall totals.',
        initial_time_event='The youngest supplied old material is born exactly at the anchor. Its Phi dominates sufficiently close to the anchor even if every coarse time node shows Darcy. With tau=t-anchor and u=sqrt(tau), use g(u)=Gamma*Smax*((d(t)+T(t)-T_anchor)/range)^alpha/2-u*E(t)*(-h(t)). Prove/exclude its roots on the selected time interval; split outer integration at proved endpoint/crossover regime events. Check all frame endpoints, not just the youngest one.',
        time_integration='A sqrt(elapsed time) coordinate can regularize newborn/source age terms. Compare split wall/time8/16 controls and independent actual-native references; preserve theoretical birth history and close both water ledgers. Observed convergence is not a rigorous error bound.',
        ownership='One complete physical/reference state and one trial/commit only. Crossover/sample caches must be derived and identity-bound; native must contain complete sources and require no previous owner or extra runtime.',
        budget='Same20000actual source/material/native work per proposal,64numerical iterations,256interval boxes and20seconds per selected route. Refuse unresolved quadrature/crossovers instead of relaxing budgets or using uncounted oracles.',
        broader_required_work='Complete water transaction/native/refusal and continuation, changing capacity/held-open and dry/rewet/empty-overflow, physical options, multi-cell/perched-attached topology, field65/66/full481/cold/independent applications and canonical reconciliation remain required.',
        production_changed=False,canonical_admission=False,full_macro_goal_achieved=False)
    contract_path=RECORD/'SCIENCE03_FLUX_KINK_CONTRACT.json';contract_path.write_text(json.dumps(contract,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for label,root in (('source-rule',SOURCE),('queryset',QUERIES),('candidate',CANDIDATES)):
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+label+'/'+p.relative_to(root).as_posix(),p)
    for opt in ('O0','O2'):
        old_build=json.loads((SOURCE/(opt+'-build.json')).read_text())
        assert old_build['source_sha256']==sha(SOURCE/'source-r1-before-queryset.f90')
        assert json.loads((QUERIES/(opt+'-build.json')).read_text())['source_sha256']==sha(Path(__file__).with_name('science03_integrated_flux_reference.f90'))
        for folder_name in ('worker-science03-integrated-source-age-reference','worker-science03-source-age-queryset'):
            folder=Path(RES[opt]['path'])/folder_name
            for p in sorted(folder.rglob('*')):
                if p.is_file():add('build/'+opt+'/'+folder_name+'/'+p.relative_to(folder).as_posix(),p)
    for name in ('science03_source_age_history.py','science03_reference_history.py','science03_integrated_reference_candidate.py',
                 'science03_integrated_reference_certificate.py','science03_integrated_flux_reference.f90',
                 'run_science03_integrated_flux_reference.py','run_science03_source_age_queryset.py',
                 'run_science03_integrated_reference_candidate.py','run_science03_source_age_native.py','seal_science03_source_age.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output);add('records/'+contract_path.name,contract_path)
    priors=[]
    for stem in ('SCIENCE03_INTEGRATED_FLUX_REFERENCE','SCIENCE03_REFERENCE_HISTORY','SCIENCE03_INTEGRATED_REFERENCE_CANDIDATE'):
        receipt=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text())
        assert sha(RECORD/receipt['archive'])==receipt['sha256'];priors.append(receipt)
    archive=RECORD/'SCIENCE03_SOURCE_AGE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_SOURCE_AGE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text());status['stage']=q['status']
    status['science03']['source_age_qualification']=output.name;status['science03']['source_age_preservation']='SCIENCE03_SOURCE_AGE_PRESERVATION.json'
    status['science03']['flux_kink_contract']=contract_path.name;status['next_action']=q['next']
    status['current_hypothesis']='Anchor-age32source quadrature resolves the observed old-reference error on all73actual candidate query times, independently checked O0/O2/real128 and cold component native. Immutable source preparation and a connected-admissible-domain proof reduce the complete selected integrated-root proposal to15643work. Remaining wall/time pointwise-max kink error must be resolved before complete water-owner/native and broader physical/field/canonical gates. Original full day66 root UNKNOWN; science RouteC.'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','observed_source32_to64_error','max_combined_proposal_work','max_separate_stock_residual')}));print(json.dumps(receipt))


if __name__=='__main__':run()
