"""Preserve material-source continuation, bounded preparation and water evidence."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_continuing_water import RAW as WATER
from run_science03_continuing_flux_reference import RAW as FLUX
from run_science03_committed_sources import RAW as SOURCES
from run_science03_source_moments import RAW as MOMENTS
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def load(path):return json.loads(path.read_text())


def run():
    contract=dict(status='SELECTED_CONTINUING_STATIC_GROWING_REFERENCE_AND_WATER_CONTRACT',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        material='Retain immutable original anchor and every original/future birth frame. A completed future frame keeps material nodes in sqrt(age at frame end); queries after completion age those same nodes. Partial current frames retain the already selected growing-age transform.',
        counter='One common theoretical reference at actual time. Prior future-frame birth reference is evaluated through the whole represented history at the actual birth time; no linear endpoint interpolation, anchor reset or transfer of a different reference law.',
        identity='Changed committed-source rule is explicit in component and complete-water identity. Complete water native S3W00002 contains the physical state, anchor and all future material maps. Component-native identity refuses the earlier moving completed-frame rule in both directions.',
        preparation='Only the immutable prefix finite source sum is accelerated: 12 binomial moments for sources with age>=8*maximum_elapsed; other sources explicit. Uniform alternating13thterm remainder bounds the real finite sum on the prepared interval. Prefix cache is derived, never required native state; cleared after every proposal/refusal.',
        work='Existing20000 source/material/native-work cap,64 numerical-iteration cap and20seconds per selected route remain. Prepare all moment coefficients in one source-point visit; charge every evaluated polynomial coefficient and young material point on each cache miss. Postsolve state validation remains counted.',
        water='Existing same-state two-stock owner with analytic whole-Darcy numerical predictor, true cut-aware residual and bounded correction. Continuing old nonlinear material cut uses negative-derivative interval enclosure and integrated branch-error bound below one matrix-stock ULP. Whole-proposal storage/cutoff/source shape premises must pass; no fallback to reduced flux.',
        scope='Static capacity.05, matrix fraction.95, strictly growing contact and selected unsaturated DRY retention branch; active epoch origin0 and closed reference0. Not the original field geometry or a saturation/drying/rewetting/perched/multicell qualification.',
        limitations=['Outward real interval calculations use frozen coefficients; no formal IEEE/libm or all-quadrature global proof.',
            'Source preparation bound covers the literal selected finite prefix sum, not its continuum quadrature error.',
            'Independent reference panels are separate bounded assessor routes; their work counts cannot be combined and called one admitted proposal.',
            'No production runtime change, original day66 root proof or full-period admission.'])
    contract_path=RECORD/'SCIENCE03_CONTINUING_WATER_CONTRACT.json'
    contract_path.write_text(json.dumps(contract,indent=2)+'\n')
    water=[load(WATER/(opt+'-result.json')) for opt in ('O0','O2')]
    quals=[load(WATER/(opt+'-qualification.json')) for opt in ('O0','O2')]
    assert water[0]['final']==water[1]['final'] and water[0]['info']==water[1]['info']
    assert quals[0]['third_state']==quals[1]['third_state'] and quals[0]['third_info']==quals[1]['third_info']
    assert all(w['status']=='SECOND_REAL_CONTINUATION_ACCEPTED' and w['first_physical_state_exact'] for w in water)
    assert all(q['refused_native_exact'] and q['direct_smaller_retry_exact'] and q['own_cold_second_and_third_exact'] and q['proposal_cache_cleared'] for q in quals)
    moment=[load(MOMENTS/(opt+'-result.json')) for opt in ('O0','O2')]
    source=[load(SOURCES/(opt+'-result.json')) for opt in ('O0','O2')]
    assert all(r['all_direct80digit_values_enclosed'] for r in moment)
    assert all(r['component_native_roundtrip_and_reference_exact'] and r['foreign_rule_refused_both_directions'] for r in source)
    independent=[]
    for n in (8,16):
        panels=[]
        for panel in (0,1):
            pair=[load(FLUX/(f'{opt}-{n}-{panel}-result.json')) for opt in ('O0','O2')]
            assert pair[0]['values']==pair[1]['values'];panels.append(pair[0])
        J=sum(r['values'][1] for r in panels);B=sum(r['values'][2] for r in panels)
        s=water[0]['final'];old=water[0]['first'];info=water[0]['info']
        errors=[J-info['integrated_exchange'],B-info['integrated_boundary'],panels[0]['values'][3]-s['reference']]
        independent.append(dict(time_order=n,wall_order=4,integrated_exchange=J,integrated_boundary=B,
            differences_from_owner=errors,matrix_defect=s['matrix']-old['matrix']-B-J,
            macro_defect=s['macro']-old['macro']-.05*(s['time']-old['time'])+J,
            time_event=panels[0]['values'][0],max_panel_work=max(p['values'][-1] for p in panels)))
        assert max(map(abs,errors))<2e-14
        assert max(abs(independent[-1][k]) for k in ('matrix_defect','macro_defect'))<2e-14
    # Verify authoritative current-source postimages, rather than only old runner hashes.
    kernels=('science03_committed_sources.py','science03_source_moments.py','science03_continuing_water.py')
    for records,name in ((source,kernels[0]),(moment,kernels[1]),(water,kernels[2])):
        assert all(r['kernel_sha256']==sha(Path(__file__).with_name(name)) for r in records)
    routes=[]
    for folder in (WATER,FLUX):
        routes.extend(load(p) for p in folder.glob('*-route.json'))
    routes.extend(load(p) for p in SOURCES.glob('*-postimage-route.json'))
    routes.extend(load(p) for p in MOMENTS.glob('*-route.json'))
    assert all(r['returncode']==0 and r.get('seconds',0)<20 for r in routes)
    q=dict(status='SELECTED_SECOND_AND_THIRD_OWN_WATER_CONTINUATION_QUALIFIED',contract=contract_path.name,
        source_checkpoint=contract['source_checkpoint'],complete_native='S3W00002',O0_O2_state_and_diagnostics_exact=True,
        first_physical_state_exact_to_preceding_owner=True,first_time=water[0]['first']['time'],
        second_time=water[0]['final']['time'],third_time=quals[0]['third_state']['time'],
        second_head=water[0]['final']['head'],third_head=quals[0]['third_state']['head'],
        second_work=water[0]['info']['work_evaluations'],third_work=quals[0]['third_info']['work_evaluations'],
        real_refusal=quals[0]['refusal'],refusal_state_exact=True,direct_smaller_retry_exact=True,
        rejected_token_refused=True,proposal_cache_cleared=True,cold_own_second_and_third_exact=True,
        source_reference_queries=source[0]['rows'],source_real128_max_difference=max(r['max_independent_difference'] for r in source),
        bounded_source_preparation=moment[0]['preparation'],source_direct80digit_queries=moment[0]['queries'],
        source_all_values_enclosed=True,source_direct80digit_max_rounded_difference=moment[0]['max_rounded_difference'],
        independent_continuing_flux=independent,
        independent_flux_max_difference=max(abs(e) for r in independent for e in r['differences_from_owner']),
        independent_time8_to16_exchange_difference=abs(independent[1]['integrated_exchange']-independent[0]['integrated_exchange']),
        max_reference_panel_work=max(r['max_panel_work'] for r in independent),
        max_route_seconds=max(r.get('seconds',0) for r in routes),route_cap=20,work_cap=20000,
        limitations=contract['limitations'],production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        next='Bound the next own trajectory against the native DRY/WET retention seam, qualify the actual native constitutive branch and its continuous-history/cut structure before crossing it. Preserve all earlier birth maps; do not inherit phase/cycle proofs from the older reference law. Then establish time/grid/phase/options gates before production/canonical/day65/66/full-period admission.')
    assert max(q['second_work'],q['third_work'],q['max_reference_panel_work'])<=20000
    output=RECORD/'SCIENCE03_CONTINUING_WATER_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for folder in (WATER,FLUX,SOURCES,MOMENTS):
        for p in sorted(folder.rglob('*')):
            if p.is_file():add('raw/'+folder.name+'/'+p.relative_to(folder).as_posix(),p)
    for opt in ('O0','O2'):
        for suffix in ('committed-reference','continuing-flux-reference'):
            folder=Path(RES[opt]['path'])/('worker-science03-'+suffix)
            for p in sorted(folder.rglob('*')):
                if p.is_file():add('build/'+opt+'/'+suffix+'/'+p.relative_to(folder).as_posix(),p)
    names=['science03_cut_aware_water.py','science03_committed_sources.py','science03_source_moments.py',
        'science03_continuing_water.py','science03_committed_reference.f90','science03_continuing_flux_reference.f90',
        'run_science03_committed_sources.py','run_science03_source_moments.py','run_science03_continuing_water.py',
        'qualify_science03_continuing_water.py','run_science03_continuing_flux_reference.py','seal_science03_continuing_water.py']
    for name in names:add('source/'+name,Path(__file__).with_name(name))
    for p in (contract_path,output):add('records/'+p.name,p)
    priors=[load(RECORD/name) for name in ('SCIENCE03_CUT_FLUX_REFERENCE_PRESERVATION.json','SCIENCE03_CUT_AWARE_WATER_PRESERVATION.json','SCIENCE03_NATIVE_ROOT_PRESERVATION.json')]
    for prior in priors:assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_CONTINUING_WATER_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[p['archive'] for p in priors])
    (RECORD/'SCIENCE03_CONTINUING_WATER_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['continuing_water_contract']=contract_path.name
    status['science03']['continuing_water_qualification']=output.name
    status['science03']['continuing_water_preservation']='SCIENCE03_CONTINUING_WATER_PRESERVATION.json'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','second_work','third_work','independent_flux_max_difference','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
