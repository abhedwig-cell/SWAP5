"""Preserve selected crossover/time-event proofs and fixed-path flux controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_flux_kink_control import RAW as WALL
from run_science03_flux_kink_time import RAW as TIME
from run_science03_integrated_reference_candidate import AGE_RAW as PREVIOUS
from run_science03 import RECORD,sha


def run():
    wall=[]
    for n in (8,16):
        a,b=[json.loads((WALL/(opt+'-'+str(n)+'-result.json')).read_text()) for opt in ('O0','O2')]
        assert a['rows']==b['rows'] and a['time_event']==b['time_event'];wall.append(a)
    names=('8-both','16-0','16-1','8-both-wall2','8-both-wall4')
    times=[]
    for name in names:
        a,b=[json.loads((TIME/(opt+'-'+name+'-result.json')).read_text()) for opt in ('O0','O2')]
        for key in ('panels','time_event','integrated_exchange','integrated_boundary','work'):
            assert a[key]==b[key],key
        times.append(a)
    base,left,right,wall2,wall4=times
    refined_J=left['integrated_exchange']+right['integrated_exchange']
    refined_B=left['integrated_boundary']+right['integrated_boundary']
    candidate=json.loads((PREVIOUS/'O2-result.json').read_text())
    routes=[json.loads(p.read_text()) for root in (WALL,TIME) for p in root.glob('*-route.json')]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    time_change=max(abs(base['integrated_exchange']-refined_J),abs(base['integrated_boundary']-refined_B))
    wall_change=max(abs(base['integrated_exchange']-r['integrated_exchange']) for r in (wall2,wall4))
    q=dict(status='SELECTED_SPLIT_WALL_AND_INITIAL_TIME_EVENT_FLUX_CONTROL_QUALIFIED_WATER_ROOT_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        implementation='tests/macro_complete01/science03_flux_kink_control.py',o0_o2_exact=True,
        source='Same preserved own.5prefix/small path and source-age32common history; no physical water state changed.',
        shape_proofs='Outward source derivative bounds prove selected new Phi decreases with birth age; old linear-reference frame shape inequalities prove old Phi decreases while Darcy increases. Each wall has at most one crossover; older frame endpoints are Darcy throughout the selected time interval.',
        unique_interface_time_event=wall[0]['time_event'],
        interface_geometry_correction='The derived time-event formula now includes E*(-h+birth_speed*tau), because the interface is the old wet front. Initial contract omitted its growth distance; corrected before water admission. Original wall evaluator already used full geometry; previous contract bytes retained.',
        previously_missed_initial_old_wall_layer=True,
        pointwise_wall8_to16_change=max(abs(x['flux']-y['flux']) for x,y in zip(wall[0]['rows'],wall[1]['rows'])),
        full_split8_exchange=base['integrated_exchange'],full_split8_boundary=base['integrated_boundary'],
        time8_to_independent_panel16_change=time_change,wall2_4_8_change=wall_change,
        full_split8_work=base['work'],full_split_wall2_work=wall2['work'],full_split_wall4_work=wall4['work'],
        max_control_work=max(r['work'] for r in times+wall),work_cap=20000,
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        reference_budget_scope='Each control route<=20k/20seconds. Full split8is one complete route. The two16panel reference routes are separate controls and are not represented as one20kproduction proposal.',
        old_unsplit_candidate_defect=dict(matrix=base['matrix_defect'],macro=base['macro_defect'],
            flux_shift=base['integrated_exchange']-candidate['info']['integrated_exchange']),
        interpretation='Cut-aware spatial integration and sqrt-time integration split at the proved interface event are stable in these tests. The old unsplit8point candidate does not close the corrected fixed-path flux balance and is not promoted.',
        limitations=['Shape/time-event proofs use frozen real coefficients; IEEE/libm and quadrature error are not formally enclosed.',
            'Observed2/4/8/16quadrature agreement is selected fixed-path evidence, not a continuum theorem or full trajectory convergence.',
            'No independent cut-aware whole-flux implementation or new coupled water root/native owner yet.',
            'Whole proposal must include all root/proof/integration work; one14.6kflux evaluation does not authorize repeated uncounted evaluations.'],
        next='Build a cut-aware conservative candidate under the existing whole-proposal budget. Use source preparation/compression or counted derivative reuse; establish an independent flux control and actual same-state root gate. Then complete water transaction/native/refusal/retry and own continuation before broader physical regimes and field/canonical gates.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False)
    assert time_change<2e-15 and wall_change<2e-15 and q['max_control_work']<=20000
    output=RECORD/'SCIENCE03_FLUX_KINK_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for label,root in (('wall',WALL),('time',TIME)):
        for p in sorted(root.rglob('*')):
            if p.is_file():add('raw/'+label+'/'+p.relative_to(root).as_posix(),p)
    for name in ('science03_flux_kink_control.py','run_science03_flux_kink_control.py','run_science03_flux_kink_time.py','seal_science03_flux_kink.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output);add('records/SCIENCE03_FLUX_KINK_CONTRACT.json',RECORD/'SCIENCE03_FLUX_KINK_CONTRACT.json')
    prior=json.loads((RECORD/'SCIENCE03_SOURCE_AGE_PRESERVATION.json').read_text());assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_FLUX_KINK_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_FLUX_KINK_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text());status['stage']=q['status']
    status['science03']['flux_kink_qualification']=output.name;status['science03']['flux_kink_preservation']='SCIENCE03_FLUX_KINK_PRESERVATION.json'
    status['current_hypothesis']='Old/new Phi-Darcy wall crossings and the previously unsampled initial old-contact layer are now explicitly controlled on the fixed path. Outward shape bounds and a unique interface-time event support split sqrt-age/sqrt-time flux integration; O0/O2 and2/4/8/16controls agree. The corrected flux exposes a5.23e-10stock defect at the old unsplit numerical root, so a new budgeted coupled root/water owner remains required before native/trajectory and full physical/field/canonical gates. Original full day66 root UNKNOWN; science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','time8_to_independent_panel16_change','wall2_4_8_change','full_split8_work','full_split_wall2_work','old_unsplit_candidate_defect')}));print(json.dumps(receipt))


if __name__=='__main__':run()
