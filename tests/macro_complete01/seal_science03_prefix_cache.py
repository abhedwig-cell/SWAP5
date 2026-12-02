"""Preserve bounded prefix reuse, including fully metered basis construction."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_prefix_cache import RAW,HERE,PREVIOUS,load
from run_science03 import REPO,RECORD,sha


def run():
    values={};routes=[];build_seconds={}
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-build.json'));build_seconds[opt]=0
        for row in build['outputs'].values():
            assert sha(row['executable'])==row['executable_sha256']
            build_seconds[opt]+=row['recipe']['seconds']
            for path,digest in row['source_sha256'].items():assert sha(REPO/path)==digest
        for ns in (8,16,32):
            v=load(RAW/(opt+f'-source{ns}-result.json'));values[opt,ns]=v
            assert v['status']=='CONTROLLED_NATIVE_PREFIX_REUSE_AND_UNCERTAINTY_AWARE_CANDIDATE_FLUX_PASSED'
            assert v['runner_sha256']==sha(HERE/'run_science03_prefix_cache.py')
            assert sha(RAW/(opt+f'-source{ns}-input.txt'))==v['input_sha256']
            assert sha(RAW/(opt+f'-source{ns}-queries.txt'))==v['query_sha256']
            assert sha(PREVIOUS/(opt+f'-source{ns}-result.json'))==v['prior_result_sha256']
            assert sha(PREVIOUS/(opt+f'-source{ns}-input.txt'))==v['prior_input_sha256']
            assert v['total_cached_proposal_work']==v['prefix_build_work']+v['cached_flux_work']<v['uncached_work']<=20000
            assert v['inverse_build_work']<=20000 and v['independent_joint_source_work']<=20000
            assert all(v[k] for k in ('late_build_and_flux_refusals_exact','late_evaluation_refusal_exact',
                'direct_retry_exact','foreign_revision_horizon_node_epoch_and_rule_refused','owned_input_states_exact',
                'inverse_cache_refused_as_reference_cache','below_roundoff_target_refused_without_cache'))
            route=load(RAW/(opt+f'-source{ns}-route.json'))
            assert route['returncode']==0 and 0<route['seconds']<20
            assert build_seconds[opt]+route['seconds']<20;routes.append((opt,route))
    for ns in (8,16,32):
        for key in ('values','answers','prefix_build_work','cached_flux_work','total_cached_proposal_work','degree',
                'recent_sources','inverse_degree','inverse_recent_sources','inverse_build_work'):
            assert values['O0',ns][key]==values['O2',ns][key]
    summary={str(ns):{key:values['O2',ns][key] for key in ('values','uncached_work','prefix_build_work','cached_flux_work',
        'total_cached_proposal_work','degree','recent_sources','inverse_degree','inverse_build_work','independent_joint_source_work')}
        for ns in (8,16,32)}
    audit=dict(status='PROVISIONAL_UNDERCOUNTED_CACHE_RUNS_NOT_ADMITTED',
        earlier_reported_source32_work=4257,
        reason='The provisional counter charged source visits but omitted the individual expansion coefficients and aggregated basis coefficients. Its eager constructor also generated all64degrees even when only4were needed. These provisional figures are superseded, not qualification evidence.',
        corrected_algorithm='Adaptive generation stops at the first adequate degree. Every source visit, every generated individual coefficient including the next tail coefficient, every aggregated coefficient, and every evaluated polynomial term is now charged. No cap or acceptance tolerance changed.',
        current_source32_total_work=values['O2',32]['total_cached_proposal_work'],
        provenance_limit='This is the compact counter-correction record; it does not claim that overwritten exploratory executable/source bytes were preserved. All accepted final source, executable, raw query and report bytes are preserved in the final archive.')
    audit_path=RECORD/'SCIENCE03_PREFIX_CACHE_COUNTER_CORRECTION.json';audit_path.write_text(json.dumps(audit,indent=2)+'\n')
    q=dict(status='CONTROLLED_NATIVE_PREFIX_REUSE_WITH_FULL_BASIS_WORK_AND_UNCERTAINTY_GATE_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native_components=['src/process/macropore/mod_macropore_material_age_cache.f90',
            'src/process/macropore/mod_macropore_history_prefix_cache.f90'],
        integrated_component='src/process/macropore/mod_macropore_growing_history_exchange.f90',
        cache_equation='F_p(t)=sum_i w_i*(a_i+t-t0)^p, p=+1/2 or-1/2, positive immutable source weights/ages.',
        uniform_remainder_contract=['Keep sources with age_at_begin < horizon/2 individually and evaluate them directly.',
            'For each older source use m=a+horizon/2, r=(horizon/2)/m<=1/2 and z=(t-t0-horizon/2)/(horizon/2). Aggregate w*m^p*binom(p,k)*r^k.',
            'For every t in the declared horizon, the frozen-real tail after degreeM is bounded by sum_i w_i*m_i^p*abs(binom(p,M+1))*r_i^(M+1)/(1-r_i). Subsequent absolute term ratios are <=r_i.',
            'Adapt degree up to64, stopping only when remainder plus exposed arithmetic allowance meets the requested tolerance. Unresolvable roundoff, exhausted work or invalid context publishes no cache.',
            'Positive/same-sign per-degree and exact-source sums use recursive pairwise summation; exact endpoint sums are retained. The bound is analytical frozen-real plus explicit floating allowances, not a formal IEEE/libm certificate.'],
        identity='Opaque private cache state binds physics/source-rule identity, column lineage, target proposal revision, node, absorption activation epoch, half-power and fixed time horizon. In these fixtures the source-order IDs are distinct; actual raw source node/weight/input bytes are hash-bound. Full runtime must provide its real immutable identities.',
        physical_composition='The prefix adapter extracts the actual accepted finite source cohorts. In the fixed shared-geometry branch, the +1/2 model represents their common-reference contribution; -1/2 with half weights represents its derivative. Variable shared geometry refuses this adapter: multiplying old counters by final Gamma is not introduced.',
        growing_flux_integration='Optional prefix reuse supplies only the old contribution to birth T. The current partial frame keeps its original nonlinear finite source quadrature and is evaluated directly. Current T still reconstructs directly and checks the published cache. Accepted raw/material history is unchanged; scratch is not physical memory compression.',
        error_propagation='A uniform reference error E (prefix remainder/arithmetic plus direct partial/current allowances) is propagated through the young-contact positive-part integral. For d>E, rate error <=front_speed*sqrt(dt)*[A*alpha*(d-E)^(alpha-1)*E+4e-20]; otherwise the branch refuses. The cut allowance is included; flux quadrature error is a separate qualification issue.',
        unchanged_acceptance='The selected candidate passes abs(matrix_residual)+dt*rate_error<=2e-15cm and the analogous macro gate; separate inventories therefore also pass2e-14cm. This strengthens the test with uncertainty and does not relax the existing criteria.',
        contexts='Same retained16step source8/16/32 current/previous native candidates as the prior growing-flux qualification. Uncached results reproduce exactly. Source extraction and all generated basis coefficients are included in each cached candidate budget.',
        independent_reference='For27 actual-query/end/midpoint times, separate real128 direct sums reconstruct both accepted-prefix reference and inverse-root derivative from original raw sources; all values lie within reported intervals. A joint source query returns the two moments of the same cohort. The previous independent full nonlinear flux qualification remains the uncached reference.',
        O0_O2_all_reported_values_intervals_and_work_exact=True,results=summary,
        values_order=['uncached_rate','cached_rate','rate_error_bound','matrix_residual','macro_residual',
            'prefix_remainder','prefix_roundoff','inverse_remainder','inverse_roundoff'],
        source_work_cap=20000,maximum_cached_proposal_work=max(v['total_cached_proposal_work'] for v in values.values()),
        maximum_inverse_build_work=max(v['inverse_build_work'] for v in values.values()),
        maximum_independent_source_work=max(v['independent_joint_source_work'] for v in values.values()),
        work_definition='Prefix validation/scans, source extraction, source visits, individual series coefficients including the tail coefficient, aggregated coefficients, evaluated polynomial terms, recent exact kernels, current source points and flux queries are all charged. Each native cached candidate passes only the remaining20000 budget from construction into flux. Ordinary arithmetic and allocation are not separate source/basis queries.',
        verification_budget='Uncached replay, inverse-kernel controls, negative proposals and independent real128 verification are separate bounded validation calls. Their work is not pooled into or hidden inside the admitted cached candidate count.',
        counter_correction=audit_path.name,
        negative_controls=['Late actual constructor and cached-flux cap+1 refusals; no cache/rate publication, owned input states bitwise unchanged',
            'Late kernel-evaluation cap+1 refusal and exact direct retry',
            'Impossible1e-40 precision target refuses without a cache',
            'Foreign revision, query horizon, node, activation epoch and source-rule identity refuse',
            'Inverse-root model is refused as a reference-prefix model before any birth query'],
        route_cap_seconds=20,maximum_route_seconds=max(r['seconds'] for opt,r in routes),
        maximum_build_plus_route_seconds=max(build_seconds[opt]+r['seconds'] for opt,r in routes),
        scope_limit='One-cell retained contexts, growing surviving contact and constant shared geometry. This is native candidate validation with bounded scratch reuse, not a new host Newton solve/commit, genuine hydraulic smaller-step retry, production codec or full native restart. Multi-node history indexing, phase/geometry ownership, aggregate host work and all original field/application gates remain open.',
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',
        whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        next='Use the bounded accepted-prefix reuse in a genuine native coupled proposal, with one shared counter across every solver evaluation and acceptance gate. Build/validate actual candidate geometry, stocks and current history together; handle inactive/closed phases and multi-node indexing without repeated global scans. Then qualify real rejection/rollback/retry, production persistence, canonical composition and original day65/66/full applications.')
    output=RECORD/'SCIENCE03_PREFIX_CACHE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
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
    for name in ('run_science03_prefix_cache.py','run_science03_growing_exchange.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output);add('records/'+audit_path.name,audit_path)
    prior=load(RECORD/'SCIENCE03_GROWING_EXCHANGE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_PREFIX_CACHE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_PREFIX_CACHE_PRESERVATION.json';preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_prefix_cache_qualification']=output.name
    status['science03']['native_prefix_cache_preservation']=preservation.name
    status['stage']='CONTROLLED_NATIVE_PREFIX_REUSE_QUALIFIED_TRUE_HOST_PROPOSAL_AND_MULTINODE_PHASE_OWNERSHIP_OPEN'
    status['current_hypothesis']='Native opaque prefix reuse now reduces source32 fresh candidate work from17442to7022 including every generated basis coefficient. Original raw source law/history stays intact, young sources remain exact and uniform cache uncertainty is propagated into unchanged residual/inventory gates. O0/O2 and independent real128 interval checks pass. Provisional4257count omitted basis construction and is explicitly not admitted. True host solve/commit, multi-node/phase/geometry handling, production restart and original application gates remain open; day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Opaque finite-horizon age-kernel scratch cache and optional uncertainty-propagating prefix reuse; default runtime unchanged.')
    status['MACRO_NUMERICAL_QUALIFICATION']='PARTIAL_NATIVE_PROCESS_HISTORY_FLUX_AND_BOUNDED_REUSE; FULL_HOST_AND_APPLICATION_GATES_OPEN'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_cached_proposal_work','maximum_inverse_build_work','maximum_independent_source_work','maximum_build_plus_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
