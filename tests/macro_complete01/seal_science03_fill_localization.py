"""Preserve nonlinear history oracle and the still-unadmitted fill localization."""
import collections
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_birth_curve_oracle import RAW as ORACLE
from run_science03_fill_duration_probe import RAW as SAMPLE
from audit_science03_fill_quadrature import RAW as REFINEMENT
from run_science03_fill_young_cut import RAW as YOUNG
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    roots=(ORACLE,SAMPLE,REFINEMENT,YOUNG)
    routes=[load(p) for root in roots for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    x,o=[load(ORACLE/(opt+'-result.json')) for opt in ('O0','O2')]
    assert x['rows']==o['rows'] and x['oracle']==o['oracle'] and o['all_direct80digit_values_enclosed']
    assert x['host_native_unchanged'] and o['host_native_unchanged'] and o['work']<=20000
    x,s=[load(SAMPLE/(opt+'-result.json')) for opt in ('O0','O2')]
    assert x['event']==s['event'] and x['trace']==s['trace'] and s['work']<=20000
    # The initial sampled control ran before the optional panel assessor API.
    # Keep and verify its exact source instead of assigning the current hash.
    with zipfile.ZipFile(SAMPLE/'before-panel-assessor-api.zip') as z:
        assert hashlib.sha256(z.read('science03_fill_duration_probe.py')).hexdigest()==s['kernel_sha256']
    x,y=[load(YOUNG/(opt+'-result.json')) for opt in ('O0','O2')]
    assert x['event']==y['event'] and x['trace']==y['trace'] and y['work']<=20000
    assert x['host_native_unchanged'] and y['host_native_unchanged']
    modes=dict(collections.Counter(r['new_contact']['mode'] for r in y['event']['rows']))
    assert modes.get('ONE_YOUNG_CUT_WITH_GLOBAL_DARCY_TAIL',0)>0 and modes.get('DIRECT_SAMPLED_UNRESOLVED_TOPOLOGY',0)>0
    refined=[]
    for level in (1,2):
        rows=[]
        for panel in (0,1,2,3):
            a,b=[load(REFINEMENT/(f'{opt}-{level}-{panel}-result.json')) for opt in ('O0','O2')]
            assert a['rows']==b['rows'] and a['work']==b['work']<=20000 and a['host_native_unchanged'] and b['host_native_unchanged']
            rows.append(b)
        refined.append(dict(level=level,wall_order=rows[0]['wall_order'],new_order=rows[0]['new_order'],time_order=rows[0]['time_order'],
            fixed_duration=rows[0]['event_duration'],old_excess=sum(r['old_partial_excess'] for r in rows),
            new_excess=sum(r['new_partial_excess'] for r in rows),max_panel_work=max(r['work'] for r in rows)))
        refined[-1]['total_excess']=refined[-1]['old_excess']+refined[-1]['new_excess']
    q=dict(status='SELECTED_FILL_DURATION_LOCALIZED_QUADRATURE_AND_PHASE_ADMISSION_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        prior_contract='SCIENCE03_INTEGRATED_FILL_CONTRACT.json',O0_O2_oracle_and_localization_values_exact=True,
        input_native_sha256=o['source_native_sha256'],host_native_unchanged=True,
        nonlinear_birth_oracle='Prepare each original accepted frame from its actual prefix using bounded centered completed-source moments and its original nonlinear partial eight-node source. Keep every physical birth map and common-reference law. No linear endpoint interpolation, epoch reset or native state substitution.',
        oracle_direct80digit_queries=len(o['rows']),oracle_all_direct80digit_values_enclosed=True,
        oracle_max_direct_float_difference=o['max_direct_float_difference'],oracle_max_direct80digit_error=o['max_direct80digit_error'],
        oracle_qualification_work=o['work'],oracle=o['oracle'],
        sampled_localization=dict(duration=s['event']['duration'],trace=s['trace'],work=s['work'],
            old_excess=s['event']['old_excess'],new_excess=s['event']['new_excess'],
            scope='Positive fixed sampled wall/birth/time quadrature root only; no continuous-flow error or phase admission.'),
        joint_quadrature_refinement_at_sampled_duration=refined,
        refinement_difference=refined[1]['total_excess']-refined[0]['total_excess'],
        young_cut_derivation='For0<alpha<=1, (d+L*a)^alpha<=d^alpha+(L*a)^alpha. Thus Phi(a)<=A/sqrt(a)+B*a^(alpha-.5). For alpha>.5 and a<=elapsed, let Q=B*elapsed^(alpha-.5). If E*(-h)>Q, every older age beyond [A/(E*(-h)-Q)]^2 is provably Darcy. A negative scaled-g derivative on the remaining young interval proves a single cut without assuming Phi decreases over the whole support. Root/flow quadrature remains numerical; late unresolved topology is explicitly retained as unqualified sampling.',
        young_cut_localization=dict(duration=y['event']['duration'],trace=y['trace'],work=y['work'],
            old_excess=y['event']['old_excess'],new_excess=y['event']['new_excess'],contact_modes=modes,
            scope='Old wall/time and two new-wall topology cases remain sampled. This is not a qualified fill state or a native phase owner.'),
        max_route_seconds=max(r['seconds'] for r in routes),max_refinement_panel_work=max(r['max_panel_work'] for r in refined),
        work_cap=20000,route_cap=20,accepted_fill_state=False,saturation_native_committed=False,
        finding='The birth-clock cost can be reduced without changing its nonlinear law. Initial pointwise sampling misses the narrow young Phi band. A whole-support tail/derivative bound resolves14of16selected time points, but the flow quadrature is not converged and the other2cases are unresolved. Do not promote either localized sampled root.',
        next='Replace the remaining unaligned old-wall/time max sampling and unresolved late new-wall topology with a bounded complete partition or controlled quadrature for this same fill duration. Qualify against refined and independent flow integrals before event/epoch/native publication. Then compose the active/closed theoretical epoch and signed saturated Darcy pressure branch, with rollback/retry and own restart. Retain the full time/grid/options/geometry/architecture/canonical/day65/66/full-application objective.',
        limitations=['Same selected seventh process native state only; no original day66 root statement.',
            'The oracle has outward frozen-real source remainder bounds and independent80digit controls, not a formal IEEE/libm proof.',
            'Joint quadrature refinement shares the equation implementation; it is a numerical discriminator, not independent full-flow verification.',
            'Each reference pressure panel is a separate bounded assessor. Its work is not pooled or relabeled as an admitted proposal.',
            'No matrix saturation event, phase/cycle, spatial/profile, option surface or full-period admission.'],
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False)
    assert abs(q['refinement_difference'])>2e-14
    output=RECORD/'SCIENCE03_FILL_LOCALIZATION_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for root in roots:
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+root.name+'/'+p.relative_to(root).as_posix(),p)
    names=('science03_birth_curve_oracle.py','run_science03_birth_curve_oracle.py','science03_fill_duration_probe.py',
        'run_science03_fill_duration_probe.py','audit_science03_fill_quadrature.py','science03_fill_young_cut.py',
        'run_science03_fill_young_cut.py','seal_science03_fill_localization.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_SPLIT_TIME_WATER_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_FILL_LOCALIZATION_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_FILL_LOCALIZATION_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['fill_localization_diagnosis']=output.name
    status['science03']['fill_localization_preservation']='SCIENCE03_FILL_LOCALIZATION_PRESERVATION.json'
    status['stage']='SELECTED_FILL_DURATION_LOCALIZED_QUADRATURE_AND_NATIVE_PHASE_OPEN'
    status['current_hypothesis']='Selected seventh step remains qualified. Its complete nonlinear old birth clocks now have bounded derived curves with49independent80digitchecks. A reduced sampled fill root is localized, and a global-tail/young-cut proof corrects missed early sorption, but flow quadrature and2late new-wall topologies remain unqualified. No fill/epoch/saturated native state has been committed. Original full day66 root UNKNOWN; science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','oracle_qualification_work','refinement_difference','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
