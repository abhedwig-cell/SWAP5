"""Preserve independent cut-aware whole-flux confirmation at the water root."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_cut_flux_reference import RAW,PREVIOUS
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def run():
    cases=[]
    for n,panel in ((8,-1),(16,0),(16,1)):
        a,b=[json.loads((RAW/(opt+'-'+str(n)+'-'+str(panel)+'-result.json')).read_text()) for opt in ('O0','O2')]
        assert a['values']==b['values'];cases.append(a)
    whole,left,right=cases;full=whole['values'];water=json.loads((PREVIOUS/'O2-result.json').read_text())
    J=left['values'][1]+right['values'][1];B=left['values'][2]+right['values'][2]
    s=water['state'];a=s['history']['anchor']
    routes=[json.loads(p.read_text()) for p in RAW.glob('*-route.json')]
    assert len(routes)==6 and all(r['returncode']==0 and r['seconds']<20 for r in routes)
    q=dict(status='INDEPENDENT_CUT_AWARE_FLUX_AT_ACCEPTED_WATER_ROOT_QUALIFIED_SELECTED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source='tests/macro_complete01/science03_cut_flux_reference.f90',cases=6,o0_o2_exact=True,
        context='Same selected process geometry.05and actual native layer1hydraulics/calibration at the accepted own.5prefix step; not an original day66field state.',
        independent='Standalone Fortran real128 source/material/crossover/time arithmetic and actual pristine native soil ABI. Own bounded numerical hydraulic inverse and own old/new wall/time roots; no Python water/reference/crossover equation implementation imported.',
        independent_native_inverse_theta_tolerance=2e-16,independent_root_iteration_cap=64,
        independent_phi_order=8,owner_phi_order=2,time_orders=[8,16],source_order=32,
        max_whole_reference_physical_difference=max(c.get('max_physical_difference',0.) for c in cases),
        whole_reference_matrix_defect=full[4],whole_reference_macro_defect=full[5],
        combined_refined_matrix_defect=s['matrix']-a['matrix']-B-J,
        combined_refined_macro_defect=s['macro']-a['macro']-.05*(s['time']-a['time'])+J,
        time8_to_panel16_exchange_difference=abs(J-full[1]),time8_to_panel16_boundary_difference=abs(B-full[2]),
        independent_event_duration=full[0],owner_event_duration=water['info']['time_event']['elapsed'],
        event_duration_difference=abs(full[0]-water['info']['time_event']['elapsed']),
        max_reference_work=max(c['values'][-1] for c in cases),work_cap=20000,
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        panel_scope='The16point panels are independent reference routes, not a single20kproposal. Their reported raw stock terms each subtract a partial integral from the full state difference and are not separate period balances; only the combined terms above are assessed.',
        limitations=['Selected accepted endpoint/path only; no full trajectory/time/grid or complete macropore qualification.',
            'No formal all-quadrature/IEEE error enclosure or full-field root-count claim.',
            'Accepted-state next-step continuation is still explicitly gated on committed-source semantics.'],
        next='Implement and independently qualify the fixed end-age rule for committed material sources, with explicit identity and complete native reconstruction. Then extend the same water owner to the second real continuation without resetting old birth reference maps; retain whole-proposal20k/20second limits.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False)
    assert q['max_reference_work']<=20000 and q['max_whole_reference_physical_difference']<2e-14
    assert max(abs(q[k]) for k in ('whole_reference_matrix_defect','whole_reference_macro_defect','combined_refined_matrix_defect','combined_refined_macro_defect'))<2e-14
    output=RECORD/'SCIENCE03_CUT_FLUX_REFERENCE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for opt in ('O0','O2'):
        folder=Path(RES[opt]['path'])/'worker-science03-cut-flux-reference'
        for p in sorted(folder.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(folder).as_posix(),p)
    for name in ('science03_cut_flux_reference.f90','run_science03_cut_flux_reference.py','seal_science03_cut_flux_reference.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=json.loads((RECORD/'SCIENCE03_CUT_AWARE_WATER_PRESERVATION.json').read_text());assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_CUT_FLUX_REFERENCE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_CUT_FLUX_REFERENCE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text());status['science03']['cut_flux_reference_qualification']=output.name
    status['science03']['cut_flux_reference_preservation']='SCIENCE03_CUT_FLUX_REFERENCE_PRESERVATION.json'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_whole_reference_physical_difference','time8_to_panel16_exchange_difference','max_reference_work')}));print(json.dumps(receipt))


if __name__=='__main__':run()
