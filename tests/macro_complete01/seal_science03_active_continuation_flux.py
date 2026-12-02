"""Preserve full active continuation flux bounds and direct nonlinear oracle."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_active_continuation import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    routes=[];cases=[];work=[];reference_work=[]
    for denominator in (2048,4096):
        levels=[]
        for time_order,age_order in ((12,8),(16,12),(24,16)):
            pair=[]
            for opt in ('O0','O2'):
                label=f'{opt}-{time_order}-{age_order}-{denominator}';r=load(RAW/(label+'-result.json'));pair.append(r)
                route=load(RAW/(label+'-route.json'));assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
                assert r['status']=='SELECTED_ACTIVE_CONTINUATION_NUMERICAL_ROOT_AND_FLUX_INTERVAL_PASSED' and r['host_native_unchanged']
                assert r['work']<=20000 and r['kernel_sha256']==sha(Path(__file__).with_name('science03_active_continuation.py'))
                i=r['info'];p=i['proof'];assert max(map(abs,i['flux']['residual_cm']))<2e-15
                assert max(abs(i['matrix_residual']),abs(i['macro_residual']))<2e-14
                assert D(p['early_residual_upper'])<0 and D(p['residual_derivative_lower'])>0
                for name in ('source_time_margin','new_age_margin','old_age_margin','inherited_Darcy_margin','outer_initial_margin','late_old_Darcy_margin'):
                    assert D(p[name][0])>0
                assert i['actual_nonlinear_counter_reconstructed'] and not i['active_native_followup_admitted'];work.append(r['work'])
            assert pair[0]['state']==pair[1]['state'] and pair[0]['info']==pair[1]['info'];levels.append(pair[1])
        assert all(r['state']==levels[0]['state'] for r in levels)
        deltas=[max(abs(a-b) for a,b in zip(x['info']['flux']['excess_cm'],y['info']['flux']['excess_cm'])) for x,y in zip(levels,levels[1:])]
        assert max(deltas)<2e-20
        refs=[]
        for order in (12,16):
            pair=[]
            for opt in ('O0','O2'):
                label=f'{opt}-reference-{denominator}-{order}';r=load(RAW/(label+'-result.json'));pair.append(r)
                route=load(RAW/(label+'-route.json'));assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
                assert r['status']=='INDEPENDENT_NONLINEAR_ACTIVE_CONTINUATION_FLUX_AND_INVENTORY_PASSED' and r['work']<=20000
                assert r['actual_excess_within_proposal_clock_bounds'] and r['source_visits']>9000
                assert max(abs(D(r['inventory_differences'][k])) for k in ('matrix','macro'))<D('2e-14')
                assert abs(D(r['inventory_differences']['active_reference']))<D('1e-18');reference_work.append(r['work'])
            assert pair[0]['stdout']==pair[1]['stdout'] and pair[0]['inventory_differences']==pair[1]['inventory_differences'];refs.append(pair[1])
        change=abs(D(refs[0]['values'][4])-D(refs[1]['values'][4]));assert change<D('2e-20')
        final=levels[-1];cases.append(dict(duration=1/denominator,state=final['state'],proposal_work=final['work'],
            original_max_law_exchange_cm=final['info']['flux']['exchange_cm'],excess_cm=final['info']['flux']['excess_cm'],
            residual_cm=final['info']['flux']['residual_cm'],matrix_residual_cm=final['info']['matrix_residual'],macro_residual_cm=final['info']['macro_residual'],
            own_quadrature_changes_cm=deltas,native_actual_clock_reference_change_cm=str(change),
            direct_nonlinear_reference_inventory_differences=refs[-1]['inventory_differences'],
            direct_nonlinear_reference_work=refs[-1]['work'],direct_nonlinear_source_visits=refs[-1]['source_visits'],
            direct_nonlinear_clock_queries=refs[-1]['clock_queries'],
            bulk16_24_difference_cm=final['info']['bulk16_24_difference'],boundary16_24_difference_cm=final['info']['boundary16_24_difference']))
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-reference-build.json'))
        assert build['source_sha256']==sha(Path(__file__).with_name('science03_active_continuation_reference.f90'))
        assert sha(build['executable'])==build['executable_sha256']
    q=dict(status='SELECTED_ACTIVE_CONTINUATION_FULL_FLUX_AND_DIRECT_NONLINEAR_REFERENCE_PASSED_NATIVE_FOLLOWUP_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_native_sha256=levels[-1]['source_native_sha256'],O0_O2_native_provider_and_all_candidate_values_exact=True,
        cases=cases,max_proposal_work=max(work),max_independent_reference_work=max(reference_work),
        work_cap=20000,route_cap_seconds=20,max_route_seconds=max(r['seconds'] for r in routes),
        proposal='Recompute all continuum existence/uniqueness/clock/contact guards from the own first active checkpoint. Old physical wet history and activation are unchanged. Lower/upper derivative curves enclose original nonlinear common-reference increments and actual old birth references. Complete old/new max-law contact-aligned quadratures give exchange intervals. A Darcy predictor only initializes the full root; the final original-law interval is re-evaluated at represented theta and actual endpoint birth width. Reconstruct the actual nonlinear16source counter separately for the prospective native history.',
        independent='Standalone real128 Fortran O0/O2 receives physical/native inputs and original8weights, with no proposed derivative bound/flux/contact root/clock coefficient. Every actual nonzero common-reference query visits8completed+8current source points, charged explicitly. A cheap derivative-bound cut initializes true nonlinear curve evaluations only; the true nonlinear residual gate is checked before any physical integration. Native Gauss12/8and16/12actual nonlinear-clock fluxes independently verify both inventories and lie within the proposal derivative-envelope bounds.',
        physical_affine_reference_installed=False,activation_reset=False,active_native_followup_admitted=False,
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['Same selected1cmprocess context and first active native after explicit forcing change; no original field/day66 inference.',
            'Frozen-real continuum guards and numerical independent quadrature controls, not a formal IEEE/libm/all-quadrature certificate.',
            'Quadrature refinement is separate from physical timestep/source/spatial convergence.',
            'No active two-frame native followup, cold water continuation, true continuation rejection/retry, arbitrary long history/topology/options/general geometry or full native host integration admitted yet.'],
        next='Publish the complete two-frame active history without resetting activation or changing the closed/physical parent, then qualify actual native followup, true refusal/rollback/direct smaller retry and fresh-process cold continuation. Include a short own wet-saturated-draining trajectory; retain full migration gates.')
    output=RECORD/'SCIENCE03_ACTIVE_CONTINUATION_FLUX_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        content=path.read_bytes();digest=hashlib.sha256(content).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(content)));blobs[member]=content
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('science03_active_continuation.py','run_science03_active_continuation.py','science03_active_continuation_reference.f90',
            'run_science03_active_continuation_reference.py','science03_reference_gauss.f90','seal_science03_active_continuation_flux.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for opt in ('O0','O2'):add('native/'+opt+'/reference.exe',Path(load(RAW/(opt+'-reference-build.json'))['executable']))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_ACTIVE_CONTINUATION_CONTRACT_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_ACTIVE_CONTINUATION_FLUX_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,content in blobs.items():z.writestr(member,content)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            content=z.read(row['member']);assert len(content)==row['bytes'] and hashlib.sha256(content).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_ACTIVE_CONTINUATION_FLUX_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['active_continuation_flux_qualification']=output.name
    status['science03']['active_continuation_flux_preservation']='SCIENCE03_ACTIVE_CONTINUATION_FLUX_PRESERVATION.json'
    status['stage']='SELECTED_ACTIVE_CONTINUATION_ORIGINAL_CLOCK_FLUX_AND_WATER_PASSED_NATIVE_OPEN'
    status['current_hypothesis']='Active continuation now bounds the original complete max-law flux with preserved activation/nonlinear history, finds a numerical root and checks actual endpoint source counter and both inventories. Direct real128 original16source clock queries independently verify complete exchange and lie inside the proposal flux envelope. O0/O2exact, all20second/20kbudgets respected. Native two-frame publication/cold water followup remains open. Production unchanged, original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_proposal_work','max_independent_reference_work','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
