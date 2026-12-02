"""Preserve complete new-age certificates inside the own full proposal budget."""
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_partition_root import RAW
from run_science03_assembled_root import RAW as PREVIOUS
from seal_science03_old_continuous import middle_coverage,late_coverage
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def verify_partition(row):
    end=0.;state='PHI';count=0
    for segment in row['segments']:
        assert segment['left']==end and segment['left']<segment['right'];end=segment['right']
        kind=segment['kind'];proof=segment['proof'];low,high=map(Decimal,proof['value'])
        strict=(kind=='PHI' and low>0) or (kind=='DARCY' and high<0)
        if not strict:
            dl,dh=map(Decimal,proof['derivative']);ll,lh=map(Decimal,proof['left_value']);rl,rh=map(Decimal,proof['right_value'])
            assert dl>0 or dh<0
            if kind=='PHI':assert ll>0 and rl>0
            elif kind=='DARCY':assert lh<0 and rh<0
            elif kind=='CROSSING_DOWN':assert dh<0 and ll>0 and rh<0
            elif kind=='CROSSING_UP':assert dl>0 and lh<0 and rl>0
            else:raise AssertionError(kind)
        if kind=='CROSSING_DOWN':assert state=='PHI';state='DARCY';count+=1
        elif kind=='CROSSING_UP':assert state=='DARCY';state='PHI';count+=1
        else:assert state==kind
    assert end==1. and count==len(row['roots'])
    assert Decimal(row['rate_root_truncation_error_upper'])>=0


def run():
    a,b=[load(RAW/(opt+'-16-body12-result.json')) for opt in ('O0','O2')]
    assert a['event']==b['event'] and a['work']==b['work']<=20000
    assert a['status']==b['status']=='OWN_DURATION_ROOT_NUMERICALLY_LOCALIZED_PHASE_NOT_ADMITTED'
    assert a['host_native_unchanged'] and b['host_native_unchanged']
    assert b['partition_kernel_sha256']==sha(Path(__file__).with_name('science03_partition_clock_flux.py'))
    e=b['event'];base=e['reference_evaluation'];previous=load(PREVIOUS/'O2-16-body12-result.json')
    for key in ('duration','exchange_cm','residual_cm','inventories'):assert e[key]==previous['event'][key]
    assert e['full_residual_within_quota'] and max(map(abs,e['residual_cm']))<2e-15
    middle=base['middle_guard'];late=base['late_guard']
    middle_coverage(dict(middle,cohorts=list(range(middle['cohort_count']))));late_coverage(late)
    general=[r for r in base['new_rows'] if r['mode']=='COMPLETE_AGE_PARTITION'];assert len(general)==8
    for row in general:verify_partition(row)
    assert base['new_contact_interval_boxes']==sum(r['interval_boxes'] for r in general)==124
    assert e['interval_boxes']==middle['interval_boxes']+late['interval_boxes']+base['new_contact_interval_boxes']<=256
    simple=[r for r in base['new_rows'] if r['mode']=='WHOLE_SUPPORT_YOUNG_CUT'];assert len(simple)==88
    for row in simple:
        assert Decimal(row['global_Darcy_tail_floor'][0])>0 and Decimal(row['scaled_derivative_upper'][1])<0
    bank=previous['event']['reference_evaluation']['new_rows'];differences=[]
    for row in base['new_rows']:
        matches=[p for p in bank if p['head']==row['head'] and p['envelope']==row['envelope']]
        assert len(matches)==1
        differences.append(row['time_weight_days']*(row['rate_integrals']["8"]-matches[0]['rate_integrals']["8"]))
    assert sum(map(abs,differences))<2e-15
    routes=[load(RAW/(opt+'-16-body12-route.json')) for opt in ('O0','O2')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    q=dict(status='OWN_FULL_ROOT_COMPLETE_NEW_CONTACT_SUPPORT_WITHIN_SHARED_BUDGET',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        input_native_sha256=b['source_native_sha256'],O0_O2_native_provider_results_exact=True,host_native_unchanged=True,
        own_root_duration=e['duration'],residual_cm=e['residual_cm'],separate_inventories=e['inventories'],
        source_work=b['work'],previous_source_work=previous['work'],source_work_reduction=previous['work']-b['work'],
        adaptive_partition_boxes=e['interval_boxes'],new_age_partition_boxes=base['new_contact_interval_boxes'],
        complete_new_age_cases=len(general),whole_support_young_guard_cases=len(simple),physical_query_count=len(base['new_rows']),
        roots_per_complete_case=[len(r['roots']) for r in general],
        all_contact_certificates_rewalked=True,complete_partition_root_error_cm=base['complete_partition_root_error_cm'],
        weighted_difference_from_general_scan_cm=sum(map(abs,differences)),
        root_exchange_residual_and_inventory_values_exactly_unchanged=True,
        method='The8hard curve queries use a full normalized-age interval partition. Strict signs or a strict one-sided derivative and opposite endpoint signs certify every leaf; numerical roots are restricted to their unique crossing leaves. Profile knots are integrated separately. Remaining88queries use a whole-support Darcy-tail and scaled-derivative proof. Every prefix, local coefficient, source point, root query and proof visit remains charged to the same proposal counter. Combined old/new adaptive box cap is enforced.',
        work_cap=20000,adaptive_box_cap=256,route_cap_seconds=20,max_route_seconds=max(r['seconds'] for r in routes),
        accepted_fill_state=False,saturation_native_committed=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        next='Qualify an independent complete exchange/inventory reference for this actual own root, then implement the active/closed theoretical epoch and native saturated-contact phase state. Keep physical birth history, original nonlinear clock, same-state mass, true refusal/rollback/retry and own restart. Full timestep/grid/source-resolution/options/geometry/architecture/canonical/day65/66/full applications remain.',
        limitations=['Same selected1cmprocess context, not the original full-profile root.',
            'The full partitions certify the derived bounding-curve contact supports; they do not assume the enclosed nonlinear physical clock has the same root count.',
            'Outward frozen-real proofs and root-truncation bounds remain separate from IEEE/libm and complete quadrature verification.',
            'The affine pilot may still use general scans only for initialization; every accepted physical residual query uses a whole-support guard or a complete partition.',
            'Native phase state and independent whole-root water inventory are not admitted yet.'])
    output=RECORD/'SCIENCE03_PARTITION_ROOT_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('science03_partition_clock_flux.py','science03_fast_clock_flux.py','science03_assembled_fill.py',
        'run_science03_partition_root.py','seal_science03_partition_root.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_ASSEMBLED_FILL_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_PARTITION_ROOT_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_PARTITION_ROOT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['partition_root_diagnosis']=output.name
    status['science03']['partition_root_preservation']='SCIENCE03_PARTITION_ROOT_PRESERVATION.json'
    status['stage']='OWN_FULL_ROOT_COMPLETE_CONTACT_SUPPORT_INDEPENDENT_INVENTORY_AND_NATIVE_PHASE_OPEN'
    status['current_hypothesis']='All96physical new-wall bounding-curve queries now have whole-support contact control:88tail/derivative guards and8complete age partitions. Old+new adaptive proof uses187boxes and19517work units; O0/O2exact. Own root, exchange, residual and inventories are exactly unchanged from the prior full solver. Independent complete exchange/inventory and native phase/epoch publication remain open. No original field admission; day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','source_work','source_work_reduction','adaptive_partition_boxes','max_route_seconds','weighted_difference_from_general_scan_cm')}));print(json.dumps(receipt))


if __name__=='__main__':run()
