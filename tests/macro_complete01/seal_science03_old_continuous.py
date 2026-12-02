"""Preserve complete old-support guards, material refinement and native oracle."""
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from audit_science03_old_material_refinement import RAW as MATERIAL
from audit_science03_old_middle_guard import RAW as MIDDLE
from audit_science03_old_late_topology import RAW as LATE
from run_science03_old_material_reference import RAW as REFERENCE
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def middle_coverage(result):
    tree=result['tree'];seen=set()
    def walk(key,cohort,H,r):
        assert key not in seen;seen.add(key);node=tree[key]
        assert node['cohort']==cohort and node['pressure']==H and node['material_fraction']==r
        if node['kind']=='DARCY':assert Decimal(node['Phi_upper'])<Decimal(node['Darcy_lower']);return
        assert node['kind']=='SPLIT';cut=node['cut'];left,right=node['children']
        if node['axis']=='pressure':
            assert H[0]<cut<H[1];walk(left,cohort,[H[0],cut],r);walk(right,cohort,[cut,H[1]],r)
        else:
            assert node['axis']=='material' and r[0]<cut<r[1];walk(left,cohort,H,[r[0],cut]);walk(right,cohort,H,[cut,r[1]])
    for k in range(len(result['cohorts'])):walk(str(k),k,result['pressure_range'],[0.,1.])
    assert len(seen)==len(tree)==result['interval_boxes']


def late_coverage(result):
    tree=result['tree'];seen=set()
    def walk(key,envelope,cohort,r):
        assert key not in seen;seen.add(key);node=tree[key]
        assert node['cohort']==cohort and node['envelope']==envelope and node['material_fraction']==r
        if node['kind']=='ONE_CROSSING':
            assert Decimal(node['positive_margin'][0])>0
            assert Decimal(node['negative_margin'][1])<0 and Decimal(node['late_derivative'][1])<0
            return
        assert node['kind']=='SPLIT';cut=node['cut'];left,right=node['children'];assert r[0]<cut<r[1]
        walk(left,envelope,cohort,[r[0],cut]);walk(right,envelope,cohort,[cut,r[1]])
    for j,envelope in enumerate(('lower','upper')):
        for k in range(result['cohort_count']):walk(f'{j}-{k}',envelope,k,[0.,1.])
    assert len(seen)==len(tree)==result['interval_boxes']


