"""Preserve independent complete selected short-period water assessment."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_flat_exchange_reference import RAW,FIRST,load
from run_science03_active_continuation_reference import RAW as DIRECT
from run_science03 import RECORD,sha


def run():
    here=Path(__file__).parent;cases=((2,8),(4,8),(8,8),(16,8),(16,16),(16,32))
    values={};routes=[];maximum_error=D(0);maximum_quad=D(0);maximum_work=0;outside=[]
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-build.json'))
        assert build['recipe']['returncode']==0 and sha(build['executable'])==build['executable_sha256']
        assert build['source_sha256']==sha(here/'science03_flat_exchange_reference.f90')
        assert build['module_sha256']==sha(here/'science03_reference_gauss.f90')
        for n,ns in cases:
            prefix=f'{opt}-{n}'+(f'-source{ns}' if ns!=8 else '')
            v=load(RAW/(prefix+'-result.json'));values[opt,n,ns]=v
            assert v['status']=='INDEPENDENT_COMPLETE_SELECTED_PERIOD_EXCHANGE_AND_INVENTORY_ASSESSMENT_PASSED'
            assert v['source_sha256']==sha(here/'run_science03_flat_exchange_reference.py')
            assert v['reference_source_sha256']==build['source_sha256']
            assert v['maximum_assessment_work']<=20000 and len(v['records'])==n
            maximum_work=max(maximum_work,v['maximum_assessment_work'])
            errors=[abs(D(x)) for key in ('period_matrix_residual','period_macro_residual') for x in v[key]]
            errors.append(abs(D(v['period_boundary_ledger_difference'])))
            maximum_error=max(maximum_error,*errors)
            assert max(errors)<D('2e-14')
            for row in v['records']:
                assert max(abs(D(x)) for interval in row['physical_inventory_errors'].values() for x in interval)<D('2e-14')
                maximum_quad=max(maximum_quad,D(row['quadrature16_24_difference']))
                if not row['proposed_exchange_inside_analytic_enclosure']:
                    lower,upper=map(D,row['physical_inventory_errors']['exchange_ledger'])
                    outside.append(min(abs(lower),abs(upper)))
            r=load(RAW/(prefix+'-route.json'));assert r['returncode']==0 and 0<r['seconds']<20;routes.append(r)
        control=load(RAW/(opt+'-bound-controls.json'))
        assert control['source_sha256']==sha(here/'audit_science03_flat_exchange_bounds.py')
        assert control['actual_nonlinear_direct_clock_oracle_strictly_inside'] and control['maximum_direct_work']<=20000
        assert len(control['negative_controls'])==3 and all(c['refused'] for c in control['negative_controls'].values())
        maximum_work=max(maximum_work,control['maximum_direct_work'])
        r=load(RAW/(opt+'-bound-controls-route.json'));assert r['returncode']==0 and 0<r['seconds']<20;routes.append(r)
    for n,ns in cases:
        a,b=(values[opt,n,ns] for opt in ('O0','O2'))
        for key in ('records','period_boundary','period_exchange','period_matrix_residual','period_macro_residual',
                'period_boundary_ledger_difference','source_native_sha256','maximum_assessment_work'):
            assert a[key]==b[key]
    contract=dict(
        continuous_law='On this positive-deficit growing frame, point exchange=max(Phi,Darcy), Phi=A*(d+T(t)-T(b))**alpha/(2*sqrt(age)); Darcy=E*(H+material_depth), A=gamma*Smax/range**alpha.',
        raw_clock_bound='Each completed positive source grows with sqrt(age). A partial current-frame source is const*f**1.5*sum(w*v**2*(d0+delta*f*(1-v**2))**alpha). Its derivative is positive for increasing deficit, or when1.5-alpha*abs(delta)/min(d)>0. These margins are recomputed from every raw frame. Thus0<=T(b)<=T(t)<=T_end, where T_end is independently reconstructed from all raw material sources.',
        global_support='With Pmax=A*(dmax+T_end)**alpha/2 and Dmin=E(dmax)*H(dmin)>0, positive excess is confined to age<=(Pmax/Dmin)**2. Inherited activation material and each older full cohort are eliminated only when Pmax/sqrt(minimum_age)<Dmin.',
        new_material='For a current birth speed v, the infinite-age excess integral for constant P,D is P**2/D. At each time use Plo=A*d**alpha/2, Phi=A*(d+T_end)**alpha/2; Darcy lies between E*H and E*(H+v*amax) on possible positive support. Integrating v*Plo**2/[E*(H+v*amax)] and v*Phi**2/(E*H) gives lower/upper infinite-age totals. The finite startup omission is at most v*Pmax**4/(6*Dmin**3), subtracted from the lower total.',
        old_young_material='For previous birth speed v_old, bound all unresolved old-young positive excess by extending the finite material/time rectangle to the positive quadrant: v_old*integral_0^amax a*(Pmax/sqrt(a)-Dmin)da = v_old*Pmax**4/(6*Dmin**3). Its lower bound is zero.',
        whole_exchange='Add the independent whole-support Darcy time integral to these positive excess bounds. First activation, where Dmin=0 at its start, uses the earlier direct real128 nonlinear-clock oracle instead. No singular positive-D bound is applied there.',
        numerical_limits='Analytical contact/clock bounds are separate from numerical Gauss16/24 integration of smooth positive-deficit functions. Observed quadrature agreement is not a formal quadrature remainder or IEEE/libm proof. Native accepted states retain finite root/stock residuals, so proposed ledger values need not lie strictly inside the exact-path reference interval; all distances and independent inventories are checked against the unchanged2e-14cm criterion.')
    q=dict(status='INDEPENDENT_COMPLETE_SELECTED_REFINED_PERIOD_EXCHANGE_AND_INVENTORY_PASSED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        cases=[dict(steps=n,source_nodes=ns,matrix_residual=values['O2',n,ns]['period_matrix_residual'],
            macro_residual=values['O2',n,ns]['period_macro_residual'],exchange=values['O2',n,ns]['period_exchange']) for n,ns in cases],
        independent_analytical_contract=contract,O0_O2_independent_water_clock_and_all_step_results_exact=True,
        maximum_complete_period_inventory_error_cm=str(maximum_error),inventory_criterion_cm='2e-14',
        maximum_observed_Gauss16_24_difference_cm=str(maximum_quad),
        maximum_actual_work_per_independent_step_or_crosscheck=maximum_work,work_cap_per_independent_step=20000,
        route_cap_seconds=20,maximum_complete_period_route_seconds=max(r['seconds'] for r in routes),
        ledger_outside_exact_path_enclosure_count_across_O0_O2=len(outside),
        maximum_distance_of_ledger_outside_exact_path_enclosure_cm=str(max(outside,default=D(0))),
        direct_nonlinear_crosscheck=load(RAW/'O2-bound-controls.json'),
        changed_production=False,physical_law_changed=False,reference_history_interpolated_or_reset=False,
        root_or_water_criteria_relaxed=False,work_or_route_caps_increased=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['Same selected static1cm process and artificial explicit boundary event; no original field forcing/geometry qualification.',
            'This closes the independent full short-period exchange/inventory gate for the selected refined paths; it is not an absolute continuous-time trajectory solution.',
            'Physical matrix-grid convergence, general contact/geometry/options, scalable history, native Fortran host, canonical/day65/66/full applications remain open.'],
        next='Use the qualified short-process findings to define the production temporal/spatial operator and history integration contract in the existing native architecture. Retain the temporal invariant and all original field/full-application admission gates; avoid more unmotivated selected solver sweeps.')
    output=RECORD/'SCIENCE03_FLAT_EXCHANGE_REFERENCE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(RAW.iterdir()):
        if path.is_file():add('raw/'+path.name,path)
    for name in ('science03_flat_exchange_reference.f90','science03_reference_gauss.f90',
            'run_science03_flat_exchange_reference.py','audit_science03_flat_exchange_bounds.py',Path(__file__).name):add('source/'+name,here/name)
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-build.json'));add('native/'+opt+'/reference.exe',Path(build['executable']))
        for label,folder in (('first',FIRST),('direct',DIRECT)):
            receipt=folder/(opt+'-reference-build.json');add('inputs/'+opt+'-'+label+'-build.json',receipt)
            build=load(receipt);assert sha(build['executable'])==build['executable_sha256']
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_FLAT_TIME_REFINEMENT_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_FLAT_EXCHANGE_REFERENCE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_FLAT_EXCHANGE_REFERENCE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['flat_exchange_reference_qualification']=output.name
    status['science03']['flat_exchange_reference_preservation']='SCIENCE03_FLAT_EXCHANGE_REFERENCE_PRESERVATION.json'
    status['stage']='SELECTED_REFINED_PERIOD_INDEPENDENT_EXCHANGE_PASSED_PRODUCTION_OPERATOR_CONTRACT_OPEN'
    status['current_hypothesis']='Time/source-refined flat histories now pass independent complete short-period exchange/inventory assessment using raw nonlinear source history, analytical positive-contact bounds and real128 whole-Darcy quadrature. A direct nonlinear oracle lies strictly inside those bounds. O0/O2exact; no production/field admission. This completes the selected integrated-exchange gate, not absolute temporal accuracy or the full migration. Original day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_complete_period_inventory_error_cm','maximum_actual_work_per_independent_step_or_crosscheck','maximum_complete_period_route_seconds')}));print(json.dumps(receipt))


if __name__=='__main__':run()
