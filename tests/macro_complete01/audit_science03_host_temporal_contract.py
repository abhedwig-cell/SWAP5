"""Source-bound native host/temporal contract and exact frozen relaxation limit.

No field solve or full nonlinear endpoint-law qualification is performed here.
The exact scalar limit distinguishes temporal stiffness from root convergence.
"""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
from run_science03_closed_fill_phase import setup,RAW as CLOSED
from run_science03 import RECORD,sha


def git(*args):return subprocess.check_output(['git',*args],text=True).strip()


def run():
    parent,_=setup('O2');filled=parent.restore((CLOSED/'O2-fill-direct.bin').read_bytes())
    files=('src/legacy/b1_10_port/headcalc.f90',
        'src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90',
        'src/runtime/mod_macropore_standard_rate_adapter.f90',
        'src/runtime/mod_macropore_single_column_runtime.f90',
        'src/runtime/mod_macropore_continuation_state.f90',
        'src/process/macropore/mod_ppa_wu05a6_sorptivity_history.f90',
        'src/process/macropore/mod_ppa_wu05a5_multi_domain_process.f90')
    contents={p:Path(p).read_text() for p in files}
    head=contents[files[0]];provider=contents[files[1]];history=contents[files[5]]
    assert 'provider_water_content_increment(i) * matrix_fraction(i) * grid_dz(i) / dt' in head
    assert 'fsi_ws%residual(1:NN)-provider_macropore_exchange(1:NN)' in head
    assert 'view_current=self%accepted_view' in provider
    assert 'self%accepted_macro,geometry_current,view_current' in provider
    assert 'theta_ref=theta_ref + request%wall_correction(ic)*request%wet_fraction(id,ic)' in history
    assert 'time=accepted_macro%absorption_time(id,ic)' in history
    c=parent.water.coefficients
    with localcontext() as ctx:
        ctx.prec=70
        z=D.from_float(filled.macro/.05);E=D.from_float(parent.E);g=D.from_float(.001);bh=D.from_float(-.5)
        F=D.from_float(.95);a=D.from_float(c[40]);ab=D.from_float(c[41]);tau=D.from_float(1/1024)
        equilibrium=(g*bh+E*z*z/2)/(g+E*z)
        capacity=F*ab/(1-a*equilibrium)**2
        relaxation=capacity/(g+E*z);rho=tau/relaxation;exact=equilibrium*(1-(-rho).exp())
        rows=[]
        for n in (1,2,4,8,16):
            r=rho/n;avf=(1-r/2)/(1+r/2);be=1/(1+r)
            h_avf=equilibrium*(1-avf**n);h_be=equilibrium*(1-be**n)
            assert 0<be<1
            rows.append(dict(steps=n,relaxation_ratio=str(r),average_linear_path_amplification=str(avf),
                backward_euler_amplification=str(be),average_linear_path_head=str(h_avf),backward_euler_head=str(h_be),
                average_linear_path_error=str(abs(h_avf-exact)),backward_euler_error=str(abs(h_be-exact))))
        assert D(rows[0]['average_linear_path_amplification'])<0
        assert D(rows[0]['average_linear_path_head'])<equilibrium<D(rows[0]['backward_euler_head'])<0
        assert all(D(x['backward_euler_error'])>D(y['backward_euler_error']) for x,y in zip(rows,rows[1:]))
        last_be=(D(rows[-2]['backward_euler_error'])/D(rows[-1]['backward_euler_error'])).ln()/D(2).ln()
        last_avf=(D(rows[-2]['average_linear_path_error'])/D(rows[-1]['average_linear_path_error'])).ln()/D(2).ln()
    canonical=git('rev-parse','origin/integration/f-ci-canonical')
    old='03ed8c1158115a7d949c5b9ab1abb551bd438af3'
    delta=git('diff','--name-status',old,canonical,'--','src','app').splitlines()
    assert not any(line.split('\t')[-1].startswith('src/') for line in delta)
    current_src_delta=git('diff','--name-only','HEAD',canonical,'--','src').splitlines()
    assert current_src_delta==['src/legacy/b1_10_port/headcalc.f90']
    proof=json.loads((RECORD/'SCIENCE03_ACTIVE_TIME_INVARIANT_DIAGNOSIS.json').read_text())
    result=dict(status='SOURCE_BOUND_HOST_TEMPORAL_CONTRACT_AND_EXACT_FROZEN_STIFF_LIMIT_ASSESSED',
        source_checkpoint=git('rev-parse','HEAD'),canonical_fetched=canonical,previous_canonical=old,
        canonical_src_app_changes_since_previous_check=delta,branch_src_difference_against_canonical=current_src_delta,
        source_identities={p:dict(filesystem_sha256=sha(p),current_git_blob=git('rev-parse','HEAD:'+p),
            canonical_git_blob=git('rev-parse',canonical+':'+p)) for p in files},
        qualified_closed_parent_native_sha256=sha(CLOSED/'O2-fill-direct.bin'),
        actual_nonlinear_large_step_head=proof['one_step_head'],
        actual_nonlinear_continuous_head_lower=proof['original_continuous_head_lower_bound'],
        native_host_findings=[
            'HeadCalc uses the accepted-to-current matrix water increment divided bydt and subtracts one provider macro exchange rate. A time-integrated macro amount must enter as amount/dt, exactly once; an endpoint scheme must use its one endpoint rate on both water ledgers.',
            'The existing inner provider prepares current matrix/geometry rates using an accepted macro storage view. Moving to common end-state macro water is a temporal/coupling change; replacing only the history updater would not implement it.',
            'The existing runtime composes macro water and updates scalar sorption history after the matrix solve. That scalar age/S0/theta_ref state cannot encode the qualified material birth distribution or distinguish physical wet age from an absorption activation.',
            'Typed ownership and provider interfaces are reusable. Experimental material history must be part of the same accepted/candidate owner, rollback and versioned native state, not an external mutable cache or a permanent second runtime.'
        ],
        exact_frozen_relaxation=dict(equation='C*h_dot=-(g+E*z)*(h-h_eq), frozen positive C,E,z; Darcy-only contact limit.',
            constitutive_linearization='C=F*dtheta/dh at frozen h_eq, rational native branch. This is a declared exact linear benchmark, not the complete evolving nonlinear/source system.',
            equilibrium_head=str(equilibrium),capacity_cm_inverse=str(capacity),relaxation_days=str(relaxation),
            horizon_days=str(tau),exact_endpoint_head=str(exact),refinement=rows,
            last_observed_backward_euler_order=str(last_be),last_observed_average_linear_path_order=str(last_avf),
            discrimination='A fully converged average-linear-path step has negative amplification when dt>2*relaxation and can cross equilibrium. Backward Euler amplification1/(1+dt/relaxation) remains positive and tends to zero. This explains a possible stiff overshoot mechanism; it is not a full nonlinear stability theorem or an attribution of original day66.'),
        temporal_direction=dict(
            candidate='COMMON_ENDPOINT_BACKWARD_EULER_WITH_ORIGINAL_NONLINEAR_MATERIAL_REFERENCE_HISTORY',
            disposition='Selected next bounded experimental temporal candidate for the existing first-order Richards host; not a full scientific RouteB adoption or production implementation.',
            equations=['M_end-M_old=dt*(matrix_face_flux_end+J_end-root_and_other_sinks_end)',
                'W_end-W_old=dt*(top_input_end-J_end-drainage_end)',
                'J_end=integral_actual_contact max(Phi(actual_age,d_end+T_end-T_birth),Darcy(h_end,W_end)) dmaterial',
                'T_birth andT_end follow the unchanged actual nonlinear theoretical source history. The state path used to approximate that history is explicit and must receive its own time/source convergence check.'],
            no_substitution='A known sqrt(age) integrated theoretical reference is not actual water. Neither averaging old point rates nor resetting history produces the endpoint law above. Newborn endpoint singularities require spatial/material integration, not evaluation of infinite point rates.',
            first_bounded_test='Use the same qualified closed parent, original selected parameters, boundary event and1/1024endpoint. Compare endpoint max-law root, stocks and temporal barrier against the existing refined integrated paths, with actual source/history, no altered physical law or caps. Qualify time/source refinement and independent oracle before a native port.',
            guarantees_not_inherited=['Global nonlinear root uniqueness','All-regime invariant preservation','Dynamic geometry history','Nonlocal GWL minimum-stock physical law','Native host/full field convergence']),
        production_admission_gates=['Selected endpoint full nonlinear max/source law and independent physical inventories',
            'Physical spatial-grid/contact/geometry and nonlocal storage-floor contract with original options',
            'Bounded source preparation/long-history representation and native physical/activation/closed-memory state',
            'Canonical composition including new daily-host/coupling changes and same-state/mass/rollback/no-macro controls',
            'Original day65/66, full481Andelst, final coldstart and independent full hydrological application'],
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        permanent_second_runtime_created=False,canonical_merged=False,full_macro_goal_achieved=False,
        source_sha256=sha(Path(__file__)))
    output=RECORD/'SCIENCE03_HOST_TEMPORAL_CONTRACT.json';output.write_text(json.dumps(result,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text());status['science03']['host_temporal_contract']=output.name
    status['stage']='SELECTED_REFINED_PERIOD_QUALIFIED_COMMON_ENDPOINT_HOST_TEMPORAL_CANDIDATE_DEFINED'
    status['next_action']=result['temporal_direction']['first_bounded_test']
    status['blockers']=['Full original day66 root remains UNKNOWN; selected conservative/refined process qualification is not an original field admission.',
        'Full production operator still needs dynamic geometry/contact and nonlocal GWL minimum-storage physical contracts, physical grid convergence, bounded native history and same-state coupling.',
        'Canonical composition, day65/66, full481Andelst, final coldstart and independent full application remain open.']
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','canonical_fetched','branch_src_difference_against_canonical')}))
    print(json.dumps(result['exact_frozen_relaxation']))


if __name__=='__main__':run()
