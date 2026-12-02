"""Preserve a genuine bounded native pooled-material solve and owned continuation."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_pooled_material import RAW,HERE,load
from run_science03 import REPO,RECORD,COMPILER,sha


def run():
    values={};sources=set();executables=[];routes=[];build_seconds={}
    for opt in ('O0','O2'):
        build_seconds[opt]=0
        for label in ('','-oracle'):
            b=load(RAW/(opt+label+'-build.json'))
            assert b['compiler_sha256']==sha(COMPILER) and b['recipe']['returncode']==0
            assert sha(b['executable'])==b['executable_sha256']
            executables.append((opt+label+'.exe',b['executable']));build_seconds[opt]+=b['recipe']['seconds']
            for path,digest in b['source_sha256'].items():assert sha(REPO/path)==digest;sources.add(REPO/path)
        for ns in (8,16,32):
            v=load(RAW/(opt+f'-source{ns}-result.json'));values[opt,ns]=v
            assert v['status']=='NATIVE_POOLED_TWO_CELL_ACTUAL_MATERIAL_SOLVE_AND_AGGREGATE_BUDGET_RETRY_PASSED'
            assert v['runner_sha256']==sha(HERE/'run_science03_pooled_material.py')
            assert v['input_sha256']==sha(RAW/(opt+f'-source{ns}-input.txt'))
            assert sha(v['source_rule_checkpoint']['path'])==v['source_rule_checkpoint']['sha256']
            assert v['rate_calls']==5 and v['jacobian_calls']==2 and v['source_evaluations']==9
            assert v['work_used']<=20000 and int(v['continuation'][0])<=20000
            assert v['continuation'][1:3]==['5','2'] and v['continuation'][4]=='9'
            assert int(v['controls'][0])==v['work_used']-1 and v['controls'][1]=='3' and int(v['controls'][2])>0
            assert v['refusal_stage']=='growing-exchange'
            # The larger unforced trial is still unsaturated: it is a source
            # proof-branch refusal, not an observed saturation event.
            assert D(v['controls'][4])<D.from_float(.405)
            for key in ('independent_real128_matrix_residuals','continuation_real128_matrix_residuals'):
                assert max(abs(D(x)) for x in v[key])<D('2e-15')
            for key in ('independent_real128_macro_residual','continuation_real128_macro_residual'):
                assert abs(D(v[key]))<D('2e-15')
            for prefix,key in (('','references'),('follow-','continuation_references')):
                for row in v[key]:
                    assert row['work']<=20000
                    assert sha(RAW/(opt+f'-source{ns}')/(prefix+f"node{row['node']}.txt"))==row['recipe_sha256']
            r=load(RAW/(opt+f'-source{ns}-route.json'))
            assert r['returncode']==0 and 0<r['seconds']<20
            assert build_seconds[opt]+r['seconds']<20;routes.append((opt,r))
        # Exact retained single-cell regression after the root safeguard.
        rdir=RAW/'retained-regression';r=load(rdir/(opt+'-route.json'))
        assert r['returncode']==0 and 0<r['seconds']<20;routes.append((opt,r))
        b=load(rdir/(opt+'-build.json'))
        assert sha(b['executable'])==b['executable_sha256'] and sha(b['oracle'])==b['oracle_sha256']
        executables.extend([(opt+'-retained.exe',b['executable']),(opt+'-retained-oracle.exe',b['oracle'])])
        for mapping in ('source_sha256','oracle_source_sha256'):
            for path,digest in b[mapping].items():assert sha(REPO/path)==digest;sources.add(REPO/path)
        old=load(RAW.parent/'growing-exchange-native'/(opt+'-source32-result.json'))
        new=load(rdir/(opt+'-source32-result.json'))
        assert all(old[k]==new[k] for k in ('values','work','birth_queries','cut_iterations','independent_real128'))
    for ns in (8,16,32):
        a,b=values['O0',ns],values['O2',ns]
        for key in ('work_used','rate_calls','jacobian_calls','source_evaluations','values','state','controls','refusal_stage',
            'continuation','continuation_state','references','continuation_references','independent_real128_matrix_residuals',
            'independent_real128_macro_residual','continuation_real128_matrix_residuals','continuation_real128_macro_residual'):
            assert a[key]==b[key],key
    assert values['O2',32]['continuation'][3]=='1'
    for ns in (16,32):
        assert values['O2',ns]['state'][:6]==values['O2',8]['state'][:6]
        assert values['O2',ns]['continuation_state'][:6]==values['O2',8]['continuation_state'][:6]
    # Keep the actual pre-fix failure, not a reconstruction of its claim.
    with zipfile.ZipFile(RAW/'source32-ridder-endpoint-diagnosis.zip') as z:
        diagnosis=json.loads(z.read('O0-source32-native.json'))
        assert diagnosis['returncode']!=0 and '710 growing-cut-2-iteration-3' in diagnosis['stdout']
        assert 'if(trial<=lo.or.trial>=hi)' in z.read('mod_macropore_growing_history_exchange.f90').decode()
    q=dict(status='EXPERIMENTAL_NATIVE_POOLED_MATERIAL_SOLVE_OWNED_CONTINUATION_AND_SHARED_BUDGET_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
        implementation='Explicit pooled_material_provider_t extends the existing fallible storage-provider contract. execute_pooled_material_step uses the actual native Richards solver and its low-rank source Jacobian path; it does not contain another Richards solver. It returns an admissible owned macro candidate only after a genuinely fresh final source and independent total inventory/residual gates.',
        global_closure='For one standard instantaneously pooled domain, deltaW=dt*(macro_inflow+bottom-top+sum(matrix_sources-matrix_sinks-root_sinks))-sum(Fref*(theta_candidate-theta_accepted)). Internal matrix face fluxes cancel. Apply a positive increment to actual accepted cells bottom-up with fixed actual capacities, refusing remainder/retreat. No old rounded total is re-packed and no water is clipped/discarded.',
        same_state='Every rate query reconstructs the constitutive tuple at the candidate heads, checks theta identity, derives actual candidate macro stocks/contact/relative heads, appends that candidate path and evaluates the original pointwise max law with its actual nonlinear birth clock. Current T is reconstructed from owned raw history. The accepted owner and immutable base request are not modified.',
        tangent='A metered one-sided numerical full-column source tangent is represented through the existing storage-coupling low-rank ABI, including shared stock/contact/history dependence. Every perturbed head receives a fresh constitutive tuple and complete actual material evaluation against the same accepted base. This is a numerical Jacobian, not an analytical or formal derivative certificate.',
        shared_budget='Prefix preparation, frame indexing, constitutive/source/root queries inside the provider, actual stock updates, candidate/reference construction, every growing-flux/birth query and finite-difference coefficient are included in one monotonically increasing per-proposal source/material work counter. No reset in Newton, backtracking or terminal checks. Existing numerical solver iteration/linear-algebra accounting remains separate.20000work,64cut/root iterations and20seconds per selected route remain unchanged.',
        selected_context='One declared contiguous two-cell column, linear matrix theta(h), positive fixed K, zero external matrix flux/source/root, macro inflow1cm/day, standard one-domain capacities0.05cm per cell, initial water0.02/0.05cm. Both cells already have active raw history from day0to1 with inherited wall contact. These are manufactured qualification states, not original Andelst/day66 contexts. Source8/16/32 nodes are the retained original selected quadratures.',
        source_equivalence='The pressure/theta/water endpoints are bitwise identical for source8/16/32 in both actual solved steps. Theoretical T may differ at roundoff/source-discretization level. This is a selected source-resolution check, not a general time/mesh/application convergence result.',
        own_commit='The test owner explicitly assigns the accepted macro/history and matrix candidate, then solves one further step using the new owned raw frames/reference. It is an in-memory owned commit/continuation, not FMR transaction publication, a production codec or a cold native restart.',
        budget_refusal='A real late aggregate limit of direct_work-1 is exhausted during the complete proposal. No macro candidate is published; accepted owner remains bitwise exact. A halfdt retry from the same failed solver workspace matches a direct halfdt solve in a separate workspace in h and every macro/history field.',
        unforced_refusal='A selected larger dt1e-3 attempt evaluates the active material source and then refuses the growing-exchange proof branch below saturation (maximumtheta0.404838193453368911). Returning to the original smaller attempt in that failed workspace is exact. This is an unforced supported-branch/certificate refusal, not evidence that the larger hydraulic system has no root or that saturation occurred.',
        cut_defect_and_minimal_repair='The source32 own continuation originally refused at work710, Ridder iteration3: the interpolated cut point rounded to an interval endpoint. The actual source/executable/raw negative control is preserved. The repaired solver checks the same8ulp interval gate before interpolating and falls back to the already evaluated midpoint when the trial leaves the open bracket. No tolerance,64iteration bound, source law, flux rule or work cap changes. Exactly one midpoint fallback occurs in the source32 continuation.',
        root_regression='The prior retained source32 single-cell actual-flux fixture reproduces all values,17442work,31birth queries and cut iterations exactly in O0/O2; the independent real128 flux assessment also reproduces exactly.',
        independent_assessment='The original separate real128 chronological/pointwise-max oracle reconstructs both solved steps at each node, with its independent bracketed secant and8/16point positive age quadrature. Its rates are inserted into separately assembled matrix-face and pooled-macro balances using binary64 input values lifted to high precision. All per-cell and macro residuals are below2e-15cm. Frozen-real/numerical comparison only, not a formal IEEE/libm certificate.',
        O0_O2_all_reported_states_references_work_and_controls_exact=True,
        results={str(ns):{k:values['O2',ns][k] for k in ('work_used','values','state','controls','refusal_stage','continuation','continuation_state',
            'independent_real128_matrix_residuals','independent_real128_macro_residual','continuation_real128_matrix_residuals','continuation_real128_macro_residual')} for ns in (8,16,32)},
        maximum_initial_step_work=max(v['work_used'] for v in values.values()),
        maximum_own_followup_work=max(int(v['continuation'][0]) for v in values.values()),
        maximum_build_plus_route_seconds=max(build_seconds[opt]+r['seconds'] for opt,r in routes if r in [load(RAW/(opt+f'-source{ns}-route.json')) for ns in (8,16,32)]),
        scope_limit='Fixed actual geometry; one pooled domain; already-active unsaturated surviving/growing supports. Main macro runtime/FMR selection and persistence are not wired. Multiple domain balances, MB waves, receding material, activation/SAT closure, moving geometry, long bounded history, original day65/66 and full/independent applications remain open.',
        known_next_discriminator='The larger refusal remains below saturation. Review the current-frame source monotonicity bound in a fully wet cell with zero new material: an empty new-source integral should contribute zero before any birth-source monotonicity condition is imposed. Establish the exact zero-measure limit, then qualify the same attempted coupled state; do not infer invalid physics from the existing conservative proof refusal.',
        preliminary_controls='The dependency parser initially read local variable used as USE of module d; the runner now requires a USE token boundary. An initial assertion mislabeled the larger source refusal as a saturation event and was rejected by the actual theta evidence. A diagnostic internal WRITE through an INTENT(IN) pointer component did not compile and was replaced by a local formatting buffer. These setup/observer corrections are not physical qualifications. Their retained raw/capsule records are included.',
        production_default_selection_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Resolve the exact zero-new-source branch and wire this provider into the existing single-column owner with explicit phase/geometry/multi-domain contracts and native persistence. Qualify actual original contexts and final application gates; do not treat this manufactured two-cell qualification as field admission.')
    output=RECORD/'SCIENCE03_POOLED_MATERIAL_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for label,path in executables:add('native/'+label,path)
    for p in sorted(sources):add('native-source/'+p.relative_to(REPO).as_posix(),p)
    for name in ('run_science03_pooled_material.py','run_science03_growing_exchange.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_PROVIDER_FAILURE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_POOLED_MATERIAL_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_POOLED_MATERIAL_PRESERVATION.json';preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_pooled_material_qualification']=output.name
    status['science03']['native_pooled_material_preservation']=preservation.name
    status['stage']='EXPERIMENTAL_NATIVE_POOLED_MATERIAL_SOLVE_AND_OWN_CONTINUATION_QUALIFIED_FULL_OWNER_AND_PHASES_OPEN'
    status['current_hypothesis']='A genuine two-cell pooled material step now converges in real native Richards from accepted data, using actual candidate stocks/contact/history and one shared source budget. O0/O2/source8/16/32 pass initial solve, unforced source-branch refusal, late budget refusal and exact smaller retry. Owned next step uses at most18541work and passes independent real128 cell/macro balances. A rounded Ridder endpoint caused the former source32 follow-up refusal; safeguarded midpoint fixes it with unchanged tolerances/caps, and retained source32 regression is exact. Manufactured fixed one-domain context only; full owner/phase/multi-domain/native persistence and original application gates remain open, day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Explicit experimental pooled material provider uses existing native Richards/source/low-rank interfaces and one shared proposal budget; bounded cut solver gains a bracket-preserving midpoint fallback.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_initial_step_work','maximum_own_followup_work','maximum_build_plus_route_seconds')}))
    print(json.dumps(receipt))


if __name__=='__main__':run()
