"""One original initial hydraulic request, coherent cache + exact original grid.

Each native route has a hard20s wall-clock limit; no period/campaign runner.
"""
import argparse,importlib.util,json,re,struct,subprocess,os,zlib
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
    p=argparse.ArgumentParser()
    for key in ('cache','initial','request','build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--opt',choices=['O0','O2'],required=True)
    p.add_argument('--build-only',action='store_true',help='Source/object/module-coherent compiler gate only, no scientific model run')
    p.add_argument('--partial-cache',action='store_true',help='Reuse individually verified objects preceding a retained compiler failure; never infer completed build or model PASS')
    p.add_argument('--diagnose',action='store_true')
    p.add_argument('--diagnose-near-equilibrium',action='store_true',help='IO-only node73saturated exchange threshold attribution in original first-step refusal')
    p.add_argument('--diagnose-admission',action='store_true',help='IO-only snapshots of actual admission predicates')
    p.add_argument('--original-criteria',action='store_true',help='Separate original input-policy comparison; strict failure remains retained')
    p.add_argument('--root-context',type=Path,help='Exact source-backed root packet; use existing committed/substep root owner')
    p.add_argument('--surface-context',type=Path,help='Exact original demand packet; compound Rutter/Boesten/macro owner')
    p.add_argument('--original-case',type=Path)
    p.add_argument('--verify-surface-runtime',choices=['rain','canopy','capacity'],help='Documented process verification perturbation; never original historical input')
    p.add_argument('--qualify-first-window',action='store_true',help='Only the first authentic rain/ET source window, with unchanged16substep/4retry budgets')
    p.add_argument('--allocate-interval-mass',action='store_true',help='Allocate the existing1e-9 outer-interval budget across its maximum16transactions; no larger budget')
    p.add_argument('--qualify-rain-transition',action='store_true',help='Actual next rain-window onset, one DTMAX before any day event; compare own accepted cold continuation')
    p.add_argument('--qualify-day-boundary',action='store_true',help='First original daily fixed-crop/weather boundary, full aquifer table, own cold continuation')
    p.add_argument('--bootstrap-reference',type=Path,help='Qualify existing production bootstrap against the already accepted first-day kernel/native result directory')
    p.add_argument('--bootstrap-cold-only',action='store_true',help='Import the accepted production day boundary; one continuation and typed-owner publication refusals')
    p.add_argument('--qualify-next-day',action='store_true',help='Next authentic original water-only day from own day1boundary, deterministic rain IDs, own day2cold continuation')
    p.add_argument('--next-day-cold-reference',type=Path,help='Only one actual continuation from the accepted own day2checkpoint; no primary day replay')
    p.add_argument('--diagnose-drainage',action='store_true',help='IO-only observation of actual accepted drainage trace and the existing signed exchange ledger')
    p.add_argument('--trajectory-end',type=float,help='One selected preharvest original trajectory endpoint from own day2state; hard20s native cap retained')
    p.add_argument('--continuation-origin',type=Path,help='Actual accepted native refusal origin for one isolated continuation, never a manufactured state')
    p.add_argument('--diagnose-entry',action='store_true',help='IO-only actual node48entry-branch operator contributions in the isolated refusal')
    p.add_argument('--origin-aware-rain-clock',action='store_true',help='Explicit origin-aware original lexical rainfall frame and independent Rutter source IDs')
    p.add_argument('--diagnose-mass',action='store_true',help='IO-only existing full/half transaction inventories, external flux totals and completeness masks')
    p.add_argument('--diagnose-temporal',action='store_true',help='IO-only actual macro full/half error components and source/topology guards')
    p.add_argument('--diagnose-operator-node',type=int,help='Read-only actual macro rate/limiter/constitutive attribution at one previously observed worst cell')
    p.add_argument('--diagnose-surface',action='store_true',help='IO-only current surface residual/Jacobian and macro operator states in the actual refusal')
    p.add_argument('--diagnose-work',action='store_true',help='IO-only existing kernel work counters and accepted trace intervals; no extra physical evaluations')
    p.add_argument('--perched-fd-iterations',action='store_true',help='Observe every full-DTMAX tangent, within the same hard20s route; no state writes')
    p.add_argument('--perched-fd-columns',type=int,nargs='+',default=[24,25,26,27],help='Preselected actual positive-pressure columns for the FD diagnostic')
    p.add_argument('--qualify-canopy-endpoint',action='store_true',help='Explicit management verification at day1, never original forcing')
    p.add_argument('--harvest-endpoints',action='store_true',help='Prescribed original harvest settlement before output/native, through inclusive original481day boundary')
    p.add_argument('--core-residual-budget',action='store_true',help='Explicit numerical1e-12rate ceiling, same native depth roundoff floor and all budgets')
    p.add_argument('--perched-jacobian',action='store_true',help='Explicit existing numerical tangent for fully saturated perched cells; unchanged rates and budgets')
    p.add_argument('--source-window-proposal',action='store_true',help='Explicit geometric initial proposal through existing Cauchy selector at actual source onset; same transaction budget')
    p.add_argument('--matrix-phase',choices=('phase-initial','phase-native','phase-transfer','wall-initial','wall-native','wall-transfer'),help='Explicit509701local phase or509801hydraulic wall model; transfer is a fresh owner, never own restart')
    p.add_argument('--diagnose-perched-fd',action='store_true',help='One explicit16-rate-evaluation actual-origin FD check of existing perched derivative, no state/solver policy change')
    p.add_argument('--macro-hydraulic-profile',choices=[x+'-'+y for x in ('matrix-origin','manual-gradient','surface-connected')for y in ('initial','transfer','native')]+['wet-wall-initial','wet-wall-native','continuous-head-initial','continuous-head-native'],help='Explicit509201K(h)or509301manual-gradient initial prefix, source-state transfer or own native continuation')
    p.add_argument('--qualify-matrix-retry',action='store_true',help='Actual one-iteration negative-control refusal, retained-backend retry and fresh direct smaller comparison')
    p.add_argument('--original-drainage',action='store_true',help='Map actual DRAMET3/SWDIVD1 source input to existing response and trial-local partition owners')
    p.add_argument('--require-groundwater-consistency',action='store_true',help='Independent stored-water-table versus accepted head-profile invariant')
    p.add_argument('--rain-retry-control',choices=['small','reject'],help='One actual rain onset: direct half-DTMAX or deliberate post-solve mass refusal then same smaller retry')
    a=p.parse_args();build=a.build_dir.resolve();out=a.result_dir.resolve()
    if a.diagnose:os.environ['SWAP5_DIAG_MACRO_TEMPORAL']='1'
    for x in (build,out):assert x!=ROOT and ROOT not in x.parents
    build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    prior=json.loads(a.cache.read_text());initial=json.loads(a.initial.read_text());request=json.loads(a.request.read_text())
    # A recorded coherent build may precede a rejected native route. Build
    # reuse does not promote that route to PASS; every source/object is checked.
    if a.partial_cache:
        assert not prior.get('build_complete',False) and not prior['complete']
        assert prior['objects'][-1]['compile']['returncode']!=0
        assert all('object'in x for x in prior['objects'][:-1])
        if 'flags'not in prior:
            compiler_args=prior['objects'][-1]['compile']['argv']
            prior['flags']=compiler_args[1:compiler_args.index('-c')]
    else:assert prior.get('build_complete',prior['complete'])
    assert initial['complete'] and request['complete']
    assert prior['compiler_sha256']==sha(FC) and '-'+a.opt in prior['flags']
    packet=a.initial.parent/'initial-context.bin';rhs=a.request.parent/'first-request.bin'
    assert sha(packet)==initial['payload_sha256']
    # Actual source-backed packet schema; no textual rounding of original values.
    raw=packet.read_bytes();data={}
    for x in initial['schema']:
        data[x['name']]=struct.unpack('<'+str(x['bytes']//8)+('q' if x['type']=='i8' else 'd'),raw[x['offset']:x['offset']+x['bytes']])
    assert data['header'][:4]==(112,5,8,42)
    decl=[];reads=[]
    for x in initial['schema']:
        decl.append(('integer(int64)' if x['type']=='i8' else 'real(real64)')+'::o_'+x['name']+'('+','.join(map(str,x['shape']))+')')
        reads.append('read(u)o_'+x['name'])
    (build/'original_packet_declarations.inc').write_text('\n'.join(decl)+'\n')
    (build/'original_packet_reads.inc').write_text('\n'.join(reads)+'\n')
    includes=[Path(x[2:]) for x in prior['flags'] if x.startswith('-I')]
    flags=[f for f in prior['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(build),*['-I'+str(x) for x in includes],'-J'+str(build)]
    spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    result=dict(scope='Original initial112cell5domain hydraulic request; not integral weather/crop/Andelst equivalence',criteria='original-input' if a.original_criteria else 'strict-core-fixture1e-12',diagnostic_instrumentation=a.diagnose,optimization=a.opt,compiler_sha256=sha(FC),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),initial_receipt_sha256=sha(a.initial),request_receipt_sha256=sha(a.request),packet_sha256=sha(packet),request_sha256=sha(rhs),cache_sha256=sha(a.cache),objects=[],runs={},complete=False)
    result['admission_diagnostic_instrumentation']=a.diagnose_admission
    result['partial_compiler_cache_only']=a.partial_cache
    result['surface_verification_perturbation']=a.verify_surface_runtime
    result['first_original_forcing_window']=a.qualify_first_window
    result['interval_mass_budget_allocated']=a.allocate_interval_mass
    result['actual_rain_transition']=a.qualify_rain_transition
    result['groundwater_profile_invariant']=a.require_groundwater_consistency
    result['rain_retry_control']=a.rain_retry_control
    result['origin_aware_rain_clock']=a.origin_aware_rain_clock
    result['public_core_profile_selection']='Explicit physical operator selector for surface-connected profiles and separate iteration selector when the existing perched flag is chosen; numerical budgets retained.'
    result['perched_jacobian_enabled']=a.perched_jacobian
    result['core_residual_budget']=a.core_residual_budget
    result['canopy_endpoint_control']=a.qualify_canopy_endpoint
    result['harvest_endpoints']=a.harvest_endpoints
    result['matrix_phase_model']=a.matrix_phase
    assert not(a.qualify_canopy_endpoint and a.harvest_endpoints)
    if a.rain_retry_control:assert a.qualify_rain_transition and a.require_groundwater_consistency
    if a.qualify_rain_transition:assert a.qualify_first_window and a.allocate_interval_mass
    if a.allocate_interval_mass:assert a.qualify_first_window
    if a.verify_surface_runtime:result['scope']='112cell original soil/grid with documented surface verification perturbation; not original Andelst forcing or trajectory'
    if a.original_drainage:
        from drain_mapping import prepare_original_drainage
        assert a.qualify_first_window and a.allocate_interval_mass and a.original_case
        drainage_packet=out/'drainage-context.bin'
        result['original_drainage']=prepare_original_drainage(a.original_case,drainage_packet)
    if a.qualify_day_boundary:
        assert a.qualify_first_window and a.allocate_interval_mass and a.original_drainage and a.require_groundwater_consistency
        assert not a.qualify_rain_transition and not a.rain_retry_control
        from crop_mapping import prepare_original_fixed_crop,prepare_original_cauchy
        result['original_fixed_crop']=prepare_original_fixed_crop(a.original_case,out/'crop-context.bin')
        result['original_cauchy']=prepare_original_cauchy(a.original_case,out/'cauchy-context.bin')
        result['application_input_hashes_daily']={str(a.original_case/name):sha(a.original_case/name) for name in ('andelst_meteo.998','andelst_meteo.999')}
    if a.trajectory_end is not None:
        assert a.qualify_next_day and a.next_day_cold_reference and 2<a.trajectory_end and(a.trajectory_end<232 or(a.harvest_endpoints and a.trajectory_end<=481))
        from crop_mapping import prepare_original_crop_calendar
        result['original_prescribed_calendar']=prepare_original_crop_calendar(a.original_case,out/'calendar-context.bin')
        result['original_second_crop']=prepare_original_fixed_crop(a.original_case,out/'second-crop-context.bin','wintcer2.crp')
        result['selected_trajectory_end_days']=a.trajectory_end
    if a.macro_hydraulic_profile:
        if a.macro_hydraulic_profile.endswith('-initial'):
            assert a.qualify_day_boundary and a.bootstrap_reference and not a.qualify_next_day and not a.continuation_origin
            from crop_mapping import prepare_original_crop_calendar
            result['original_prescribed_calendar']=prepare_original_crop_calendar(a.original_case,out/'calendar-context.bin')
            result['original_second_crop']=prepare_original_fixed_crop(a.original_case,out/'second-crop-context.bin','wintcer2.crp')
        else:assert a.trajectory_end is not None and a.continuation_origin
        result['macro_hydraulic_profile']=dict(name=a.macro_hydraulic_profile,parameter_id=509601 if a.macro_hydraulic_profile.startswith('continuous-head')else 509501 if a.macro_hydraulic_profile.startswith('wet-wall')else 509401 if a.macro_hydraulic_profile.startswith('surface-connected')else(509301 if a.macro_hydraulic_profile.startswith('manual-gradient')else 509201),
          source_state_transfer=a.macro_hydraulic_profile.endswith('-transfer'),entry_law_unchanged=a.macro_hydraulic_profile.startswith('matrix-origin'))
        if a.matrix_phase:
            assert a.macro_hydraulic_profile.startswith('continuous-head')and a.harvest_endpoints
            wall=a.matrix_phase.startswith('wall-')
            result['macro_hydraulic_profile'].update(parameter_id=509801 if wall else 509701,
              physical_operator='hydraulic-potential-wall-v5' if wall else 'manual-darcy-local-matrix-phase-v4',
              source_state_transfer=a.matrix_phase.endswith('-transfer'))
    if a.bootstrap_reference:
        assert a.qualify_day_boundary
        ref=json.loads((a.bootstrap_reference/'result.json').read_text());assert ref['complete'] and ref['optimization']==a.opt
        for name in ('day-boundary-checkpoint.bin','forcing-window-day-final.bin'):
            assert sha(a.bootstrap_reference/name)==ref['files'][name]['sha256']
        result['bootstrap_reference']=dict(path=str(a.bootstrap_reference),receipt_sha256=sha(a.bootstrap_reference/'result.json'),files={name:sha(a.bootstrap_reference/name) for name in ('day-boundary-checkpoint.bin','forcing-window-day-final.bin')})
    if a.bootstrap_cold_only:assert a.bootstrap_reference
    if a.qualify_next_day:assert a.bootstrap_reference and not a.bootstrap_cold_only
    if a.next_day_cold_reference:
        assert a.qualify_next_day
        next_ref=json.loads((a.next_day_cold_reference/'result.json').read_text());assert next_ref['complete'] and next_ref['optimization']==a.opt
        next_reference_name='next-day-checkpoint.bin'if(a.next_day_cold_reference/'next-day-checkpoint.bin').exists()else'day2.bin'
        assert sha(a.next_day_cold_reference/next_reference_name)==next_ref['files'][next_reference_name]['sha256']
        result['next_day_cold_reference']=dict(path=str(a.next_day_cold_reference),receipt_sha256=sha(a.next_day_cold_reference/'result.json'))
    if a.diagnose_drainage:assert a.next_day_cold_reference
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    changed=set()
    rows=list(prior['objects'])
    probe='tests/macro_core/andelst_initial_case.f90';stub='tests/macro_core/science03_fmr_material_stubs.f90'
    roots=['src/runtime/mod_fmr_root_uptake_process_binding.f90',
        'src/adapter/mod_fmr_macropore_surface_restart_file.f90','src/adapter/mod_swap_detailed_rain_file_adapter.f90',
        'src/process/mod_reference_et_demand_process.f90',
        'tests/macro_core/original_fixed_crop_forcing.f90']
    roots.append('src/runtime/mod_fmr_macropore_core_profile.f90')
    if a.bootstrap_reference:roots.append('src/runtime/mod_fmr_production_application_bootstrap.f90')
    ordered,_=dep.strict_closure(ROOT,roots,[stub])
    cache={x['source'].replace('tests/macro_complete01/','tests/macro_core/'):x for x in rows[:-1]}
    labels=[x.relative_to(ROOT).as_posix() for x in ordered]
    # Reorder the verified pool topologically, inserting new codec/input owners
    # before their importers. Unchanged unused objects stay explicitly verified.
    rows=[cache.get(label,dict(source=label)) for label in labels]+[x for label,x in cache.items() if label not in labels]+rows[-1:]
    for i,old in enumerate(rows):
        label=old['source'].replace('tests/macro_complete01/','tests/macro_core/')
        if label.endswith('priority04_core_case.f90'):label='tests/macro_core/andelst_initial_case.f90'
        source=ROOT/label;body=source.read_text()
        if a.diagnose_operator_node is not None and label=='src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90':
            assert 1<=a.diagnose_operator_node<=112
            marker='    if(.not.derivative%valid)return';assert body.count(marker)==1
            diagnostic='''
    if(size(pressure_head)==112)then
      block
        integer::id_diag,node_diag
        node_diag=OPERATOR_NODE
        write(*,*)'ANDELST_NODE_OPERATOR ',self%step_duration,node_diag,pressure_head(node_diag), &
          water_content(node_diag),capacity(node_diag),sum(rates%qexc_to_matrix_rate(:,node_diag)), &
          derivative%total_dqdh_node(node_diag),request%interflow_sat%matrix_top_saturated_node, &
          request%interflow_sat%matrix_bottom_saturated_node,request%interflow_sat%matrix_level
        do id_diag=1,self%accepted_macro%num_domains
          write(*,*)'ANDELST_NODE_DOMAIN ',id_diag, &
            rates%qout_unsat_rate(id_diag,node_diag),rates%qout_sat_rate(id_diag,node_diag), &
            rates%qin_matrix_sat_rate(id_diag,node_diag),rates%qin_interflow_rate(id_diag,node_diag), &
            rates%limiter%inflow_fraction(id_diag),rates%limiter%outflow_fraction(id_diag), &
            request%unsaturated%groundwater_level_domain(id_diag), &
            self%accepted_macro%water_domain_cp(id_diag,node_diag), &
            rates%unsaturated%sorptivity_amount_cm(id_diag,node_diag)/self%step_duration, &
            rates%unsaturated%darcy_amount_cm(id_diag,node_diag)/self%step_duration
        enddo
      end block
    endif
'''.replace('OPERATOR_NODE',str(a.diagnose_operator_node))
            body=body.replace(marker,marker+diagnostic,1);source=build/Path(label).name;source.write_text(body)
            result['operator_node_diagnostic']=dict(node=a.diagnose_operator_node,scope='Existing rates, limiter, constitutive values and tangent only; no extra model evaluation.')
        if a.source_window_proposal and label=='tests/macro_core/andelst_initial_case.f90':
            marker='  policy%enabled=.true.;policy%inner_richards_exchange_enabled=.true.;policy%max_correctors=80'
            assert body.count(marker)==1
            body=body.replace(marker,'  policy%source_window_step_proposal=.true.\n'+marker,1)
            result['source_window_step_proposal']=True
        if a.diagnose_temporal and label=='src/runtime/mod_fmr_serialized_reference_backend.f90':
            begin=body.index('  real(real64) function fmr_macropore_physical_temporal_error(');end=body.index('  end function fmr_macropore_physical_temporal_error',begin)
            part=body[begin:end]
            diagnostic_marker='        if (any(full%macropore%icp_bottom_domain /= half%macropore%icp_bottom_domain)) return';assert part.count(diagnostic_marker)==1
            part=part.replace(diagnostic_marker,"        if (any(full%macropore%icp_bottom_domain /= half%macropore%icp_bottom_domain))then\n          write(*,*)'ANDELST_TEMPORAL_TOPOLOGY ',full%macropore%icp_bottom_domain,half%macropore%icp_bottom_domain\n          return\n        endif")
            diagnostic_marker='            value=huge(0d0);return';target='          if(full%rutter%accepted_until()/=half%rutter%accepted_until())then\n'+diagnostic_marker
            assert part.count(target)==1
            part=part.replace(target,"          if(full%rutter%accepted_until()/=half%rutter%accepted_until())then\n            write(*,*)'ANDELST_TEMPORAL_SOURCE ',full%rutter%accepted_until(),half%rutter%accepted_until()\n"+diagnostic_marker)
            diagnostic_marker='        if (self%solute_state_layout_id == FMR_SOLUTE_STATE_LAYOUT_MOBILE_DISSOLVED_MACROPORE) then';assert part.count(diagnostic_marker)==1
            part=part.replace(diagnostic_marker,"""        block
          integer::node
          node=maxloc(abs(full%pressure_head-half%pressure_head),dim=1)
          write(*,*)'ANDELST_TEMPORAL_COMPONENT ',value,node,full%pressure_head(node),half%pressure_head(node), &
            full%water_content(node),half%water_content(node),full%ponding_depth,half%ponding_depth, &
            full%groundwater_level,half%groundwater_level,maxval(abs(full%macropore%water_domain_cp-half%macropore%water_domain_cp))
          if(size(full%pressure_head)==112)then
            write(*,*)'ANDELST_TEMPORAL_GWL_FULL ',full%pressure_head(18:36)
            write(*,*)'ANDELST_TEMPORAL_GWL_HALF ',half%pressure_head(18:36)
          endif
        end block
"""+diagnostic_marker)
            body=body[:begin]+part+body[end:]
            source=build/Path(label).name;source.write_text(body)
            result['temporal_diagnostic']='IO-only existing actual full/half macro temporal metric, no extra physical evaluation or option change.'
        if a.diagnose_perched_fd and label=='src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90':
            assert a.continuation_origin and a.macro_hydraulic_profile and a.macro_hydraulic_profile.startswith(('manual-gradient','surface-connected','wet-wall'))
            origin=a.continuation_origin.read_bytes();head24=struct.unpack_from('<d',origin,(26+23)*8)[0]
            marker='    if(.not.derivative%valid)return';assert body.count(marker)==1
            fd_probe='''
    if(size(pressure_head)==112.and.self%step_duration>1.99d-3)then
      if(pressure_head(24)==ORIGIN_HEAD24)then
        block
          type(macropore_exchange_derivative_result_t)::test_derivative
          type(ppa_wu05a16_inner_macropore_provider_t)::fd_provider
          type(macropore_rate_bundle_request_t)::fd_request
          type(macropore_rate_bundle_result_t)::fd_plus,fd_minus
          type(matrix_saturated_zone_view_t)::fd_view
          type(soil_water_physical_state_t)::fd_matrix
          real(real64)::hp(112),hm(112),wp(112),wm(112),fd(112),predicted(112),epsilon_fd,maximum_error
          integer::column_fd,scale_fd,fd_index
          integer,parameter::fd_columns(FD_COLUMN_COUNT)=[FD_COLUMN_LIST]
          logical::fd_ok
          call evaluate_macropore_exchange_derivative(request,rates,capacity,test_derivative,.true.)
          if(.not.test_derivative%valid)error stop 'perched FD candidate derivative unavailable'
          write(*,*)'ANDELST_PERCHED_FD_HEADS ',pressure_head(24:27)
          write(*,*)'ANDELST_PERCHED_FD_FLAGS ',request%interflow_sat%matrix_top_saturated_node, &
            request%interflow_sat%matrix_bottom_saturated_node,request%interflow_sat%matrix_partial_top_active, &
            rates%limiter%inflow_fraction,rates%limiter%outflow_fraction
          do fd_index=1,size(fd_columns)
            column_fd=fd_columns(fd_index)
            if(abs(pressure_head(column_fd))<=1d-2)error stop 'FD requires a fixed constitutive branch away from zero'
            do scale_fd=1,2
              epsilon_fd=1d-3/real(10**(scale_fd-1),real64)
              hp=pressure_head;hm=pressure_head;hp(column_fd)=hp(column_fd)+epsilon_fd;hm(column_fd)=hm(column_fd)-epsilon_fd
              wp=water_content;wm=water_content
              if(pressure_head(column_fd)<0d0)then
                wp(column_fd)=wp(column_fd)+capacity(column_fd)*epsilon_fd
                wm(column_fd)=wm(column_fd)-capacity(column_fd)*epsilon_fd
              endif
              fd_provider=self
              if(column_fd==1.and.self%rate_template%perched_surface_connection) &
                fd_provider%candidate_ponding_depth=self%candidate_ponding_depth+ &
                  epsilon_fd*self%candidate_pond_head_derivative
              call evaluate_current_rates(fd_provider,hp,wp,fd_request,fd_plus,fd_view,fd_matrix,fd_ok)
              if(.not.fd_ok)error stop 'positive perched FD rate unavailable'
              fd_provider=self
              if(column_fd==1.and.self%rate_template%perched_surface_connection) &
                fd_provider%candidate_ponding_depth=self%candidate_ponding_depth- &
                  epsilon_fd*self%candidate_pond_head_derivative
              call evaluate_current_rates(fd_provider,hm,wm,fd_request,fd_minus,fd_view,fd_matrix,fd_ok)
              if(.not.fd_ok)error stop 'negative perched FD rate unavailable'
              fd=sum(fd_plus%qexc_to_matrix_rate-fd_minus%qexc_to_matrix_rate,dim=1)/(2d0*epsilon_fd)
              predicted=0d0;predicted(column_fd)=test_derivative%total_dqdh_node(column_fd)
              if(allocated(test_derivative%storage_left))then
                predicted(column_fd)=predicted(column_fd)+test_derivative%storage_diagonal_restore(column_fd)
                predicted=predicted-matmul(test_derivative%storage_left,test_derivative%storage_right(column_fd,:))
              endif
              maximum_error=maxval(abs(fd-predicted))
              write(*,*)'ANDELST_PERCHED_FD ',column_fd,epsilon_fd,fd(column_fd),predicted(column_fd), &
                maximum_error,maxval(abs(fd)),derivative%total_dqdh_node(column_fd)
            enddo
          enddo
        end block
      endif
    endif
'''.replace('ORIGIN_HEAD24',format(head24,'.17e').replace('e','d')).replace('FD_COLUMN_COUNT',str(len(a.perched_fd_columns))).replace('FD_COLUMN_LIST',','.join(map(str,a.perched_fd_columns)))
            if a.perched_fd_iterations:fd_probe=fd_probe.replace('if(pressure_head(24)=='+format(head24,'.17e').replace('e','d')+')then','if(.true.)then')
            body=body.replace(marker,marker+fd_probe,1);source=build/Path(label).name;source.write_text(body)
            result['perched_FD_diagnostic']=dict(origin_sha256=sha(a.continuation_origin),origin_head24=head24,columns=a.perched_fd_columns,epsilons=[.001,.0001],extra_rate_evaluations_per_observation=4*len(a.perched_fd_columns),
              candidate_pond_tangent='Corrected profile column1also follows the explicit current dynamic-top pond tangent on a private copied provider; actual provider never mutated.',scope='Actual columns on their constitutive tangent dtheta=C*dh (exact constant theta for positive heads), complete macro exchange vector. Existing proposed perched tangent versus currently disabled tangent, no numerical option activation.')
        if a.diagnose_surface and label=='src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90':
            marker='    if(.not.derivative%valid)return';assert body.count(marker)==1
            body=body.replace(marker,marker+'''
    if(size(pressure_head)==112)then
      write(*,*)'ANDELST_SURFACE_MACRO ',self%step_duration,pressure_head(1:3), &
        request%interflow_sat%matrix_top_saturated_node,request%interflow_sat%matrix_bottom_saturated_node, &
        request%interflow_sat%matrix_level,self%candidate_pond_lateral_cm, &
        sum(rates%qexc_to_matrix_rate(:,1)),derivative%total_dqdh_node(1), &
        sum(request%limiter%potential_top_vertical_cm),sum(request%limiter%potential_top_lateral_cm)
      write(*,*)'ANDELST_SURFACE_LIMITS ',rates%limiter%inflow_fraction,rates%limiter%outflow_fraction
    endif
''',1)
            source=build/Path(label).name;source.write_text(body)
            result['surface_diagnostic']='IO-only current raw derivative/provider request and stock flags; no extra rate evaluation or state writes.'
        if a.diagnose_near_equilibrium and label=='src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90':
            marker='    ok=rates%valid\n    if(.not.ok)return';assert body.count(marker)==1
            body=body.replace(marker,marker+"""
    if(n==112.and.self%step_duration<1.5d-4)then
      block
        integer::id_diag
        do id_diag=1,self%accepted_macro%num_domains
          write(*,*)'ANDELST_EQUILIBRIUM_OPERATOR ',self%step_duration,pressure_head(73),id_diag, &
            request%matrix_sat%macro_reference_level(id_diag)-request%matrix_sat%z(73)-request%matrix_sat%matrix_head(73), &
            request%interflow_sat%macro_reference_level(id_diag)-request%interflow_sat%z(73)-request%interflow_sat%matrix_head(73), &
            rates%qout_sat_rate(id_diag,73),rates%qin_matrix_sat_rate(id_diag,73),rates%qin_interflow_rate(id_diag,73), &
            rates%qout_unsat_rate(id_diag,73),rates%limiter%inflow_fraction(id_diag),rates%limiter%outflow_fraction(id_diag)
        enddo
      end block
    endif
""",1)
            source=build/Path(label).name;source.write_text(body)
            result['near_equilibrium_diagnostic']='IO-only existing node73saturated branch, head differences and limited exchange. No extra evaluations/state updates.'
        if a.diagnose_entry and label=='src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90':
            assert a.continuation_origin
            marker='    ok=rates%valid\n    if(.not.ok)return'
            assert body.count(marker)==1
            body=body.replace(marker,marker+'''
    if(n==112)then
      if(abs(pressure_head(48)-request%unsaturated%entry_head(48))<.01d0)then
        block
          integer::entry_domain
          write(*,*)'ANDELST_ENTRY_STATE ',self%step_duration,pressure_head(48),request%unsaturated%entry_head(48), &
            water_content(48),request%unsaturated%sorptivity%theta_s(48),request%unsaturated%conductivity(48), &
            sum(rates%qexc_to_matrix_rate(:,48)),geometry_current%dynamic_volume_cp(48)
          do entry_domain=1,self%accepted_macro%num_domains
            write(*,*)'ANDELST_ENTRY_DOMAIN ',entry_domain,request%unsaturated%groundwater_level_domain(entry_domain), &
              request%unsaturated%elevation(48),self%accepted_macro%water_domain_cp(entry_domain,48), &
              rates%unsaturated%sorptivity_amount_cm(entry_domain,48)/self%step_duration, &
              rates%unsaturated%darcy_amount_cm(entry_domain,48)/self%step_duration, &
              rates%limiter%outflow_fraction(entry_domain),rates%qout_unsat_rate(entry_domain,48), &
              rates%qout_sat_rate(entry_domain,48),rates%qin_matrix_sat_rate(entry_domain,48), &
              rates%qin_interflow_rate(entry_domain,48)
          enddo
        end block
      endif
    endif
''',1)
            source=build/Path(label).name;source.write_text(body)
            result['entry_diagnostic_instrumentation']='IO-only live node48potential/limit/geometry contributions; unchanged source law and public module bytes required.'
        if a.diagnose_mass and label=='src/transaction/mod_transaction_reference.f90':
            marker='      temporal_ok = terr <= policy%temporal_tolerance';assert body.count(marker)==1
            body=body.replace(marker,marker+'''
      write(*,*)'ANDELST_TRANSACTION_MASS ',attempt_dt,storage0,storage_full,storage_half, &
        full_mass_residual,half_mass_residual,policy%mass_tolerance,full_missing_mask,accepted_missing_mask, &
        full_outcome%mass_accounting_complete,half1_outcome%mass_accounting_complete,half2_outcome%mass_accounting_complete
      write(*,*)'ANDELST_TRANSACTION_FLUX ',full_outcome%mass_in,full_outcome%mass_out, &
        half1_outcome%mass_in,half1_outcome%mass_out,half2_outcome%mass_in,half2_outcome%mass_out
      write(*,*)'ANDELST_TRANSACTION_TEMPORAL ',attempt_dt,terr,policy%temporal_tolerance
''',1)
            source=build/Path(label).name;source.write_text(body)
            result['mass_diagnostic']='IO-only existing full/half inventories and external flux amounts, masks and unchanged tolerance.'
        if a.diagnose_work and label=='src/runtime/mod_fmr_serialized_multiswap_runtime.f90':
            marker='      observation = backend%observation()';assert body.count(marker)==1
            body=body.replace(marker,marker+'''
      block
        integer::work_i
        write(*,*)'ANDELST_WORK_TRANSACTION ',kernel_diag%attempts,kernel_diag%retries,kernel_diag%accepted_substeps, &
          kernel_diag%solver_rejections,kernel_diag%temporal_rejections,kernel_diag%mass_rejections, &
          kernel_diag%headcalc_calls,kernel_diag%nonlinear_iterations,kernel_diag%backtracking_attempts
        if(observation%accepted_water_flux_trace_available)then
          do work_i=1,size(observation%accepted_water_flux_substeps)
            associate(a=>observation%accepted_water_flux_substeps(work_i))
              write(*,*)'ANDELST_WORK_ACCEPTED ',work_i,a%t0,a%t1,sum(a%macropore_matrix_exchange)
            end associate
          enddo
        endif
      end block
''',1)
            source=build/Path(label).name;source.write_text(body)
            result['work_diagnostic_instrumentation']='IO-only existing kernel counters and accepted trace, no additional model evaluation; public module and native endpoint must stay exact.'
        if a.diagnose_drainage and label=='src/runtime/mod_fmr_serialized_multiswap_runtime.f90':
            marker='      observation = backend%observation()';assert body.count(marker)==1
            body=body.replace(marker,marker+'''
      block
        integer::dr_i
        real(real64)::dr_sum,dr_amount,dr_h,dr_partition
        dr_sum=0d0
        write(*,*)'ANDELST_DRAINAGE_OBSERVER ',observation%drainage_response_active, &
          observation%drainage_response_mass_accounted_in_trial,observation%accepted_water_flux_trace_available, &
          observation%drainage_response_window_exchange_available,observation%drainage_response_evaluations
        if(observation%accepted_water_flux_trace_available)then
          do dr_i=1,size(observation%accepted_water_flux_substeps)
            associate(a=>observation%accepted_water_flux_substeps(dr_i))
              dr_h=a%t1-a%t0;dr_amount=dr_h*sum(a%drainage_sink)
              dr_sum=dr_sum+dr_amount
              dr_partition=sum(a%drainage_sink_by_level)-sum(a%drainage_sink)
              write(*,*)'ANDELST_ACTIVE_DRAIN_TRACE ',a%t0,a%t1,sum(a%drainage_sink),dr_amount,dr_partition
            end associate
          enddo
        endif
        write(*,*)'ANDELST_DRAIN_LEDGER ',dr_sum,observation%drainage_response_window_signed_exchange_native, &
          observation%solver_equation_residual_available,observation%solver_equation_residual,parameters%compartment_balance_tolerance
      end block
''',1)
            source=build/Path(label).name;source.write_text(body)
            result['drainage_diagnostic_instrumentation']='IO-only accepted observation; public module bytes must remain exact; native endpoint must match uninstrumented accepted own continuation.'
        if a.bootstrap_reference and label==probe:
            for marker in ('OPTIONAL_BOOTSTRAP_IMPORTS','OPTIONAL_BOOTSTRAP_CALL','OPTIONAL_BOOTSTRAP_PROBE'):assert body.count(marker)==1
            body=body.replace('  ! OPTIONAL_BOOTSTRAP_IMPORTS','  use mod_fmr_production_application_bootstrap\n  use mod_fmr_serialized_multiswap_runtime,only:fmr_serialized_column_result_t')
            body=body.replace('  ! OPTIONAL_BOOTSTRAP_CALL',"  if(trim(application_route)=='matrix-retry')then\n    call qualify_matrix_reject_retry()\n    stop\n  endif\n  if(trim(application_route)=='bootstrap')then\n    call require(day_boundary,'selected production bootstrap scope')\n    call qualify_production_bootstrap()\n    stop\n  endif")
            component_marker="  if(trim(application_route)=='matrix-retry')then"
            assert body.count(component_marker)==1
            body=body.replace(component_marker,"  if(trim(application_route)=='perched-bottom-contract')then\n    call qualify_perched_bottom_contract()\n    stop\n  endif\n"+component_marker,1)
            body=body.replace(component_marker,"  if(trim(application_route)=='groundwater-drainage-contract')then\n    call qualify_groundwater_drainage_contract()\n    stop\n  endif\n"+component_marker,1)
            body=body.replace(component_marker,"  if(trim(application_route)=='local-phase-limit-contract')then\n    call qualify_local_phase_limit_contract()\n    stop\n  endif\n"+component_marker,1)
            body=body.replace('  ! OPTIONAL_BOOTSTRAP_PROBE',(ROOT/'tests/macro_core/andelst_bootstrap_probe.inc').read_text()+'\n'+(ROOT/'tests/macro_core/perched_bottom_contract.inc').read_text()+'\n'+(ROOT/'tests/macro_core/groundwater_drainage_contract.inc').read_text())
            source=build/Path(label).name;source.write_text(body)
        if 'object' in old:assert sha(old['object'])==old['object_sha256']
        if a.diagnose_admission and label.endswith('/mod_fmr_serialized_reference_backend.f90'):
            lines=body.splitlines();generated=[];inside=False;pending=False
            for lineno,line in enumerate(lines,1):
                if 'logical function fmr_serialized_execution_admitted(' in line:inside=True
                if 'result%status = KERNEL_STATUS_NOT_ADMITTED' in line:
                    generated.append("    write(*,*)'ANDELST_ADMISSION_RETURN ',"+str(lineno))
                if line.strip().lower().startswith('call reject_backend_trial('):
                    generated.append("    write(*,*)'ANDELST_ADMISSION_CALL ',"+str(lineno))
                generated.append(line)
                if inside:
                    s=line.strip().lower()
                    if s.startswith(('ok =','ok=')):pending=True
                    if pending and not s.endswith('&'):
                        generated.append("    write(*,*)'ANDELST_ADMISSION_PREDICATE ',"+str(lineno)+',ok')
                        pending=False
                if 'end function fmr_serialized_execution_admitted' in line:inside=False
            body='\n'.join(generated)+'\n';source=build/Path(label).name;source.write_text(body)
        if a.diagnose and label.endswith('/headcalc.f90'):
            marker='!     save sump voor next iteration'
            assert body.count(marker)==1
            body=body.replace(marker,"""
      block
        integer::iw
        iw=maxloc(abs(fsi_ws%residual(1:NN)),dim=1)
        if(solver_numbit<=5.or.solver_numbit==MaxIt1)then
          write(*,*)'ANDELST_NEWTON ',dt,solver_numbit,iw,Fmax,sum1, &
            state%h(iw),state%h(iw)-fsi_ws%old_head(iw),fsi_ws%source(iw),fsi_ws%sink(iw), &
            root_sink_term(iw),fsi_ws%provider_water_content_increment(iw)*matrix_fraction(iw)*grid_dz(iw)/dt
        endif
      end block
"""+marker)
            source=build/'headcalc.f90';source.write_text(body)
        if a.diagnose_surface and label.endswith('/headcalc.f90'):
            marker='      call jacobian_F()';assert body.count(marker)==1
            body=body.replace(marker,marker+'''
      if(NN==112.and.(solver_numbit<=5.or.solver_numbit==MaxIt1))then
        write(*,*)'ANDELST_SURFACE_J ',dt,solver_numbit,state%h(1:3),state%pond,state%pondm1, &
          state%hsurf,state%qtop,state%ftoph,fsi_ws%residual(1),fsi_ws%dfdh_main(1), &
          fsi_ws%dfdh_lower(1),provider_dynamic_top_result%regime, &
          provider_dynamic_top_result%surface_head_dpressure_head_top, &
          provider_dynamic_top_result%macropore_pond_requested_lateral_cm
      endif
''',1)
            source=build/'headcalc.f90';source.write_text(body)
        if label.endswith('science03_fmr_material_stubs.f90'):
            body=body.replace('integer, parameter :: numnod = 2','integer, parameter :: numnod = 112').replace('integer, parameter :: macp = 4','integer, parameter :: macp = 112')
            for name,key in [('z','z'),('dz','dz'),('disnod','distance')]:
                body=re.sub(r'(real\(8\), parameter :: '+name+r'\([^\n]*?\) = )[^\n]+',lambda m:m[1]+'['+','.join(format(v,'.17e').replace('e','d') for v in data[key])+']',body)
            source=build/Path(label).name;source.write_text(body)
        modules=[x.lower() for x in dep.MODULE_RE.findall(body)];imports={x.lower() for x in dep.USE_RE.findall(body)}
        if sha(source)!=old.get('source_sha256') or imports&changed:
            snapshot=build/Path(label).name
            if source!=snapshot:snapshot.write_bytes(source.read_bytes())
            obj=build/(str(i).zfill(3)+'-'+source.stem+'.o')
            # Compiler-only bound for the large backend/bootstrap/caller units.
            # Every model route below retains its independent hard20s bound.
            limit=60 if any(x in label for x in ('serialized_reference_backend','production_application_bootstrap','andelst_initial_case')) else 20
            try:c=command([FC,*flags,'-c',snapshot,'-o',obj],build,limit)
            except subprocess.TimeoutExpired as e:
                result['compile_censor']=dict(source=label,compiled_snapshot=str(snapshot),source_sha256=sha(snapshot),argv=[str(x) for x in e.cmd],limit_seconds=limit,stdout=str(e.stdout),stderr=str(e.stderr))
                persist();return
            row=dict(source=label,source_sha256=sha(snapshot),compiled_snapshot=str(snapshot),compile=c,recompiled=True)
            result['objects'].append(row);persist();assert c['returncode']==0,c
            row.update(object=str(obj),object_sha256=sha(obj),modules={})
            for name in modules:
                before=next((x/(name+'.mod') for x in includes if (x/(name+'.mod')).exists()),None);after=build/(name+'.mod')
                row['modules'][name]=dict(before=sha(before) if before else None,after=sha(after),exact=before is not None and sha(before)==sha(after))
                if before is None or sha(before)!=sha(after):changed.add(name)
                if a.diagnose_drainage and label=='src/runtime/mod_fmr_serialized_multiswap_runtime.f90':assert before is not None and sha(before)==sha(after)
                if a.diagnose_work and label=='src/runtime/mod_fmr_serialized_multiswap_runtime.f90':assert before is not None and sha(before)==sha(after)
                if a.diagnose_mass and label=='src/transaction/mod_transaction_reference.f90':assert before is not None and sha(before)==sha(after)
                if a.diagnose_entry and label=='src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90':assert before is not None and sha(before)==sha(after)
                if (a.diagnose_perched_fd or a.diagnose_surface)and label=='src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90':assert before is not None and sha(before)==sha(after)
        else:result['objects'].append(dict(old,recompiled=False))
    exe=build/'andelst.exe';rsp=build/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[x['object'] for x in result['objects']],'-o',exe]))
    c=command([FC,'@'+str(rsp)],build);result['link']=c;persist();assert c['returncode']==0,c
    result.update(build_complete=True,flags=flags,executable=str(exe),executable_sha256=sha(exe),changed_public_modules=sorted(changed));persist()
    if a.build_only:
        result.update(build_complete=True,complete=False,scope='Compiler/source/object/module-coherent build only; no native scientific qualification.')
        persist();(build/'build.json').write_text(json.dumps(result,indent=2)+'\n');return
    modes=('mapping','original-direct','original-cold','original-small','original-retry','original-split-write','original-split-read') if a.original_criteria else ('mapping','direct','cold')
    if a.qualify_first_window:
        assert a.surface_context and a.original_criteria and not a.verify_surface_runtime
        modes=('mapping','forcing-window','forcing-window-cold')
        result['scope']='First original detailed rain/ET forcing window only; original initial112cell5domain state; no full day/period qualification'
        if a.qualify_rain_transition:
            modes=('mapping','forcing-window-transition','forcing-window-transition-cold')
            result['scope']='First original dry source window then actual rain onset for one DTMAX, before day event; own accepted cold continuation; ordinary drain still initial explicit zero'
        if a.qualify_day_boundary:
            modes=('mapping','forcing-window-day','forcing-window-day-cold')
            result['scope']='Original water-only first day plus one DTMAX after fixed-crop/weather boundary; own accepted boundary cold continuation; no full thermal/period equivalence'
        if a.bootstrap_reference:
            modes=('mapping','forcing-window-day')
            result['scope']='Existing production bootstrap full first original water-only day and fixed-crop boundary versus exact already-qualified kernel/native outputs; no production native import claim'
        if a.bootstrap_cold_only:
            modes=('forcing-window-day-cold',)
            result['scope']='Own accepted native day-boundary import into existing production bootstrap, preserved revision/process memory and one actual next-day DTMAX; typed-owner mismatches refuse before application publication'
            (out/'day-boundary-checkpoint.bin').write_bytes((a.bootstrap_reference/'day-boundary-checkpoint.bin').read_bytes())
        if a.qualify_next_day:
            modes=('forcing-window-day-cold-next','forcing-window-day-cold-next2')
            result['scope']='Next original water-only day1to2plusoneDTMAX, actual multiple rain windows and day2fixed crop/ET; own native day2continuation; independent owned canopy/pond/matrix/macro period inventory'
            (out/'day-boundary-checkpoint.bin').write_bytes((a.bootstrap_reference/'day-boundary-checkpoint.bin').read_bytes())
            if a.next_day_cold_reference:
                modes=('forcing-window-day-cold-next2',)
                (out/'next-day-checkpoint.bin').write_bytes((a.next_day_cold_reference/next_reference_name).read_bytes())
            if a.continuation_origin:
                assert a.trajectory_end is not None and a.next_day_cold_reference
                native=a.continuation_origin.read_bytes();assert zlib.crc32(native[:-4])==struct.unpack('<I',native[-4:])[0]
                origin_time=struct.unpack_from('<d',native,11*8)[0];assert 2<=origin_time<a.trajectory_end
                (out/'next-day-checkpoint.bin').write_bytes(native)
                result['isolated_continuation_origin']=dict(path=str(a.continuation_origin),sha256=sha(a.continuation_origin),clock_days=origin_time)
    if a.root_context:
        assert sha(a.root_context)==request['root_context']['sha256']
        result['root_context_sha256']=sha(a.root_context)
    if a.surface_context:
        assert a.root_context and a.original_case
        assert sha(a.surface_context)==request['demand_context']['sha256']
        result['surface_context_sha256']=sha(a.surface_context)
        result['application_input_hashes']={str(a.original_case/name):sha(a.original_case/name) for name in ('swap.swp','andelst_rain.998','andelst_rain.999')}
    if a.qualify_canopy_endpoint:result['scope']='Explicit positive canopy-management endpoint at day1 on source-backed original soil/forcing context; process verification, not original historical trajectory.'
    for mode in modes:
        capsule=out/('split-checkpoint.bin' if 'split-' in mode else ('initial-native.bin' if mode in ('direct','cold','original-direct','original-cold') else mode+'-initial.bin'))
        if a.qualify_first_window:capsule=out/'initial-native.bin'
        if a.qualify_rain_transition:capsule=out/'dry-window-checkpoint.bin'
        if a.qualify_day_boundary:capsule=out/'day-boundary-checkpoint.bin'
        if a.qualify_next_day and mode.endswith('next2'):capsule=out/'next-day-checkpoint.bin'
        extra=[a.root_context] if a.root_context else []
        if a.surface_context:extra+=[a.surface_context,a.original_case/'andelst_rain.998',a.original_case/'andelst_rain.999']
        if a.verify_surface_runtime:extra+=[a.verify_surface_runtime]
        if a.qualify_first_window:
            assert sha(a.original_case/'swap.swp')=='c87ef0f8561f90277a2ae22f74fd12e050e4cafb26cb3b475768a737c76c059b'
            text=(a.original_case/'swap.swp').read_text()
            maximum=float(re.search(r'^\s*DTMAX\s*=\s*([^\s!]+)',text,re.M|re.I)[1])
            extra+=['',format(maximum,'.17g')]
            if a.allocate_interval_mass:extra+=['allocate']
            if a.original_drainage:extra+=[drainage_packet]
            elif a.require_groundwater_consistency:extra+=['']
            if a.require_groundwater_consistency:extra+=['groundwater']
            if a.rain_retry_control:extra+=[a.rain_retry_control]
            if a.qualify_day_boundary:extra+=['',out/'crop-context.bin',a.original_case/'andelst_meteo',out/'cauchy-context.bin']
            if a.bootstrap_reference:extra+=['matrix-retry' if a.qualify_matrix_retry else 'bootstrap']
            if a.qualify_next_day:extra+=['','next-day',out/'next-day-checkpoint.bin']
            if a.trajectory_end is not None:extra+=[out/'calendar-context.bin',out/'second-crop-context.bin',format(a.trajectory_end,'.17g')]
            if a.continuation_origin:extra+=[format(origin_time,'.17g')]
            if a.macro_hydraulic_profile and a.macro_hydraulic_profile.endswith('-initial'):extra+=['','','',out/'calendar-context.bin',out/'second-crop-context.bin','','',a.macro_hydraulic_profile]
            elif a.macro_hydraulic_profile:extra+=[a.macro_hydraulic_profile]
            if a.perched_jacobian:
                assert a.macro_hydraulic_profile and a.qualify_day_boundary
                extra+=['perched-jacobian']
            if a.origin_aware_rain_clock:
                assert a.macro_hydraulic_profile and a.perched_jacobian
                extra+=['origin-aware-rain-clock']
            if a.core_residual_budget:
                assert a.origin_aware_rain_clock and a.perched_jacobian
                extra+=['core-residual-budget']
            if a.qualify_canopy_endpoint or a.harvest_endpoints:
                assert a.core_residual_budget and a.origin_aware_rain_clock
                extra+=['canopy-endpoint-control'if a.qualify_canopy_endpoint else'harvest-endpoints']
            if a.matrix_phase:extra+=['',a.matrix_phase]
            result['original_maximum_outer_step_days']=maximum
        try:c=command([exe,packet,rhs,mode,out/(mode+'-final.bin'),capsule,*extra],out,20)
        except subprocess.TimeoutExpired as e:
            c=dict(returncode=None,censored=True,limit_seconds=20,stdout=str(e.stdout),stderr=str(e.stderr))
            for label,content in [('stdout',e.stdout),('stderr',e.stderr)]:
                path=out/(mode+'-censored-'+label+'.bin');path.write_bytes(content if isinstance(content,bytes) else (content or '').encode())
                c[label+'_exact_bytes_sha256']=sha(path)
        result['runs'][mode]=c;persist();print(a.opt,mode,c['returncode'],c.get('stdout','')[-2200:],c.get('stderr','')[-2200:],flush=True)
        if c['returncode']!=0:
            result.update(outcome='CENSORED_WALL_20'if c.get('censored')else'MODEL_REFUSAL',failed_route=mode,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x))for x in out.glob('*.bin')});persist();return
    if a.qualify_matrix_retry:
        assert a.macro_hydraulic_profile and a.continuation_origin
        prefix=out/'forcing-window-day-cold-next2-final.bin'
        assert Path(str(prefix)+'-before.bin').read_bytes()==Path(str(prefix)+'-after.bin').read_bytes()
        assert Path(str(prefix)+'-retry.bin').read_bytes()==Path(str(prefix)+'-direct-small.bin').read_bytes()
        result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x))for x in out.glob('*.bin')});persist()
        (build/'build.json').write_text(json.dumps(result,indent=2)+'\n');return
    if a.qualify_first_window:
        direct='forcing-window-transition' if a.qualify_rain_transition else 'forcing-window'
        if a.qualify_day_boundary:direct='forcing-window-day'
        if a.bootstrap_reference:
            if a.macro_hydraulic_profile and a.macro_hydraulic_profile.endswith('-initial'):
                assert struct.unpack_from('<d',(out/'day-boundary-checkpoint.bin').read_bytes(),88)[0]==1
                assert struct.unpack_from('<d',(out/'forcing-window-day-final.bin').read_bytes(),88)[0]==1.002
                result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x))for x in out.glob('*.bin')});persist()
                (build/'build.json').write_text(json.dumps(result,indent=2)+'\n');return
            if a.qualify_next_day:
                if a.trajectory_end is not None:
                    native=(out/'forcing-window-day-cold-next2-final.bin').read_bytes()
                    assert struct.unpack_from('<d',native,11*8)[0]==a.trajectory_end
                    restored=(out/'forcing-window-day-cold-next2-final.bin-restored-initial.bin').read_bytes();origin=(out/'next-day-checkpoint.bin').read_bytes()
                    if a.macro_hydraulic_profile and a.macro_hydraulic_profile.endswith('-transfer'):
                        assert len(restored)==len(origin)
                        count=(len(origin)-4)//8;old_words=struct.unpack('<'+str(count)+'q',origin[:-4]);new_words=struct.unpack('<'+str(count)+'q',restored[:-4])
                        assert [i for i,(l,r) in enumerate(zip(old_words,new_words))if l!=r]==[3]
                        old_id,new_id=(509301,509401)if a.macro_hydraulic_profile.startswith('surface-connected')else((509201,509301)if a.macro_hydraulic_profile.startswith('manual-gradient')else(509101,509201))
                        assert (old_words[3],new_words[3])==(old_id,new_id)
                        result['explicit_parameter_identity_transition']=dict(old=old_id,new=new_id,all_other_native_words_exact=True)
                    else:assert restored==origin
                    result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')});persist()
                    (build/'build.json').write_text(json.dumps(result,indent=2)+'\n');return
                if a.next_day_cold_reference:
                    assert (out/'forcing-window-day-cold-next2-final.bin').read_bytes()==(a.next_day_cold_reference/'forcing-window-day-cold-next-final.bin').read_bytes()
                else:assert (out/'forcing-window-day-cold-next-final.bin').read_bytes()==(out/'forcing-window-day-cold-next2-final.bin').read_bytes()
                assert (out/'next-day-checkpoint.bin').read_bytes()==(out/'forcing-window-day-cold-next2-final.bin-restored-initial.bin').read_bytes()
                if not a.next_day_cold_reference:
                    control=Path(str(out/'forcing-window-day-cold-next-final.bin')+'-source-identity-control.bin').read_bytes()
                    baseline=(a.bootstrap_reference/'forcing-window-day-final.bin').read_bytes()
                    assert len(control)==len(baseline)
                    count=(len(control)-4)//8;left=struct.unpack('<'+str(count)+'q',control[:-4]);right=struct.unpack('<'+str(count)+'q',baseline[:-4])
                    difference=[i for i,(l,r) in enumerate(zip(left,right)) if l!=r]
                    assert difference==[count-18+5],difference
                    result['source_window_identity_control']=dict(only_word_index=difference[0],old_id=right[difference[0]],new_id=left[difference[0]],all_physical_and_other_memory_words_exact=True)
                if a.diagnose_drainage:
                    stdout=result['runs']['forcing-window-day-cold-next2']['stdout']
                    lines=[l.split() for l in stdout.splitlines()]
                    status=next(l for l in lines if l and l[0]=='ANDELST_DRAINAGE_OBSERVER');assert status[1:5]==['T']*4 and int(status[5])>0
                    parts=[l for l in lines if l and l[0]=='ANDELST_ACTIVE_DRAIN_TRACE'];assert parts and all(float(l[4])>0 and abs(float(l[5]))<=1e-14 for l in parts)
                    ledger=next(l for l in lines if l and l[0]=='ANDELST_DRAIN_LEDGER');assert abs(float(ledger[1])-float(ledger[2]))<=1e-14 and ledger[3]=='T' and float(ledger[4])<=float(ledger[5])
                    result['active_ordinary_drainage']=dict(accepted_substeps=len(parts),amount_cm=float(ledger[1]),ledger_cm=float(ledger[2]),equation_residual_cm_day=float(ledger[4]),local_criterion_cm_day=float(ledger[5]),native_endpoint_unchanged=True)
            elif a.bootstrap_cold_only:
                assert (out/(direct+'-cold-final.bin')).read_bytes()==(a.bootstrap_reference/(direct+'-final.bin')).read_bytes()
                assert (out/(direct+'-cold-final.bin-restored-initial.bin')).read_bytes()==(out/'day-boundary-checkpoint.bin').read_bytes()
                for control in ('wrong-lineage','wrong-clock','wrong-matrix','wrong-matrix-nan','wrong-boesten','wrong-source-history'):
                    output=out/('native-'+control+'.bin')
                    c=command([exe,packet,rhs,direct+'-cold',output,capsule,*extra,control],out,20)
                    result['runs']['native-'+control]=c;persist();assert c['returncode']==0 and 'ANDELST_BOOTSTRAP_NATIVE_REFUSAL_PASS' in c['stdout'],c
                    assert not output.exists()
                    assert Path(str(output)+'-refused-owner.bin').read_bytes()==(out/'day-boundary-checkpoint.bin').read_bytes()
            else:
                for name in ('day-boundary-checkpoint.bin','forcing-window-day-final.bin'):
                    assert (out/name).read_bytes()==(a.bootstrap_reference/name).read_bytes()
        else:assert (out/(direct+'-final.bin')).read_bytes()==(out/(direct+'-cold-final.bin')).read_bytes()
        if a.rain_retry_control=='reject':
            for mode in modes[1:]:
                assert (out/(mode+'-final.bin-rollback-before.bin')).read_bytes()==(out/(mode+'-final.bin-rollback-after.bin')).read_bytes()
        result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')});persist()
        (build/'build.json').write_text(json.dumps(result,indent=2)+'\n');return
    prefix='original-' if a.original_criteria else ''
    assert (out/(prefix+'direct-final.bin')).read_bytes()==(out/(prefix+'cold-final.bin')).read_bytes()
    if a.original_criteria:
        assert (out/'original-small-final.bin').read_bytes()==(out/'original-retry-final.bin').read_bytes()
        assert (out/'original-split-write-final.bin').read_bytes()==(out/'original-split-read-final.bin').read_bytes()
    if a.surface_context:
        original=(out/'split-checkpoint.bin').read_bytes()
        count=(len(original)-4)//8;words=list(struct.unpack('<'+str(count)+'q',original[:-4]));tail=count-18
        def floating(value):return struct.unpack('<q',struct.pack('<d',value))[0]
        changes={
          'wrong-parameter':(3,words[3]+1),'wrong-template':(15,words[15]+1),
          'wrong-forcing':(8,words[8]+1),'wrong-version':(1,2),
          'negative-boesten':(tail,floating(-1.0)),'nan-boesten':(tail,0x7ff0000000000001),
          'bad-bound-flag':(tail+10,2),'bad-irrigation-flag':(tail+17,2),
          'source-clock':(tail+9,floating(1.0)),
          'bad-source-schema':(tail+4,3),'lost-source-history':(tail+2,0),
          'canopy-over-capacity':(tail+3,floating(1.0)),
          'nan-matrix':(26,0x7ff0000000000001),
        }
        payloads={}
        for label,(index,value) in changes.items():
            w=list(words);w[index]=value;body=struct.pack('<'+str(count)+'q',*w)
            payloads[label]=body+struct.pack('<I',zlib.crc32(body))
        body=original[:-12];payloads['truncated-shape']=body+struct.pack('<I',zlib.crc32(body))
        corrupt=bytearray(original);corrupt[30]^=1;payloads['checksum']=bytes(corrupt)
        for label,body in payloads.items():
            path=out/('invalid-'+label+'.bin');path.write_bytes(body)
            c=command([exe,packet,rhs,'native-invalid',out/'must-not-exist.bin',path,*extra],out,20)
            result['runs']['native-'+label]=c;persist();assert c['returncode']==0 and 'ANDELST_NATIVE_REFUSAL_PASS' in c['stdout'],c
            assert path.read_bytes()==body
        for mode in ('native-existing','native-existing-file','native-unsupported'):
            path=out/'split-checkpoint.bin' if mode!='native-unsupported' else out/'unsupported-must-not-exist.bin'
            c=command([exe,packet,rhs,mode,out/'must-not-exist.bin',path,*extra],out,20)
            result['runs'][mode]=c;persist();assert c['returncode']==0,c
        assert (out/'split-checkpoint.bin').read_bytes()==original
        assert not (out/'unsupported-must-not-exist.bin').exists() and not (out/'must-not-exist.bin').exists()
    result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')});persist()
    (build/'build.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
