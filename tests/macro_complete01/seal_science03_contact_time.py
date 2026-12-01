"""Preserve complete new-age partition controls and old-time diagnosis."""
import collections
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_fill_contact_partition import RAW as CONTACT
from run_science03_new_contact_reference import RAW as REFERENCE
from audit_science03_partition_time_panel import RAW as PANEL
from audit_science03_old_contact_time import RAW as OLD
from audit_science03_old_contact_topology import RAW as TOPOLOGY
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    roots=(CONTACT,REFERENCE,PANEL,OLD,TOPOLOGY)
    routes=[load(p) for root in roots for p in root.glob('*-route.json')]
    assert routes and all(r['returncode']==0 and r['seconds']<20 for r in routes)
    pairs={root.name:[load(root/(opt+'-result.json')) for opt in ('O0','O2')] for root in (CONTACT,PANEL,OLD,TOPOLOGY)}
    for root in (CONTACT,PANEL):
        a,b=pairs[root.name];assert a['event']==b['event'] and a['work']==b['work']<=20000
        assert a['host_native_unchanged'] and b['host_native_unchanged']
    a,b=pairs[OLD.name];assert a['envelopes']==b['envelopes'] and a['work']==b['work']<=20000
    a,b=pairs[TOPOLOGY.name];assert a['rows']==b['rows'] and a['work']==b['work']<=20000 and b['interval_boxes']<=256
    contact=pairs[CONTACT.name][1];panel=pairs[PANEL.name][1];old=pairs[OLD.name][1];topology=pairs[TOPOLOGY.name][1]
    assert contact['kernel_sha256']==sha(Path(__file__).with_name('science03_fill_contact_partition.py'))
    weighted=load(REFERENCE/'weighted-controls.json');assert weighted['variants'][0]['sum_absolute_weighted_difference_cm']<2e-15
    modes=dict(collections.Counter(r['new_contact']['mode'] for r in contact['event']['rows']))
    assert modes=={'COMPLETE_NEW_AGE_PARTITION':2,'ONE_YOUNG_CUT_WITH_GLOBAL_DARCY_TAIL':14}
    lower,upper=old['envelopes'];lo=lower['integrals_cm']['12'];hi=upper['integrals_cm']['12']
    assert hi>lo and lo-old['sampled_time_four_old_excess_cm']>2e-14
    q=dict(status='COMPLETE_NEW_CONTACT_PARTITION_CONTROLLED_OLD_TIME_SAMPLING_DEFECT_IDENTIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        input_native_sha256=contact['source_native_sha256'],host_native_unchanged=True,O0_O2_values_exact=True,
        selected_sampled_duration=contact['event']['duration'],sampled_duration_work=contact['work'],contact_modes=modes,
        new_contact_derivation='Cover the whole physical square-root-age support by outward value/derivative intervals. Do not assume one crossing. Retain proven Phi and Darcy segments; omit tiny unresolved boxes only within an explicit positive-part flux quota. Bound the directed endpoint tail separately.',
        new_contact_findings=[dict(head=r['head'],segments=[s['kind'] for s in r['new_contact']['segments']],
            rate_contact_error_upper=r['new_contact']['rate_contact_error_upper']) for r in contact['event']['rows'] if r['new_contact']['mode']=='COMPLETE_NEW_AGE_PARTITION'],
        independent_new_contact=dict(method=weighted['independent_method'],weighted_controls=weighted['variants'],
            limitation='Adaptive numerical real128 reference and two tolerances; not a formal IEEE or quadrature enclosure. Only the two late nodes of the original time-order-four rule.'),
        selected_time_panel=dict(pressure_range_cm=[0.,.1],time_order=8,work=panel['work'],
            old_excess_cm=panel['event']['old_excess'],new_excess_cm=panel['event']['new_excess'],
            difference_from_time_four_old_excess_cm=panel['event']['old_excess']-contact['event']['old_excess']),
        old_time_control=dict(material_nodes=len(lower['points']),sampled_time_four_old_excess_cm=old['sampled_time_four_old_excess_cm'],
            lower_clock_envelope_integral_cm=lo,upper_clock_envelope_integral_cm=hi,envelope_difference_cm=hi-lo,
            lower_difference_from_time_four_cm=lo-old['sampled_time_four_old_excess_cm'],
            max_order_eight_twelve_difference_cm=max(abs(r['integrals_cm']['8']-r['integrals_cm']['12']) for r in old['envelopes']),
            numerical_assessor_work=old['work'],topology_assessor_work=topology['work'],topology_interval_boxes=topology['interval_boxes'],
            frozen_real_topology_cases=topology['cases'],
            derivation='For each frozen finite old material point retain its original nonlinear birth reference. Bound common T(f) between directed T(1)-tau*Lupper*(1-f) and T(1)-tau*Llower*(1-f). Integrate each positive envelope excess on its actual time cut. A separate shared interval tree proves exactly one crossing over the full deficit coordinate for both recorded floating coefficient envelopes and all72points.',
            limitation='Topology proof is separate from the numerical envelope quadrature. Continuous old material quadrature and the complete event remain unqualified. Assessor work is not pooled into an admitted proposal.'),
        max_route_seconds=max(r['seconds'] for r in routes),work_cap=20000,route_cap_seconds=20,
        endpoint_negative_control='Preserved initial failure from a square-root-age float endpoint outside the physical support. Corrected by a directed lower endpoint and a bounded physical tail; not by an invalid-age clamp.',
        accepted_fill_state=False,saturation_native_committed=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        next='Use contact-aligned time integration for the existing wall in the same fixed fill context. Retain bounded clock envelopes or an equivalent controlled common-reference evaluation. Establish material and outer-time error controls and an independent integrated inventory before admission. Fit the complete root proposal within the unchanged20000work/20second caps; separate assessor budgets are not transferable. Then qualify active/closed absorption epochs, native phase transition, rollback/retry and own restart. Full geometry/options/time/grid/architecture/canonical/day65/66/full-application gates remain open.')
    output=RECORD/'SCIENCE03_CONTACT_TIME_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for root in roots:
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+root.name+'/'+p.relative_to(root).as_posix(),p)
    names=('science03_birth_curve_oracle.py','science03_fill_duration_probe.py','science03_fill_contact_partition.py',
        'run_science03_fill_contact_partition.py','science03_new_contact_reference.f90','run_science03_new_contact_reference.py',
        'audit_science03_new_contact_reference.py','audit_science03_partition_time_panel.py','audit_science03_old_contact_time.py',
        'audit_science03_old_contact_topology.py','seal_science03_contact_time.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    for opt in ('O0','O2'):
        build=load(REFERENCE/(opt+'-build.json'));assert sha(build['executable'])==build['executable_sha256']
        assert build['source_sha256']==sha(Path(__file__).with_name('science03_new_contact_reference.f90'))
        add('native/'+opt+'/reference.exe',Path(build['executable']))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_FILL_LOCALIZATION_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_CONTACT_TIME_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_CONTACT_TIME_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['contact_time_diagnosis']=output.name
    status['science03']['contact_time_preservation']='SCIENCE03_CONTACT_TIME_PRESERVATION.json'
    status['stage']='COMPLETE_NEW_CONTACT_PARTITION_CONTROLLED_OLD_TIME_INTEGRATION_OPEN'
    status['current_hypothesis']='All16selected new age supports are classified or flux-bounded. Separate real128 controls of the two late nodes agree within7.57e-18cm weighted inventory. The old finite-wall temporal sampling misses contact cuts by at least4.93e-12cm; clock-envelope uncertainty is only1.05e-17cm in the numerical integral. Both envelope topologies are certified on the entire deficit path. No fill/native phase admission; original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','sampled_duration_work','max_route_seconds','old_time_control')}));print(json.dumps(receipt))


if __name__=='__main__':run()
