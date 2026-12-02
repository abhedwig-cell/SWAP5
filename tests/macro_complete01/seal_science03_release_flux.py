"""Preserve complete selected integrated release flux/root controls."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_integrated_release import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    routes=[];cases=[];native_refinements=[];proposal_work=[];reference_work=[]
    for denominator in (1024,2048):
        rows=[]
        for time_order,age_order in ((12,8),(16,12),(24,16)):
            pair=[]
            for opt in ('O0','O2'):
                label=f'{opt}-{time_order}-{age_order}-{denominator}';r=load(RAW/(label+'-result.json'));pair.append(r)
                route=load(RAW/(label+'-route.json'));assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
                assert r['status']=='SELECTED_INTEGRATED_RELEASE_ROOT_NUMERICALLY_LOCALIZED' and r['host_native_unchanged']
                assert r['work']<=20000 and r['kernel_sha256']==sha(Path(__file__).with_name('science03_integrated_release.py'))
                info=r['info'];p=info['proof'];assert abs(info['flux']['residual'])<2e-15
                assert max(abs(info['matrix_residual']),abs(info['macro_residual']))<2e-14
                assert D(p['residual_derivative_lower'])>0 and D(p['scaled_young_derivative_margin'][0])>0
                assert D(p['outer_log_ratio_derivative_upper'])<0 and D(p['early_residual_upper'])<0
                assert D(p['old_deep_margin'][0])>0 and D(p['old_top_final_margin'][0])>0
                assert info['entire_final_flux_uses_represented_theta_and_actual_native_birth_width']
                assert r['state']['active_source']['right']-r['state']['active_source']['left']==info['flux']['q']
                assert r['state']['active_reference']==info['flux']['K']
                assert info['numerical_candidate_only'] and not info['active_native_admitted'];proposal_work.append(r['work'])
            assert pair[0]['state']==pair[1]['state'] and pair[0]['info']==pair[1]['info'];rows.append(pair[1])
        assert all(r['state']==rows[0]['state'] for r in rows)
        changes=[abs(a['info']['flux']['excess']-b['info']['flux']['excess']) for a,b in zip(rows,rows[1:])]
        assert max(changes)<2e-20
        final=rows[-1];native=[]
        for order in (24,32):
            pair=[]
            for opt in ('O0','O2'):
                label=f'{opt}-reference-{denominator}-{order}';r=load(RAW/(label+'-result.json'));pair.append(r)
                route=load(RAW/(label+'-route.json'));assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
                assert r['status']=='INDEPENDENT_SELECTED_RELEASE_EXCHANGE_AND_INVENTORY_PASSED' and r['work']<=20000
                assert r['original_source_visits']==8
                assert max(abs(D(r['differences'][k])) for k in ('matrix','macro','exchange','boundary'))<D('2e-14')
                reference_work.append(r['work'])
            assert pair[0]['stdout']==pair[1]['stdout'] and pair[0]['differences']==pair[1]['differences'];native.append(pair[1])
        delta=abs(D(native[1]['values'][4])-D(native[0]['values'][4]));assert delta<D('2e-20')
        native_refinements.append(str(delta))
        cases.append(dict(duration=1/denominator,state=final['state'],root_residual_cm=final['info']['flux']['residual'],
            matrix_residual_cm=final['info']['matrix_residual'],macro_residual_cm=final['info']['macro_residual'],
            original_source_counter=final['state']['active_reference'],whole_Darcy_cm=final['info']['flux']['Jd'],
            absorption_excess_cm=final['info']['flux']['excess'],original_operator_exchange_cm=final['info']['flux']['J'],
            outer_contact_fraction=final['info']['flux']['outer_contact_fraction'],
            root_work=final['work'],contact_rate_modes=sorted(set(r['mode'] for r in final['info']['flux']['rate_rows'])),
            own_quadrature_refinement_changes_cm=changes,native_reference_changes_cm=str(delta),
            native_reference_differences=native[-1]['differences'],
            native_geometry_width_correction=final['info']['native_geometry_width_correction']))
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-reference-build.json'))
        assert build['source_sha256']==sha(Path(__file__).with_name('science03_integrated_release_reference.f90'))
        assert sha(build['executable'])==build['executable_sha256']
    q=dict(status='SELECTED_INTEGRATED_RELEASE_ROOT_AND_INDEPENDENT_EXCHANGE_WATER_CONTROLS_PASSED_NATIVE_EPOCH_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        O0_O2_native_provider_and_all_candidate_values_exact=True,cases=cases,
        max_proposal_work=max(proposal_work),max_independent_reference_work=max(reference_work),
        work_cap=20000,route_cap_seconds=20,max_route_seconds=max(r['seconds'] for r in routes),
        root_method='Recompute the full frozen-real existence/uniqueness/contact contract from current native physical state in the proposal counter. A whole-Darcy root only initializes the full max-law correction. A monotone outer contact cut and one proved young-age crossing align integration; inherited-wet excess is integrated analytically in material space. The actual nonlinear original finite8node source counter and Tbirth=K*b^p remain unchanged. The final full flux is recomputed at represented theta and actual native endpoint birth width before separate inventory checks.',
        independent_reference='Standalone Fortran real128 O0/O2 reads raw physical path/native coefficients/original8source weights, not any proposed flux/clock coefficient/contact root. Native Gauss generation, bisection and direct time quadrature compute complete Darcy plus old/new positive excess, active counter and both separate inventories.24/20and32/28time/age controls agree. These assessments do not lend work to the proposal.',
        preserved_initial_variant='before-native-geometry-reconciliation.zip retains initial sources/results/native references. Later exact endpoint-width reconciliation re-evaluates all accepted fluxes and K on actual native birth support, without changing stocks/pressure or physical law.',
        active_native_admitted=False,production_changed=False,original_periods_launched=0,
        original_day66_root='UNKNOWN',whole_scientific_route='C',canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['Same selected static1cmprocess with a deliberate post-fill boundary-head jump. No original field forcing or day66 root claim.',
            'Frozen-real continuum root/contact derivation plus independent numerical quadrature control, not a formal IEEE/libm/all-quadrature certificate.',
            'Quadrature refinement at two different endpoint times is not physical timestep-convergence qualification.',
            'No active-epoch native publication, own active continuation, active rejection/rollback/retry, overflow/topology/options/general geometry or production architecture admission yet.'],
        next='Implement the active epoch state/codec with full physical wet history and separate closed reference, preserving the represented-source recipe and explicit forcing event; qualify active native restore and complete continuation, true refusal/rollback/direct smaller retry. Full unsaturated/source/time/grid/geometry/options/architecture/canonical and original field applications remain.')
    output=RECORD/'SCIENCE03_RELEASE_FLUX_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('science03_integrated_release.py','run_science03_integrated_release.py','science03_integrated_release_reference.f90',
            'run_science03_integrated_release_reference.py','science03_reference_gauss.f90','seal_science03_release_flux.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for opt in ('O0','O2'):add('native/'+opt+'/reference.exe',Path(load(RAW/(opt+'-reference-build.json'))['executable']))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_INTEGRATED_RELEASE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_RELEASE_FLUX_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_RELEASE_FLUX_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['release_flux_qualification']=output.name
    status['science03']['release_flux_preservation']='SCIENCE03_RELEASE_FLUX_PRESERVATION.json'
    status['stage']='SELECTED_INTEGRATED_RELEASE_INDEPENDENT_FLUX_AND_WATER_PASSED_ACTIVE_NATIVE_OPEN'
    status['current_hypothesis']='Selected first drainage activation now numerically localizes the unique integrated max-law root. Actual native endpoint geometry/represented theta own every final flux and nonlinear birth counter. O0/O2candidate values exact, own flux quadrature refined, independent real128 native full exchange/active clock/separate water inventories pass. Native active-epoch continuation remains open. Production unchanged, original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','max_proposal_work','max_independent_reference_work','max_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
