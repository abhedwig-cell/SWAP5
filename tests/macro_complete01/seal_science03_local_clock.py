"""Preserve local clock bounds, aligned time controls and the old startup band."""
import collections
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from audit_science03_local_clock_envelopes import RAW as LOCAL
from audit_science03_local_clock_topology import RAW as TOPOLOGY
from audit_science03_local_clock_time_panel import RAW as PANEL
from audit_science03_aligned_clock_time import RAW as ALIGNED
from audit_science03_old_young_contact import RAW as YOUNG
from audit_science03_startup_band_bounds import RAW as STARTUP
from run_science03_new_contact_reference import RAW as INDEPENDENT
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def pair(root,suffix=''):
    a,b=[load(root/(opt+suffix+'-result.json')) for opt in ('O0','O2')]
    for key in ('rows','totals_cm','startup_excess_inventory_cm','actual_last_frame_points'):
        if key in a:assert a[key]==b[key]
    assert a['work']==b['work']<=20000
    if 'host_native_unchanged' in a:assert a['host_native_unchanged'] and b['host_native_unchanged']
    return b


def run():
    local=pair(LOCAL);topology=pair(TOPOLOGY);young=pair(YOUNG);startup=pair(STARTUP)
    assert topology['cases']==32 and topology['interval_boxes']<=256
    panels=[pair(PANEL,'-'+str(order)) for order in (8,16)]
    aligned=[pair(ALIGNED,'-'+str(order)) for order in (4,8)]
    roots=(LOCAL,TOPOLOGY,PANEL,ALIGNED,YOUNG,STARTUP)
    routes=[load(p) for root in roots for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    independent=[]
    for opt in ('O0','O2'):
        source=load(LOCAL/(opt+'-result.json'))
        for index in (0,1):
            rows={r['envelope']:r for r in source['rows'] if r['index']==index}
            fine=load(INDEPENDENT/(f'{opt}-{index}-5e-13-result.json'));value,error=fine['values'][:2]
            lo,hi=[rows[label]['rate_integrals']['16'] for label in ('lower','upper')]
            assert lo<value-error<value+error<hi
            independent.append(dict(optimization=opt,index=index,lower_rate=lo,independent_rate=value,
                independent_estimated_error=error,upper_rate=hi,
                independent_result_sha256=sha(INDEPENDENT/(f'{opt}-{index}-5e-13-result.json'))))
    lower,upper=[local['totals_cm'][label]['16'] for label in ('lower','upper')]
    assert (upper-lower)/2<2e-15
    lower_start,upper_start=map(float,startup['startup_excess_inventory_cm'])
    assert 0<lower_start<upper_start and upper_start-lower_start<2e-15
    def summary(r):
        return dict(work=r['work'],lower_cm=r['totals_cm']['lower']['16'],upper_cm=r['totals_cm']['upper']['16'],
            midpoint_cm=(r['totals_cm']['lower']['16']+r['totals_cm']['upper']['16'])/2,
            age_order_eight_sixteen_change_cm=max(abs(r['totals_cm'][label]['16']-r['totals_cm'][label]['8']) for label in ('lower','upper')))
    unaligned_summaries=list(map(summary,panels));aligned_summaries=list(map(summary,aligned))
    q=dict(status='LOCAL_CLOCK_AND_ALIGNED_TIME_CONTROLS_PASSED_CONTINUOUS_OLD_STARTUP_BAND_BOUNDED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        input_native_sha256=local['source_native_sha256'],O0_O2_values_exact=True,host_native_unchanged=True,
        local_clock_profile=local['clock_profile'],
        local_clock_bound_control=dict(fixed_time_nodes=16,lower_new_excess_cm=lower,upper_new_excess_cm=upper,
            width_cm=upper-lower,midpoint_half_width_cm=(upper-lower)/2,numerical_assessor_work=local['work'],
            topology_assessor_work=topology['work'],topology_interval_boxes=topology['interval_boxes'],
            topology_cases=topology['cases'],crossing_count_distribution=dict(collections.Counter(r['crossings'] for r in topology['rows'])),
            independent_raw_history_real128_point_controls=independent,
            scope='Four local derivative blocks bound the unchanged finite common clock. All32bound age topologies are certified at the original16time points. Flux integrals have8/16Gauss controls and two independent real128 point comparisons. No outer time or continuous material qualification.'),
        late_time_panel=dict(pressure_range_cm=[0.,.1],unaligned_orders=[8,16],unaligned=unaligned_summaries,
            unaligned_midpoint_change_cm=unaligned_summaries[1]['midpoint_cm']-unaligned_summaries[0]['midpoint_cm'],
            aligned_orders_per_two_subpanels=[4,8],aligned=aligned_summaries,
            aligned_midpoint_change_cm=aligned_summaries[1]['midpoint_cm']-aligned_summaries[0]['midpoint_cm'],
            bound_contact_heads_cm=aligned[1]['endpoint_contact_head_cm'],
            scope='Split the outer pressure rule where the oldest new material reaches Phi=Darcy, independently for each clock bound. Numerical convergence discriminator only; full aligned age/outer-time topology and quadrature error remain open.'),
        continuous_old_startup=dict(frozen_node_count=young['frozen_nodes'],frozen_min_age_days=young['frozen_min_age'],
            frozen_max_Phi_Darcy_ratio=young['frozen_max_Phi_Darcy_ratio'],
            actual_age_one_e_minus_eight_ratio=young['actual_last_frame_points'][2]['ratio'],
            startup_window_days=startup['future_elapsed_extent_days'],old_material_age_extent_days=startup['old_material_age_extent_days'],
            positive_excess_inventory_cm=startup['startup_excess_inventory_cm'],bound_width_cm=startup['inventory_bound_width_cm'],
            frozen_rule_excess_cm=startup['frozen_rule_excess_on_same_window_cm'],assessor_work=startup['work'],
            derivation=startup['derivation'],
            finding='Every frozen old material node is Darcy in the initial window, but the continuous actual newest old frame has a Phi band. Its whole initial-window positive excess is enclosed between1.9531e-15and1.9834e-15cm. All other old ages are bounded Darcy during that window. This component must be retained or explicitly budgeted; the72node time-topology proof is not a continuous old-wall proof.'),
        max_route_seconds=max(r['seconds'] for r in routes),max_single_assessor_work=max([local['work'],topology['work'],young['work'],startup['work']]+[r['work'] for r in panels+aligned]),
        work_cap=20000,route_cap_seconds=20,accepted_fill_state=False,saturation_native_committed=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        next='Compose a contact-aware continuous old-wall integral for the same fixed fill interval, retaining the now-bounded initial age/time corner and the late contact cuts. Use current material age or an equivalent controlled transformation, with the original nonlinear birth reference. Combine it with the local common-clock bounds and contact-aligned new-wall time rule; qualify integrated exchange and independent water inventories before a fill/native phase commit. Charge the complete proposal once within20000work/20seconds; no pooling of these separate assessors. Then native epoch/phase, rollback/retry, time/grid/options/geometry, architecture/canonical and full required applications remain.',
        limitations=['Same selected seventh process checkpoint. No original field day66 root result or complete application.',
            'Clock derivative and startup-corner bounds are outward frozen-real statements; no formal IEEE/libm proof.',
            'The aligned outer-time rules remain numerical convergence controls. Their change is not a rigorous integration-error bound.',
            'The standalone startup corner proof does not qualify subsequent continuous old-wall material quadrature.',
            'No active/closed absorption epoch or saturated native state is committed.'])
    output=RECORD/'SCIENCE03_LOCAL_CLOCK_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for root in roots:
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+root.name+'/'+p.relative_to(root).as_posix(),p)
    names=('science03_fill_clock_profile.py','audit_science03_local_clock_envelopes.py','audit_science03_local_clock_topology.py',
        'audit_science03_local_clock_time_panel.py','science03_fill_clock_flux.py','audit_science03_aligned_clock_time.py',
        'audit_science03_old_young_contact.py','audit_science03_startup_band_bounds.py','seal_science03_local_clock.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_NEW_CLOCK_ENVELOPE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_LOCAL_CLOCK_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_LOCAL_CLOCK_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['local_clock_diagnosis']=output.name
    status['science03']['local_clock_preservation']='SCIENCE03_LOCAL_CLOCK_PRESERVATION.json'
    status['stage']='LOCAL_CLOCK_BOUNDS_AND_ALIGNED_TIME_CONTROLLED_CONTINUOUS_OLD_WALL_OPEN'
    status['current_hypothesis']='Four local bounds tighten the new clock uncertainty to1.344e-15cm at the original16time nodes. Complete bound age topology is certified there; two independent raw-history real128 rates lie strictly inside the bounds. Contact-aligned late time rules differ by9.98e-17cm across orders. The actual old startup Phi band, missed by the frozen72node rule, contributes1.9531e-15to1.9834e-15cm in the initial window with a3.02e-17cm enclosure width. Continuous old-wall integration must retain this corner and late contact cuts. No fill/native phase admission; original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_route_seconds','max_single_assessor_work')}));print(json.dumps(receipt))


if __name__=='__main__':run()
