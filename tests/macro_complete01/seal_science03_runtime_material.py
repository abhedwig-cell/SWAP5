"""Seal explicit owned-material integration in the incumbent macro runtime."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_runtime_material import RAW,HERE,load
from run_science03 import REPO,RECORD,COMPILER,sha


def run():
    values={};sources=set();artifacts={};routes=[];build_seconds={};cache_seconds=[]
    def source_map(mapping):
        for path,digest in mapping.items():assert sha(REPO/path)==digest;sources.add(REPO/path)
    def artifact(label,path,digest):
        assert sha(path)==digest;artifacts[label]=Path(path)
    for opt in ('O0','O2'):
        build_seconds[opt]=0
        for kind in ('object','native'):
            cache=load(RAW/'default-cache'/(opt+'-'+kind+'-cache.json'))
            assert cache['compiler_sha256']==sha(COMPILER) and cache['seconds']<20
            cache_seconds.append(cache['seconds'])
            for label,row in cache['sources'].items():
                assert sha(REPO/label)==row['source_sha256'];sources.add(REPO/label)
                source_map(row['dependency_source_sha256'])
                artifact('cache/'+opt+'/'+Path(label).stem+'.o',row['object'],row['object_sha256'])
                for path,digest in row['modules'].items():artifact('cache/'+opt+'/'+Path(path).name,path,digest)
            if kind=='native':
                assert cache['native']['returncode']==0 and 'NATIVE_PROVIDER_FAILURE_PASS' in cache['native']['stdout']
                artifact('native/'+opt+'-core-regression.exe',cache['executable'],cache['executable_sha256'])
            else:
                old=load(RAW/'default-cache'/(opt+'-regression-result.json'))
                assert old['status']=='EXISTING_NATIVE_GEOMETRY_PROVIDER_DEFAULT_REGRESSION_PASSED'
                source_map(old['source_sha256'])
                artifact('native/'+opt+'-default-regression.exe',old['executable'],old['executable_sha256'])
        for label in ('','-oracle'):
            b=load(RAW/(opt+label+'-build.json'));assert b['compiler_sha256']==sha(COMPILER)
            assert b['recipe']['returncode']==0;source_map(b['source_sha256']);build_seconds[opt]+=b['recipe']['seconds']
            artifact('native/'+opt+label+'.exe',b['executable'],b['executable_sha256'])
            for row in b.get('reused_objects',[]):
                assert sha(row['object'])==row['object_sha256'];source_map(row['dependency_source_sha256'])
        for ns in (8,16,32):
            v=load(RAW/(opt+f'-source{ns}-result.json'));values[opt,ns]=v
            assert v['status']=='EXISTING_MACRO_RUNTIME_OWNED_MATERIAL_SOLVE_TRACE_AND_RETRY_PASSED'
            assert v['runner_sha256']==sha(HERE/'run_science03_runtime_material.py')
            assert v['input_sha256']==sha(RAW/(opt+f'-source{ns}-input.txt'))
            assert sha(v['source_rule_checkpoint']['path'])==v['source_rule_checkpoint']['sha256']
            assert v['work_used']<=20000 and int(v['continuation'][0])<=20000
            assert v['rate_calls']==5 and v['jacobian_calls']==2 and v['source_evaluations']==9
            assert int(v['controls'][0])==v['work_used']-1 and v['controls'][1]=='3' and int(v['controls'][2])>0
            assert v['refusal_stage']=='active-candidate-builder' and D(v['controls'][4])>D.from_float(.405)
            assert v['medium'][0]=='T' and int(v['medium'][1])<=20000 and int(v['medium'][3])>0
            assert max(abs(D(x)) for x in v['medium'][4:8])<D('2e-15')
            assert int(v['elastic_storage_control'][0])<=20000 and abs(D(v['elastic_storage_control'][1]))<D('2e-14')
            for prefix,key in (('','references'),('follow-','continuation_references'),('medium-','medium_references')):
                for row in v[key]:
                    assert row['work']<=20000
                    assert sha(RAW/(opt+f'-source{ns}')/(prefix+f"node{row['node']}.txt"))==row['recipe_sha256']
            for prefix in ('independent_real128','continuation_real128','medium_real128'):
                assert max(abs(D(x)) for x in v[prefix+'_matrix_residuals'])<D('2e-15')
                assert abs(D(v[prefix+'_macro_residual']))<D('2e-15')
            r=load(RAW/(opt+f'-source{ns}-route.json'));assert r['returncode']==0 and 0<r['seconds']<20
            assert build_seconds[opt]+r['seconds']<20;routes.append((opt,r))
        rdir=RAW/'retained-regression';r=load(rdir/(opt+'-route.json'))
        assert r['returncode']==0 and 0<r['seconds']<20
        old=load(RAW.parent/'growing-exchange-native'/(opt+'-source32-result.json'))
        new=load(rdir/(opt+'-source32-result.json'))
        assert all(old[k]==new[k] for k in ('values','work','birth_queries','cut_iterations','independent_real128'))
        b=load(rdir/(opt+'-build.json'));source_map(b['source_sha256']);source_map(b['oracle_source_sha256'])
        artifact('native/'+opt+'-retained.exe',b['executable'],b['executable_sha256'])
        artifact('native/'+opt+'-retained-oracle.exe',b['oracle'],b['oracle_sha256'])
    for ns in (8,16,32):
        for key in ('work_used','rate_calls','jacobian_calls','source_evaluations','values','state','controls','refusal_stage',
            'continuation','continuation_state','references','continuation_references','medium','medium_state','medium_references',
            'independent_real128_matrix_residuals','independent_real128_macro_residual','continuation_real128_matrix_residuals',
            'continuation_real128_macro_residual','medium_real128_matrix_residuals','medium_real128_macro_residual','elastic_storage_control'):
            assert values['O0',ns][key]==values['O2',ns][key],key
    # Default path after the unchanged new-history refusal guard remains exact.
    path='src/runtime/mod_macropore_single_column_runtime.f90'
    old=subprocess.check_output(['git','show','HEAD:'+path],cwd=REPO,text=True);new=(REPO/path).read_text()
    marker='    if(allocated(accepted_macro%material_history))then';end='  end subroutine runtime_execute'
    assert old[old.index(marker):old.index(end)].split()==new[new.index(marker):new.index(end)].split()
    q=dict(status='EXPLICIT_OWNED_MATERIAL_ROUTE_IN_EXISTING_MACRO_RUNTIME_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
        owner_integration='The existing macropore_single_column_runtime.execute now accepts an explicit owned_material contract and an opt-in policy flag. It delegates the already qualified pooled material source to the existing native Richards solver, consumes the existing top-input partition, and publishes the usual macro candidate, exchange arrays, external-outflow arrays, input receipt and vertical face trace. There is one accepted/candidate owner; legacy scalar sorption is not applied to new history.',
        selection_contract='Flag defaults off. New history without selection/contract refuses. A legacy state is not silently converted to material history. Selected physical theta_s/theta_r/Smax/alpha/nominal-wall arrays and geometry dimensions/diameter are bound to the existing physical template. Rapid drainage, source reduction, active shrinkage and unsupported topology remain explicit refusals in this route.',
        exact_zero_measure_contract='With no current-born support in any domain of a cell, every current-born actual-water integral is exactly zero. The old-support pointwise Phi<=Darcy bound is still required: D*(Hp-h-oldwet)>A*(deficit+Tcurrent)^alpha/(2sqrt(dt)), since old activation ages>=dt and nonnegative birth references only reduce Phi. If this condition holds, the cell rate is its existing integrated Darcy term. Current theta variation cannot invalidate a nonexistent young-source integral. Older reference/history and all accepted stocks remain intact.',
        actual_component_gate='A new optional native solve-result array exposes the actual time-integrated compartment residuals for accepted bottom modes2/3. No Richards equation or iteration criterion changes. The final macro source is freshly recomputed and the compartment residual is corrected by -dt*(fresh_source-native_source). Every actual cell residual plus its source uncertainty must satisfy the unchanged2e-15cm criterion; independent global matrix/macro and2e-14cm inventory guards remain. Missing, malformed or nonfinite actual residuals refuse; absent is never zero.',
        configured_tolerance_correction='An initial conservative gate used dt*configured_compartment_tolerance instead of measured residuals. The same dt1e-3 attempt had total residuals about5e-18cm but was rejected by that configured bound. A retained negative record proves this distinction. Actual measured cells are now checked, including uncertainty, against the same physical limit; the criterion is not relaxed and no request tolerance is changed.',
        actual_matrix_storage='The shared-stock closure and independent total matrix gate now consume the native constitutive evaluate_water_content_increment callback at the same candidate/base states, rather than assuming every storage increment equals theta_end-theta_old. These extra native queries are charged. A declared linear constitutive benchmark with additional elastic storage0.0002percm independently checks F*(deltaTheta+elastic*deltaHead)+deltaW=dt*inflow. This qualifies storage composition, not all original elastic soil physics.',
        shared_budget='One20000 source/material work limit covers the material site geometry pass, pooled-provider preparation and all source/constitutive/storage/FD evaluations, fresh final acceptance and existing one-site-per-cell vertical reconstruction. The outer runtime adds its geometry/trace site work and passes only remaining budget inward. A final trace-budget refusal publishes no macro candidate although the inner matrix solve can correctly report convergence. No internal budget reset, source reduction or tolerance relaxation is introduced.',
        trace_and_retry='Existing vertical reconstruction is used without clamping its small bottom residual. Actual top input, exchange/domain/node arrays, zero configured external sinks, local water trace, accepted state and nonzero legacy diagnostic fields are checked. After actual late aggregate-budget refusal and an unforced out-of-range unsaturated trial, retries reproduce direct smaller states. Halfdt retry traces and input receipts are exact across failed and fresh workspaces.',
        missing_diagnostic_negative='A test solver delegates to real native Richards and then removes only the optional compartment-residual array. The existing runtime returns retry with no macro candidate and actual-compartment-residual-unavailable. Three guards separately refuse legacy scalar conversion, missing material contract and accidental use of the old scalar route.',
        contexts='Same manufactured contiguous two-cell column as the preceding pooled qualification; original selected source8/16/32 quadratures; native matrix law is declared linear, not an original field profile. Macro inflow is now delivered through existing lateral-overland forcing, with fixed geometry and matrix area0.95. Nonzero old scalar diagnostics are preserved exactly. No original field period is launched.',
        larger_attempt='The formerly rejected dt1e-3 context is accepted for all source orders after the zero-measure correction and measured-component gate. Separate real128 pointwise-max reconstruction and independently assembled cell-face/macro balances pass. A dt1e-2 extrapolated trial leaves the admitted theta range and refuses after active source evaluations; this is not a proof of root nonexistence or an original field saturation event.',
        independent_evidence='Real128 chronological reference and pointwise-max flux with an independent bracketed secant and8/16positive age quadrature are inserted into separately assembled matrix-cell and pooled-macro balances for the initial step, owned follow-up and accepted larger attempt. All are below2e-15cm. Frozen-real/numerical comparison only; not a formal IEEE/libm certificate or full application/time/mesh proof.',
        O0_O2_all_reported_states_references_work_receipts_and_controls_exact=True,
        legacy_runtime_body_tokens_unchanged_after_guard=True,existing_geometry_default_and_real_native_failure_regressions_passed=True,
        retained_source32_flux_values_17442work_31queries_and_real128_exact=True,
        results={str(ns):{k:values['O2',ns][k] for k in ('work_used','state','values','continuation','continuation_state','medium',
            'medium_state','controls','refusal_stage','elastic_storage_control','medium_real128_matrix_residuals','medium_real128_macro_residual')} for ns in (8,16,32)},
        maximum_initial_work=max(v['work_used'] for v in values.values()),
        maximum_own_followup_work=max(int(v['continuation'][0]) for v in values.values()),
        maximum_larger_attempt_work=max(int(v['medium'][1]) for v in values.values()),
        maximum_elastic_control_work=max(int(v['elastic_storage_control'][0]) for v in values.values()),
        maximum_native_build_plus_selected_route_seconds=max(build_seconds[opt]+r['seconds'] for opt,r in routes),
        maximum_independent_baseline_preparation_seconds=max(cache_seconds),
        build_identity='One provisional O2 build timed out at20seconds and was not admitted; the compact event is retained, without claiming its temporary compiler bytes were preserved. Final builds reuse39 exact current object files from independently successful default-provider and real-native failure baselines, with full current source-closure/compiler/object/module hashes checked before linking. Each baseline preparation is separately below20seconds. Final selected new-component build plus route is below20seconds. This is explicit current build dependency reuse, not a cold-build claim or a split model proposal.',
        setup_negative_records='Retained failed test adapters distinguished inner matrix convergence from outer trace-budget refusal, and initially attached the diagnostic-hiding decorator to a guard rather than the actual native solve. Both tests failed before correction; no production law or criterion was changed to satisfy them.',
        scope_limit='Already-active unsaturated surviving/growing material; fixed actual geometry; one pooled domain; fixed-flux top and bottom2/3. The full FMR backend/factory does not yet select or persist this new contract. Native cold restart, phase/drying/activation ownership, multiple domains/MB, moving geometry, long bounded history, original day65/66/full481/cold-start/independent applications and canonical admission remain open.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,production_default_selection_changed=False,
        next='Carry this explicit owned-material configuration and state through the existing FMR physical owner/template and native persistence, then qualify its own cold restart. Establish inactive/activation/SAT/drying ownership and multi-domain/geometry balances before original day65/66 and full application admission. Do not substitute these manufactured states for the original gates.')
    output=RECORD/'SCIENCE03_RUNTIME_MATERIAL_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for label,p in artifacts.items():add(label,p)
    for p in sorted(sources):add('native-source/'+p.relative_to(REPO).as_posix(),p)
    for name in ('run_science03_runtime_material.py','run_science03_supported_geometry_regression.py','run_science03_growing_exchange.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_POOLED_MATERIAL_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_RUNTIME_MATERIAL_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    preservation=RECORD/'SCIENCE03_RUNTIME_MATERIAL_PRESERVATION.json';preservation.write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_runtime_material_qualification']=output.name
    status['science03']['native_runtime_material_preservation']=preservation.name
    status['stage']='EXPLICIT_OWNED_MATERIAL_ROUTE_IN_EXISTING_RUNTIME_QUALIFIED_FMR_PERSISTENCE_AND_PHASES_OPEN'
    status['current_hypothesis']='The existing macro runtime now owns an explicit new-material route with native Richards, current stocks/history, original input partition and vertical trace. Exact zero-current-material handling removes the inappropriate young-source monotonicity gate in full cells. Actual measured native cell residuals replace the conservative configured-tolerance proxy without changing2e-15cm acceptance. The previously refused dt1e-3 manufactured context now passes O0/O2/source8/16/32 and independent real128 balances; normal and elastic-storage bookkeeping, missing-diagnostic refusal, late outer-budget rollback/direct retry and owned follow-up pass. New contract is not yet selected/persisted by the full FMR owner; phases/multiple domains/geometry and all original field/application gates remain open, day66 UNKNOWN, full science RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Explicit owned-material route in incumbent macro runtime with usual input/vertical/exchange receipts; optional measured native cell residuals and constitutive storage-increment composition; defaults remain off.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_initial_work','maximum_own_followup_work','maximum_larger_attempt_work','maximum_elastic_control_work','maximum_native_build_plus_selected_route_seconds')}))
    print(json.dumps(receipt))


if __name__=='__main__':run()
