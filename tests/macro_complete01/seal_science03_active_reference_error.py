"""Assess fixed-prefix error diagnostics without repeating any trajectory."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from audit_science03_active_reference_error import OUT,RAW
from science03_original_soil import Soil
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha


def run():
    a,b=[json.loads((OUT/(opt+'-result.json')).read_text()) for opt in ('O0','O2')]
    assert a['rows']==b['rows'] and a['events']==b['events']
    routes=[json.loads((OUT/(opt+'-route.json')).read_text()) for opt in ('O0','O2')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    prior=json.loads((RECORD/'SCIENCE03_ACTIVE_REFERENCE_CYCLE_PRESERVATION.json').read_text())
    assert sha(RECORD/prior['archive'])==prior['sha256']
    source=json.loads((RAW/'O2-youngs-result.json').read_text())
    old=source['prefix'];cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    native=[]
    for opt in ('O0','O2'):
        native.append(Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1).evaluate(old['head']))
    assert native[0]==native[1]
    theta,k,cap=native[0]
    # Use exactly the native coefficient consumed by Model.range; neither
    # an inferred initial-head deficit nor a separately rounded theta range.
    soil=Soil(json.loads((SOILS/'soil-build-O2.json').read_text()),1)
    source_range=soil.coefficients()[24]
    factor=1-(1-cal['factor'])*((.405-theta)/source_range)**cal['alpha']
    darcy=.12*k*factor*(old['level']**2/2-old['head']*old['level'])
    frozen_boundary=.001*(.5-old['head'])
    times=[]
    for n in (2,4,8,16,32,64):
        d=json.loads((RAW/('refinement-'+str(n)+'.json')).read_text())
        before=[segment for step in d['steps'] for segment in step['segments'] if segment['phase']!='SATURATED']
        times.append(dict(n=n,event_time=d['events'][0]['time'],
            boundary_to_event=sum(s['integrated_boundary'] for s in before),
            exchange_to_event=sum(s['integrated_exchange'] for s in before),
            reference_at_closure=d['final']['closed_reference'],
            unsaturated_proposals=len(before)))
    event_spread=max(abs(r['time']-a['events'][0]['time']) for r in a['events'][1:])
    last_time_change=abs(times[-1]['event_time']-times[-2]['event_time'])
    q=dict(status='SELECTED_TIME_DISCRETIZATION_DOMINANT_INDICATOR_NOT_ACCURACY_QUALIFICATION',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        o0_o2_fixed_state_diagnostics_exact=True,max_diagnostic_work=max(r['queries'] for r in (a,b)),work_cap=20000,
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        old8replay_tolerance=2e-14,diagnostic_quadrature_orders=[8,16,32],
        fixed_prefix_event_comparison=a['events'],max_compared_event_shift=event_spread,
        max_first_step_exchange_change=max(abs(r['exchange_difference']) for r in a['rows']),
        max_first_step_theory_change=max(abs(r['theory_difference']) for r in a['rows']),
        refinement_to_event=times,last_two_time_refinement_shift=last_time_change,
        last_time_shift_over_max_fixed_prefix_quadrature_shift=last_time_change/event_spread,
        actual_initial_native=dict(head=old['head'],theta=theta,K=k,capacity=cap,range=source_range,
            sorption_darcy_factor=factor,intrinsic_wet_Darcy_rate=darcy,boundary_rate=frozen_boundary),
        source_explanation='The actual candidate multiplies end-state lateral/boundary rates by dt while old head is strongly negative and event head is0. These driving rates vary substantially through the step. Tiny scalar/water residuals establish algebraic closure, not time accuracy. Active common theory and new material births must also converge; merely replacing event localization cannot repair within-step rate history.',
        inference='For this fixed prefix, observed time refinement shifts exceed tested fixed-prefix quadrature shifts by more than55. This indicates dominant time discretization error in this discriminator; it does not bound quadrature/history errors along the whole refined path.',
        limitations=['No continuous-time reference, verified accuracy tolerance or convergence order established.',
            'Higher quadrature comparison roots have no transferred interval root-count proof.',
            'Only known prefix and first-step heads replayed; entire higher-order history was not substituted.',
            'Absolute-clock translation issue is separate and remains unchanged.'],
        next_contract=dict(physical_unknowns='M(t),W(t),T_active(t),material birth theta/T/time maps, common phase event and saturated pressure',
            continuous_rates='Mdot=g*(.5-h)+J; Wdot=R-J; Tdot=(Gamma/F)*integral(S0(x)/(2*sqrt(t-birth(x))))dx; J=integral(max(Gamma*Sact(theta,T,Tbirth)/(2*sqrt(t-birth)),E(theta,K)*(z-h-x)))dx.',
            scope='Same unit static-capacity process, selected original layer1, actual retained own.5prefix, before forcing1.3. Material/support/history stay owned by same physical state; no full field model assumed.',
            gates='Source-grounded reference evaluation must handle integrable newborn age singularity and common reference feedback, locate saturation with separate stocks, and demonstrate bounded time plus wall/history error. Do not select tolerance solely to pass this prefix.',
            policy='No128route after64already18.5seconds. No increased20second route or20000work budget, no physics modification, no original field-period runs.'),
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False)
    assert q['last_time_shift_over_max_fixed_prefix_quadrature_shift']>55
    assert q['max_diagnostic_work']<=20000
    output=RECORD/'SCIENCE03_ACTIVE_REFERENCE_ERROR_DIAGNOSIS.json'
    output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(OUT.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(OUT).as_posix(),p)
    for name in ('audit_science03_active_reference_error.py','seal_science03_active_reference_error.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    archive=RECORD/'SCIENCE03_ACTIVE_REFERENCE_ERROR_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_ACTIVE_REFERENCE_ERROR_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['science03']['active_reference_error_diagnosis']=output.name
    status['science03']['active_reference_error_preservation']='SCIENCE03_ACTIVE_REFERENCE_ERROR_PRESERVATION.json'
    status['next_action']='Implement a bounded independent transient/reference discriminator for the exact active.5prefix under the stored continuous-rate/material contract; distinguish within-step end-rate error from wall/history quadrature before changing any operator. Keep unchanged production physics/budgets; no128time-refinement route or original field-period run. Then changing-capacity/topology/options and canonical/full-field gates.'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_compared_event_shift','last_two_time_refinement_shift','last_time_shift_over_max_fixed_prefix_quadrature_shift','max_first_step_exchange_change')}))
    print(json.dumps(receipt))


if __name__=='__main__':run()
