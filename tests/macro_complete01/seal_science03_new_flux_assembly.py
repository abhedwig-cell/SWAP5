"""Verify guarded fast queries against every original general-scan counterpart."""
import collections
import hashlib
import json
from pathlib import Path
import zipfile
from audit_science03_new_flux_assembly import RAW
from audit_science03_aligned_clock_time import RAW as ALIGNED
from audit_science03_local_clock_envelopes import RAW as GENERAL
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    a,b=[load(RAW/(opt+'-4-result.json')) for opt in ('O0','O2')]
    assert a['rows']==b['rows'] and a['totals_cm']==b['totals_cm'] and a['work']==b['work']<=20000
    assert a['host_native_unchanged'] and b['host_native_unchanged']
    controls=[]
    for opt in ('O0','O2'):
        candidate=load(RAW/(opt+'-4-result.json'));late=load(ALIGNED/(opt+'-4-result.json'));general=load(GENERAL/(opt+'-result.json'))
        bank=late['rows']+[r for r in general['rows'] if r['index']>=4]
        differences=[]
        for row in candidate['rows']:
            matches=[p for p in bank if p['head']==row['head'] and p['envelope']==row['envelope']]
            assert len(matches)==1
            difference=row['time_weight_days']*(row['rate_integrals']['8']-matches[0]['rate_integrals']['8'])
            differences.append(difference)
            if row['mode']=='WHOLE_SUPPORT_YOUNG_CUT':
                assert float(row['global_Darcy_tail_floor'][0])>0 and float(row['scaled_derivative_upper'][1])<0
        assert len(differences)==40 and sum(map(abs,differences))<2e-15
        controls.append(dict(optimization=opt,queries=len(differences),sum_absolute_weighted_difference_cm=sum(map(abs,differences)),
            max_absolute_weighted_difference_cm=max(map(abs,differences)),general_result_sha256=sha(GENERAL/(opt+'-result.json')),
            aligned_result_sha256=sha(ALIGNED/(opt+'-4-result.json'))))
    routes=[load(RAW/(opt+'-4-route.json')) for opt in ('O0','O2')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    modes=dict(collections.Counter(r['mode'] for r in b['rows']))
    low,high=[b['totals_cm'][label]['8'] for label in ('lower','upper')]
    assert 0<high-low<4e-15
    q=dict(status='ALL_NEW_WALL_PANELS_ASSEMBLED_WITH_GUARDED_SCAN_REDUCTION',
        input_native_sha256=b['source_native_sha256'],fixed_duration=b['duration'],O0_O2_values_exact=True,
        host_native_unchanged=True,work=b['work'],max_route_seconds=max(r['seconds'] for r in routes),contact_modes=modes,
        new_excess_lower_cm=low,new_excess_upper_cm=high,clock_bound_width_cm=high-low,
        age_order_four_eight_change_cm=max(abs(b['totals_cm'][label]['8']-b['totals_cm'][label]['4']) for label in ('lower','upper')),
        all_general_query_comparisons=controls,
        derivation='For each local derivative bound let L be its maximum. Subadditivity gives Phi(a)<=A/sqrt(a)+C*L^alpha*a^(alpha-.5). If E*(-h)>C*L^alpha*elapsed^(alpha-.5), every age beyond[A/floor]^2 is Darcy. A negative scaled-g derivative on the remaining young interval proves a single crossing. Only then omit the general scan. Split Phi quadrature at every actual clock-profile knot. Keep the general multi-cut evaluator otherwise.',
        work_cap=20000,route_cap_seconds=20,accepted_fill_state=False,saturation_native_committed=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False,
        next='Reuse this prepared clock and guarded all-panel new-wall computation in the complete fill proposal. Add the independently controlled old startup and late integrals and continuous middle/late guards within the same shared counter, then localize the actual duration root and check separate inventories. Do not copy component budgets or accepted flux numbers into the proposal.',
        limitations=['Same fixed duration only. Complete old-wall/mass/root assembly and native phase remain open.',
            'General multi-cut scans remain on unresolved cases; whole-support topology there is not inferred from a scan.',
            'Clock-bound integrals and outer/age Gauss controls are numerical, not a formal IEEE or full quadrature proof.'])
    output=RECORD/'SCIENCE03_NEW_FLUX_ASSEMBLY_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('science03_fast_clock_flux.py','audit_science03_new_flux_assembly.py','seal_science03_new_flux_assembly.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_OLD_CONTINUOUS_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_NEW_FLUX_ASSEMBLY_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_NEW_FLUX_ASSEMBLY_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['new_flux_assembly_diagnosis']=output.name
    status['science03']['new_flux_assembly_preservation']='SCIENCE03_NEW_FLUX_ASSEMBLY_PRESERVATION.json'
    status['stage']='ALL_NEW_WALL_PANELS_ASSEMBLED_COMPLETE_FILL_PROPOSAL_OPEN'
    status['current_hypothesis']='All new-wall pressure panels now share9885work units including original history preparation and the local clock bounds. Whole-support tail/derivative guards safely replace general scans where applicable. All40queries agree with their original general-scan counterparts at negligible weighted difference. Continuous old-wall regions/integrals are separately qualified; composing an actual full fill/root/native phase within one budget remains open. Day66 root UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','work','max_route_seconds','contact_modes','all_general_query_comparisons')}));print(json.dumps(receipt))


if __name__=='__main__':run()
