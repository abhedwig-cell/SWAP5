"""Preserve corrected temporal integration, native qualification and fill bounds."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import zipfile
from run_science03_split_time_water import RAW as WATER
from run_science03_centered12_sources import RAW as SOURCES
from run_science03_split_time_reference import RAW as REFERENCE
from audit_science03_split_time_derivative import RAW as DERIVATIVE
from run_science03_split_time_convergence import RAW as CONVERGENCE
from audit_science03_split_time_order import RAW as ORDER
from audit_science03_fill_event_bounds import RAW as FILL
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    roots=(WATER,SOURCES,REFERENCE,DERIVATIVE,CONVERGENCE,ORDER,FILL)
    routes=[load(p) for root in roots for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r.get('seconds',0)<20 for r in routes)
    a,w=[load(WATER/(opt+'-result.json')) for opt in ('O0','O2')]
    assert a['final']==w['final'] and a['info']==w['info'] and w['status']=='SEVENTH_OWN_STEP_ACCEPTED'
    assert w['info']['work_evaluations']<=20000
    quals=[load(WATER/(opt+'-qualification.json')) for opt in ('O0','O2')]
    for r in quals:
        assert all(r[k] for k in ('refused_native_exact','direct_smaller_retry_exact','rejected_token_refused','proposal_cache_cleared','cold_own_seventh_exact'))
    assert quals[0]['retry_state']==quals[1]['retry_state'] and quals[0]['retry_info']==quals[1]['retry_info']
    source=[load(SOURCES/(opt+'-result.json')) for opt in ('O0','O2')]
    assert all(r['all_direct80digit_values_enclosed'] and r['work']<=20000 for r in source)
    kernel=Path(__file__).with_name('science03_split_time_water.py')
    assert all(r['kernel_sha256']==sha(kernel) for r in source+[a,w])
    references=[]
    for n in (8,10):
        panels=[]
        for panel in (0,1,2,3):
            x,y=[load(REFERENCE/(f'{opt}-{n}-{panel}-result.json')) for opt in ('O0','O2')]
            assert x['values']==y['values'] and x['values'][-1]<=20000;panels.append(x)
        J=sum(r['values'][1] for r in panels);B=sum(r['values'][2] for r in panels)
        dJ=J-w['info']['integrated_exchange'];dB=B-w['info']['integrated_boundary']
        references.append(dict(time_order=n,wall_order=4,exchange=J,boundary=B,difference_J=dJ,difference_B=dB,
            matrix_defect=w['info']['matrix_residual']-dJ-dB,macro_defect=w['info']['macro_residual']+dJ,
            max_panel_work=max(r['values'][-1] for r in panels)))
        assert max(abs(references[-1][k]) for k in ('matrix_defect','macro_defect'))<2e-14
    fine=[load(REFERENCE/(f'{opt}-12-2-result.json')) for opt in ('O0','O2')]
    assert fine[0]['values']==fine[1]['values'] and fine[0]['values'][-1]<=20000
    fine_change=abs(fine[0]['values'][1]-load(REFERENCE/'O2-10-2-result.json')['values'][1])
    refinement=[];states=[]
    for count in (1,2,4,8):
        x,y=[load(CONVERGENCE/(f'{opt}-{count}-result.json')) for opt in ('O0','O2')]
        assert x['final']==y['final'] and x['rows']==y['rows'] and x['max_step_work']<=20000
        refinement.append({k:y[k] for k in ('steps','max_step_work','sum_step_work','separate_final_external_inventory')})
        states.append(y['final'])
    differences={k:[abs(y[k]-x[k]) for x,y in zip(states,states[1:])] for k in ('head','matrix','macro','boundary','reference')}
    assert all(ds[2]<ds[1]<ds[0] for ds in differences.values())
    dx,dy=[load(DERIVATIVE/(opt+'-result.json')) for opt in ('O0','O2')]
    assert dx['rows']==dy['rows'] and dx['work']==dy['work']<=20000
    ox,oy=[load(ORDER/(opt+'-result.json')) for opt in ('O0','O2')]
    assert ox['Darcy_AVF']==oy['Darcy_AVF'] and ox['Darcy_RK4']==oy['Darcy_RK4'] and ox['work']<=20000
    fx,fy=[load(FILL/(opt+'-result.json')) for opt in ('O0','O2')]
    for k in ('need','boundary_rate','neutral_duration','entire_earlier_domain_event_residual_lower','upper_duration_event_residual_upper'):
        assert fx[k]==fy[k]
    assert fy['host_native_unchanged'] and fy['work']<=20000
    fill_contract=dict(status='SELECTED_INTEGRATED_FILL_EVENT_EXISTS_NOT_LOCALIZED',source='audit_science03_fill_event_bounds.py',
        source_native_sha256=fy['source_native_sha256'],old_time=fy['old_time'],old_head=fy['old_head'],
        retained_forcing='Same R=.05,g=.001,boundary head.5,C=.05,F=.95and original layer1. Current h is above h_entry, so the complete old->theta_s unsaturated path has rational retention and Ksat.',
        physical_epoch_contract='SCIENCE03_DESATURATION_MEMORY_CONTRACT.json',
        event_equation='D=F*(theta_s-theta_old); h(f) is the native inverse of theta_old+(theta_s-theta_old)*f. Bbar=g*(boundary_head-integral(h(f),f=0..1)); W_end=Wold-D+(R+Bbar)*tau. Solve D-Bbar*tau-J_integrated(tau)=0 using the actual max(Phi,Darcy) law and common nonlinear theoretical reference. No end-rate cubic is inherited.',
        neutral_duration=fy['neutral_duration'],selected_upper_duration=fy['selected_upper_duration'],
        earlier_domain_proof=fy['interpretation'],earlier_domain_lower=fy['entire_earlier_domain_event_residual_lower'],
        upper_duration_upper=fy['upper_duration_event_residual_upper'],
        growth_uniqueness_derivation='Parameterize time f=t/tau and new material birth b in[0,f]. Let q=(P*tau-D)/C>=0. For old material, tau/sqrt(age+tau*f), its common-reference gap and Darcy time amount all increase with tau. Old counter differences at tau*f and tau*b increase because x/sqrt(age+tau*x) increases with x. New theoretical production is q*sqrt(tau)*A(f), with A nondecreasing by the already proved weighted finite-source time margin. Thus new gaps and both new branch amounts q*sqrt(tau)*Phi_factor and tau*q*Darcy_factor increase. The integral of their pointwise maximum is nondecreasing. Bbar>0 makes the event residual strictly decreasing on the growth interval. Together with the two sign bounds and continuity of the integrable max law, this gives exactly one selected continuum growth-side duration root.',
        uniqueness_scope='Analytical monotonicity derivation for the selected integrated continuum wall flux with its retained finite source rule, not a certificate for an unimplemented event quadrature or rounded IEEE root count.',
        closure='At the located fill time retain all actual water/exchange/boundary inventories and physical wet-birth geometry. Close the active absorption epoch and retain its total theoretical contribution separately. Theoretical history is not a water inventory. Do not reuse the old active birth-reference deficit after a later release.',
        saturated_selected_limit='With M=F*theta_s and intrinsic E=.12*Ksat, solve h_sat=(g*boundary_head+E*z^2/2)/(g+E*z), J=E*(z^2/2-h_sat*z), B=g*(boundary_head-h_sat). Then B+J=0 and Wprime=R-J=R+B. Stocks are continuous at fill; algebraic pressure may adjust. Qualify this branch rather than extending unsaturated Phi into a full matrix.',
        native_requirements=['One exact phase owner, located event time, complete active/closed theoretical history, physical birth geometry, signed ledgers, transactional trial/accepted ownership and a new explicit codec.',
            'A release at h_sat=0 or an actual forcing event starts a new absorption activation. Existing wet material has S0_activation0and active birth-reference0; retain physical wet age separately.',
            'Do not inherit full-cycle tests from the older end-rate or reset-reference prototypes; qualify this integrated source law with own restart, true refusal and smaller retry.'],
        limitations=fy['limitations'],production_changed=False,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    contract_path=RECORD/'SCIENCE03_INTEGRATED_FILL_CONTRACT.json';contract_path.write_text(json.dumps(fill_contract,indent=2)+'\n')
    reference=oy['Darcy_RK4'][-1]['state']['matrix']
    errors=[abs(r['state']['matrix']-reference) for r in oy['Darcy_AVF']]
    q=dict(status='SELECTED_CONSTITUTIVE_TIME_CORRECTION_NATIVE_RETRY_QUALIFIED',source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        native='S3W00006',physical_law_unchanged='max(Phi,Darcy)=whole-wall Darcy+nonnegative absorption excess; same actual state, material birth maps and source reference.',
        numerical_change='Split the stock/boundary and Darcy integral at native constitutive theta seams. Use the same split Darcy8integral in predictor and full residual; integrate only the smaller absorption excess with sqrt-time4and its contact/constitutive cuts. Different unsplit time rules had introduced a spurious correction much larger than the true excess.',
        O0_O2_water_native_diagnostics_exact=True,head=w['final']['head'],time=w['final']['time'],work=w['info']['work_evaluations'],
        matrix_residual=w['info']['matrix_residual'],macro_residual=w['info']['macro_residual'],
        integrated_whole_wall_Darcy=w['info']['integrated_whole_wall_darcy'],integrated_absorption_excess=w['info']['integrated_absorption_excess'],
        whole_Darcy_moving_cut_derivative_fine_FD_max_difference=max(c['absolute_difference'] for r in dy['rows'] for c in r['controls'] if c['delta']==1e-4),
        source_preparation=source[1]['preparation'],source_direct80digit_queries=source[1]['queries'],source_all_values_enclosed=True,
        source_real128_max_difference=source[1]['real128_max_difference'],independent_split_references=references,
        reference_panel2_time10_to12_change=fine_change,max_independent_fine_physical_difference=max(abs(references[-1][k]) for k in ('difference_J','difference_B')),
        strict_budget_refusal=quals[1]['refusal'],refusal_native_exact=True,direct_smaller_retry_exact=True,
        rejected_token_refused=True,proposal_cache_cleared=True,cold_own_step_state_native_and_diagnostics_exact=True,
        conditional_time_refinement=refinement,conditional_time_refinement_differences=differences,
        time_refinement_scope='Same retained sixth-to-seventh span,1/2/4/8real own steps. Every step has its own unchanged20kbudget; a route is limited to20seconds. Sums over several physical steps are not one proposal. Decreasing differences do not prove full-period, full-prefix or spatial convergence, or asymptotic full-source order.',
        Darcy_only_negative_control=dict(matrix_errors_against_RK4_512=errors,RK4_256_to512_change=abs(oy['Darcy_RK4'][-1]['state']['matrix']-oy['Darcy_RK4'][0]['state']['matrix']),last_error_ratio=errors[-2]/errors[-1],
            scope='Isolates coarse temporal behavior; no absorption in this reference, so it is not an oracle for the full source-history operator.'),
        next_fill_contract=contract_path.name,
        max_route_seconds=max([r.get('seconds',0) for r in routes]+[load(CONVERGENCE/(f'{opt}-8-result.json'))['seconds'] for opt in ('O0','O2')]),
        max_reference_panel_work=max([r['max_panel_work'] for r in references]+[fine[0]['values'][-1]]),route_cap=20,work_cap=20000,
        limitations=['Selected static/growing unsaturated process geometry only, not the original day65/66field profile.',
            'Counter bounds concern the retained finite material source sum. No formal all-quadrature/IEEE global root-count proof.',
            'Conditional time refinement is incomplete as a global time/grid qualification. Full phase/cycle, dynamic geometry, topology, internal inflow, bounded stock/options and independent field applications remain open.',
            'Independent reference panels are separate bounded assessors, not pooled proposal work.'],
        next='Localize and independently qualify the integrated saturation-fill event specified in SCIENCE03_INTEGRATED_FILL_CONTRACT.json, using the retained seventh native state. Handle the actual max-law contact topology without assuming the previous single-cut shape near saturation. Then compose the active/closed epoch and saturated pressure branch and qualify the own native cycle. Preserve budgets and all remaining process/time/grid/architecture/canonical/day65/66/full-application gates.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    assert q['max_route_seconds']<20 and q['max_reference_panel_work']<=20000
    output=RECORD/'SCIENCE03_SPLIT_TIME_WATER_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for root in roots:
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+root.name+'/'+p.relative_to(root).as_posix(),p)
    names=('science03_continuing_water.py','science03_split_time_water.py','run_science03_centered12_sources.py',
        'run_science03_split_time_water.py','run_science03_split_time_reference.py','qualify_science03_split_time_water.py',
        'audit_science03_split_time_derivative.py','run_science03_split_time_convergence.py','audit_science03_split_time_order.py',
        'audit_science03_fill_event_bounds.py','seal_science03_split_time_water.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    for p in (contract_path,output):add('records/'+p.name,p)
    prior=load(RECORD/'SCIENCE03_CONSTITUTIVE_TIME_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_SPLIT_TIME_WATER_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_SPLIT_TIME_WATER_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['split_time_water_qualification']=output.name
    status['science03']['split_time_water_preservation']='SCIENCE03_SPLIT_TIME_WATER_PRESERVATION.json'
    status['science03']['integrated_fill_contract']=contract_path.name
    status['stage']='SELECTED_CONSTITUTIVE_TIME_CORRECTION_NATIVE_RETRY_QUALIFIED_SATURATION_OPEN'
    status['current_hypothesis']='Corrected constitutive time cuts and shared Darcy ledger qualify the selected seventh own step with independent flux/stock, O0/O2, real work refusal, direct retry and cold native. Conditional1/2/4/8step refinement decreases differences but full time/grid qualification remains open. Next integrated fill-duration root has sign bounds and a monotonicity derivation, not a localized or committed saturated phase. Original full day66 root UNKNOWN; science RouteC and no field/canonical admission.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','work','max_independent_fine_physical_difference','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