def run():
    summaries=[]
    for order in (8,16,24):
        a,b=[load(MATERIAL/(f'{opt}-{order}-result.json')) for opt in ('O0','O2')]
        assert a['status']==b['status']=='LATE_OLD_MATERIAL_REFINEMENT_EVALUATED_NOT_ADMITTED'
        assert a['envelopes']==b['envelopes'] and a['work']==b['work']<=20000
        assert a['host_native_unchanged'] and b['host_native_unchanged']
        values={r['envelope']:r['integrals_cm']['8'] for r in b['envelopes']}
        summaries.append(dict(material_order=order,source_work=b['work'],lower_cm=values['lower'],upper_cm=values['upper'],
            midpoint_cm=(values['lower']+values['upper'])/2,
            time_order_four_eight_change_cm=max(abs(r['integrals_cm']['4']-r['integrals_cm']['8']) for r in b['envelopes'])))
    for root,verify,status in ((MIDDLE,middle_coverage,'CONTINUOUS_OLD_MIDDLE_ALL_DARCY_CERTIFIED'),(LATE,late_coverage,'CONTINUOUS_OLD_LATE_SINGLE_CUT_CERTIFIED')):
        a,b=[load(root/(opt+'-result.json')) for opt in ('O0','O2')]
        assert a['tree']==b['tree'] and a['work']==b['work']<=20000
        assert a['interval_boxes']==b['interval_boxes']<=256 and a['status']==b['status']==status
        for r in (a,b):assert r['host_native_unchanged'] and r['unresolved_boxes']==0;verify(r)
    mid=load(MIDDLE/'O2-result.json');late=load(LATE/'O2-result.json')
    a,native=[load(REFERENCE/(opt+'-result.json')) for opt in ('O0','O2')]
    assert a['values']==native['values'] and native['values'][3]<=20000 and native['values'][4]==144
    finest=summaries[-1];assert finest['lower_cm']<native['values'][1]<finest['upper_cm']
    delta=[summaries[i+1]['midpoint_cm']-summaries[i]['midpoint_cm'] for i in range(2)]
    assert abs(delta[1])<abs(delta[0])<2e-15
    roots=(MATERIAL,MIDDLE,LATE,REFERENCE)
    routes=[load(p) for root in roots for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    prior_diagnosis=load(RECORD/'SCIENCE03_LOCAL_CLOCK_DIAGNOSIS.json')
    q=dict(status='CONTINUOUS_OLD_WALL_THREE_REGION_CONTROL_AND_INDEPENDENT_LATE_INTEGRAL_PASSED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        input_native_sha256=native['source_native_sha256'],O0_O2_values_exact=True,host_native_unchanged=True,
        fixed_duration=mid['duration'],
        startup=prior_diagnosis['continuous_old_startup'],
        middle=dict(future_elapsed_minimum_days=mid['future_elapsed_minimum_days'],pressure_range_cm=mid['pressure_range'],
            physical_pressure_maximum_cm=mid['physical_pressure_maximum'],continuous_cohorts=len(mid['cohorts']),
            interval_boxes=mid['interval_boxes'],source_work=mid['work'],all_original_material_all_Darcy=True,
            certificate_tree_independently_rewalked=True,
            method='Adaptive outward intervals jointly cover original future time and continuous material coordinates. Rational prefix birth maps and nonlinear accepted-frame birth clocks retained. Every final box has a strict whole-box Phi upper<Darcy lower.'),
        late_topology=dict(pressure_range_cm=late['pressure_range'],Phi_range_cm=late['positive_range'],
            single_crossing_range_cm=late['monotone_crossing_range'],continuous_cohorts=late['cohort_count'],
            interval_boxes=late['interval_boxes'],source_work=late['work'],certificate_tree_independently_rewalked=True,
            method='For both clock envelopes every continuous material block is Phi on0..0.001cm, has negative g at0.1cm and strictly negative dg/dH on0.001..0.1cm. Thus every material point has exactly one late Phi-to-Darcy crossing.'),
        late_integral_material_refinement=summaries,successive_material_midpoint_changes_cm=delta,
        independent_old_late_integral=dict(method='Separate Fortran real128 reconstruction from the raw original native prefix and all7future frames. Recompute nonlinear T_birth from original32/8source rules; no Python birth curve or prepared moments. Time contact roots and8/12flow quadrature evaluated independently. Future T uses the midpoint of the already bounded clock envelopes.',
            original_material_nodes=int(native['values'][4]),material_order=16,time_orders=[8,12],source_work=int(native['values'][3]),
            integrals_cm=native['values'][:2],time_order_change_cm=native['values'][2],
            difference_from_python_time8_envelope_midpoint_cm=native['difference_from_python_envelope_midpoint'],
            difference_same_time_order_cm=native['values'][0]-summaries[1]['midpoint_cm'],within_finest_clock_integrals=True),
        max_route_seconds=max(r['seconds'] for r in routes),max_single_assessor_work=max([s['source_work'] for s in summaries]+[mid['work'],late['work'],int(native['values'][3])]),
        work_cap=20000,route_cap_seconds=20,interval_box_cap=256,
        accepted_fill_state=False,saturation_native_committed=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        finding='The old wall now has a continuous-support startup enclosure, a verified Darcy middle and a unique late cut for every material point. Material8/16/24and time4/8refinement changes are negligible against the water quota. An independent raw-history real128 integral agrees within2.64e-23cm at the stated mixed time orders. This is a fixed-duration component qualification, not an accepted complete root or native phase.',
        next='Compose the same unchanged old startup, middle and late laws with the local-bound/contact-aligned new-wall integrals in one reusable proposal implementation. Reuse immutable history preparation, use the whole-support tail/derivative guard for simple young cuts instead of unneeded root scans, and charge every real query. Qualify the actual full duration root and independent inventories within20000work/20seconds; no pooling of assessor budgets. Then commit native phase/epoch state only after rollback/retry and own restart qualification. Full time/grid/options/geometry/architecture/canonical/day65/66/full applications remain.',
        limitations=['Same fixed original seventh process checkpoint and duration only, not the original full-profile day66 root.',
            'Frozen-real interval certificates do not certify IEEE/libm error.',
            'Material/time refinement and native oracle integrals are numerical controls, not formal all-quadrature bounds.',
            'The native reference future clock is a derived midpoint surrogate bracketed by the original nonlinear clock envelopes; it is not installed as a physical state law.',
            'Independent assessor work is not transferable to any admitted proposal. No phase/epoch publication or full application.'])
    output=RECORD/'SCIENCE03_OLD_CONTINUOUS_DIAGNOSIS.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for root in roots:
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+root.name+'/'+p.relative_to(root).as_posix(),p)
    names=('science03_old_material.py','audit_science03_old_material_refinement.py','audit_science03_old_middle_guard.py',
        'audit_science03_old_late_topology.py','science03_old_material_reference.f90','run_science03_old_material_reference.py',
        'seal_science03_old_continuous.py')
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    for opt in ('O0','O2'):
        build=load(REFERENCE/(opt+'-build.json'));assert sha(build['executable'])==build['executable_sha256']
        assert build['source_sha256']==sha(Path(__file__).with_name('science03_old_material_reference.f90'))
        add('native/'+opt+'/reference.exe',Path(build['executable']))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_LOCAL_CLOCK_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_OLD_CONTINUOUS_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_OLD_CONTINUOUS_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['old_continuous_diagnosis']=output.name
    status['science03']['old_continuous_preservation']='SCIENCE03_OLD_CONTINUOUS_PRESERVATION.json'
    status['stage']='CONTINUOUS_OLD_WALL_CONTROLLED_COMPLETE_FILL_ASSEMBLY_OPEN'
    status['current_hypothesis']='All original old material has a bounded initial Phi corner, a rigorously Darcy middle and one late time cut per material point. Original8/16/24material and4/8time refinements are stable; an independent raw-history real12816material8/12time integral agrees within2.64e-23cm. Local clock bounds and new-wall contact-aligned time controls are available. Next compose one genuinely budgeted complete fill proposal; no native phase or original field admission. Day66 root UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','successive_material_midpoint_changes_cm','max_route_seconds','max_single_assessor_work')}));print(json.dumps(receipt))


if __name__=='__main__':run()
