"""Preserve actual active native continuation, own cycle and independent water."""
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_continued_active_native import RAW
from run_science03 import RECORD,sha


def load(p):return json.loads(p.read_text())


def run():
    modes=('direct-2048','direct-4096','reject','cold','cycle','cycle-cold');routes=[]
    data={opt:{m:load(RAW/(opt+'-'+m+'-result.json')) for m in modes} for opt in ('O0','O2')}
    for opt in data:
        for mode in modes:
            value=data[opt][mode];r=load(RAW/(opt+'-'+mode+'-route.json'))
            assert r['returncode']==0 and 0<r['seconds']<20;routes.append(r)
            assert value['status']=='SELECTED_ACTUAL_CONTINUED_ACTIVE_NATIVE_CONTROL_PASSED'
            assert value['kernel_sha256']==sha(Path(__file__).with_name('science03_continued_active_native.py'))
        for mode in modes[:4]:
            d=data[opt][mode]['details'];assert d['info']['work']<=20000
            assert d['info']['selected_native_followup'] and d['previous_physical_state_unchanged'] and d['original_activation_preserved']
            assert d['proposal_atomicity_and_consumption_pass']
        reject=data[opt]['reject']['details'];failure=reject['real_continuation_refusal']
        assert failure['work']==2001 and failure['rate_queries']==41 and failure['age_queries']==1396
        assert failure['active_progress']['existing_reference']>0 and reject['rollback_native_exact'] and reject['direct_smaller_retry_exact']
        cold=data[opt]['cold']['details'];assert cold['actual_fresh_process_cold_water_followup_exact'] and len(cold['negative_native_controls'])==15
        cycle=data[opt]['cycle']['details'];trace=cycle['trace']
        assert [x['phase'] for x in trace]==['fill','saturated','saturated','new_activation','same_activation_continuation']
        assert cycle['all_proposals_within20k'] and max(x['work'] for x in trace)<=20000
        assert cycle['closed_history_unchanged'] and cycle['positive_saturated_followups']==2 and cycle['original_activation_preserved']
        assert trace[-1]['activation_time']==trace[-2]['activation_time'] and trace[-1]['active_reference']>trace[-2]['active_reference']>0
        assert trace[0]['closed_reference']==trace[1]['closed_reference']==trace[2]['closed_reference']
        assert all(trace[i]['exchange']<0 for i in (1,2))
        assert data[opt]['cycle-cold']['details']['actual_cycle_cold_water_followup_exact']
    for mode in modes:assert data['O0'][mode]['details']==data['O2'][mode]['details']
    for suffix in ('direct-2048','direct-4096','cycle-first-active','cycle'):
        assert (RAW/('O0-'+suffix+'.bin')).read_bytes()==(RAW/('O2-'+suffix+'.bin')).read_bytes()
    cycle_refs=[];max_independent_work=0
    for kind,orders in (('release',(24,32)),('continuation',(12,16))):
        values=[]
        for order in orders:
            pair=[]
            for opt in ('O0','O2'):
                label=f'{opt}-cycle-reference-{kind}-{order}';value=load(RAW/(label+'-result.json'));pair.append(value)
                route=load(RAW/(label+'-route.json'));assert route['returncode']==0 and 0<route['seconds']<20;routes.append(route)
                assert value['status']=='OWN_CYCLE_INDEPENDENT_NONLINEAR_EXCHANGE_AND_INVENTORY_PASSED' and value['work']<=20000
                assert max(abs(D(value['differences'][k])) for k in ('matrix','macro','exchange_ledger'))<D('2e-14')
                assert abs(D(value['differences']['source_counter']))<D('1e-18');max_independent_work=max(max_independent_work,value['work'])
            assert pair[0]['stdout']==pair[1]['stdout'] and pair[0]['differences']==pair[1]['differences'];values.append(pair[1])
        change=abs(D(values[0]['values'][4])-D(values[1]['values'][4]));assert change<D('2e-20')
        cycle_refs.append(dict(phase=kind,native_quadrature_exchange_change_cm=str(change),
            independent_water_clock_differences=values[-1]['differences'],native_work=values[-1]['work'],
            executable_sha256=values[-1]['reference_executable_sha256']))
    q=dict(status='SELECTED_ACTUAL_ACTIVE_NATIVE_FOLLOWUP_ROLLBACK_COLD_RESTART_AND_OWN_CYCLE_QUALIFIED',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        O0_O2_native_provider_and_all_checkpoint_bytes_exact=True,native_format='S3A00002',
        source_native_sha256=data['O2']['direct-4096']['source_native_sha256'],
        cold_followup_native_sha256=data['O2']['direct-4096']['details']['native_sha256'],
        accepted_proposal_work=[data['O2'][m]['details']['info']['work'] for m in ('direct-2048','direct-4096')],
        work_cap=20000,route_cap_seconds=20,max_route_seconds=max(r['seconds'] for r in routes),
        immutable_previous_physical_history=True,original_activation_preserved=True,
        history_contract='The exact first-active/physical-saturated/closed-source parent is retained. The next actual material frame binds theta, physical birth support and current common nonlinear reference. Original activation stays unchanged. Published active endpoint is reconstructed bit-for-bit from completed8source increments and nonlinear current8partial source; actual birth references reconstruct from the same raw16source recipe. No affine clock or reset is installed.',
        true_active_continuation_refusal=data['O2']['reject']['details']['real_continuation_refusal'],
        rollback_native_exact=True,direct_smaller_retry_exact=True,actual_fresh_process_cold_water_followup_exact=True,
        negative_native_controls=data['O2']['cold']['details']['negative_native_controls'],
        single_use_atomic_proposals_qualified=True,
        own_short_trajectory=data['O2']['cycle']['details']['trace'],
        own_trajectory_initial_native_sha256=data['O2']['cycle']['details']['initial_native_sha256'],
        own_cycle_closed_history_unchanged=True,own_cycle_positive_duration_saturated_steps=2,
        own_cycle_active_cold_water_followup_exact=True,own_cycle_full_native_memory=load(RAW/'O2-cycle-memory.json'),
        independent_own_cycle_controls=cycle_refs,max_independent_own_cycle_work=max_independent_work,
        independent_scope='Both actual unsaturated steps after the two positive-duration saturated steps are independently recomputed by standalone real128 Fortran O0/O2 from raw native physical/source inputs, with quadrature refinement. Complete source counter, exchange ledger and separate water inventories pass. The continuation reference directly visits original16sources for every nonzero clock query. Earlier exact initial fill and saturated operator controls remain linked by preserved source/clock/physical history.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False,
        limitations=['Selected1cmprocess using original layer1 hydraulic/Parlange parameters and an explicit process-control boundary jump. This is not original field geometry or forcing.',
            'One active water continuation after the first activation. General arbitrary-length active histories, repeated saturation cycles, overflow/perched/attached topology and the full option/geometry surface remain open.',
            'Root/contact frozen-real bounds and independent numerical references are separate from IEEE/libm/all-quadrature proof and full source/time/spatial convergence.',
            'Prototype state/codec/transaction code remains Python with isolated native providers and reference programmes; full native Fortran host architecture/canonical integration remains.',
            'No original day66, full481, final full coldstart or independent full application qualified.'],
        next='Establish physical timestep and source/spatial convergence for the integrated original-law trajectory. Extend the active history owner with bounded reusable source preparation and complete contact guards where needed, without resetting activation or increasing work/route caps. Then complete general geometry/options, native host architecture/canonical reconciliation and the original full applications.')
    output=RECORD/'SCIENCE03_CONTINUED_ACTIVE_NATIVE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        content=path.read_bytes();digest=hashlib.sha256(content).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(content)));blobs[member]=content
    for p in sorted(RAW.iterdir()):
        if p.is_file():add('raw/'+p.name,p)
    for name in ('science03_continued_active_native.py','run_science03_continued_active_native.py',
            'audit_science03_continued_cycle_reference.py','seal_science03_continued_active_native.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=load(RECORD/'SCIENCE03_ACTIVE_CONTINUATION_FLUX_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_CONTINUED_ACTIVE_NATIVE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for member,content in blobs.items():z.writestr(member,content)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            content=z.read(row['member']);assert len(content)==row['bytes'] and hashlib.sha256(content).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_CONTINUED_ACTIVE_NATIVE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['continued_active_native_qualification']=output.name
    status['science03']['continued_active_native_preservation']='SCIENCE03_CONTINUED_ACTIVE_NATIVE_PRESERVATION.json'
    status['stage']='SELECTED_ACTUAL_ACTIVE_NATIVE_COLD_FOLLOWUP_AND_OWN_PHASE_TRAJECTORY_PASSED'
    status['current_hypothesis']='Selected original-law active continuation now has an accepted typed two-frame native state. True active refusal rolls back byte-exact and smaller retry matches direct. Fresh-process cold water followup and complete source memory are exact. Own fill/two saturated steps/activation/same-activation continuation passes O0/O2inside20seconds and20kperproposal; independent real128 controls verify both own-cycle unsaturated steps. Full timestep/source/spatial/general history/geometry/options/native architecture/field gates remain open; day66 UNKNOWN, science RouteC.'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','accepted_proposal_work','max_route_seconds','max_independent_own_cycle_work')}));print(json.dumps(receipt))


if __name__=='__main__':run()
