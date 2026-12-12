"""Actual active-tillage host trajectory and exact own cold/output windows."""
import argparse,hashlib,json,subprocess,sys,time,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from original_output_files import compare
from groundwater_water_output import metadata as output_metadata
from active_tillage43 import SATURATED_POLICY as POLICY,metadata,table
from datetime import date
SHA=lambda b:hashlib.sha256(b).hexdigest()

def own(build,reference,project,full,data,start,end,out,existing=None):
    meta,case=m.validate_bundle(build,reference,project)
    source=full/f'accepted-column-1-day-{start}.zip';digest=m.sha(source)
    reused=existing is not None
    if reused:
        out=existing;seconds=0.0
    else:
        origin=out.with_name(out.name+'-origin');receipt=m.h.verify_checkpoint(source,start,meta['binding'],origin);out.mkdir()
        result,seconds=m.bounded(90,lambda:m.h.run(m.h.executable(build,'day_donor'),m.h.executable(build,'day_kernel'),case,out,end,checkpoint_day=start,origin=origin,origin_receipt=receipt,runtime=True,publish_day=end,checkpoint_binding=meta['binding'],model=project.model,project=project))
        assert result['first_refusal'] is None,result
    actual=m.rows(out);m.check(actual);expected=data[start:end]
    # Compare every physical observation, including the always-emitted tillage
    # memory. The extra complete-state receipt is present only on checkpoint
    # days. Keep the original dictionaries/streams unchanged and check all
    # overlapping complete receipts and exact complete native endpoints below.
    for warm,cold in zip(expected,actual):
        if 'active_tillage_state' in warm and 'active_tillage_state' in cold:
            assert warm['active_tillage_state']==cold['active_tillage_state']
    view=lambda rows:m.physical([{k:v for k,v in row.items() if k!='active_tillage_state'} for row in rows])
    assert len(actual)==end-start and view(actual)==view(expected)
    with zipfile.ZipFile(full/f'accepted-column-1-day-{end}.zip') as a,zipfile.ZipFile(out/f'accepted-column-1-day-{end}.zip') as b:
        assert a.read('macro.bin')[:8]==m.e.auxiliary_magic(project)
        for name in ['result.end','macro.bin']:assert a.read(name)==b.read(name),name
    outputs=compare(full/'original',out/'original',output_metadata(project),start,end,project.start_date)
    assert m.sha(source)==digest
    return dict(start=start,end=end,exact_physical=True,exact_complete_native=True,exact_user_output=outputs,origin_unchanged=True,seconds=seconds,actual_output=str(out),reused_existing_actual_cold_window=reused,optional_checkpoint_metadata_not_a_physical_observation=True)

def main():
    p=argparse.ArgumentParser()
    for name in ['input','reference-work','bundle','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--binary-producer',required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True)
    p.add_argument('--days',type=int,choices=[2,35],default=35);p.add_argument('--reuse-trajectory-from-profile',type=Path)
    p.add_argument('--water-polish-policy',choices=['strict-water-always-polish-v1','tillage-strict-water-1e-12-polish48-v1','tillage-strict-water-1e-12-pond-jacobian48-v2','tillage-cauchy-strict-water-1e-12-pond-jacobian48-v3'],default='strict-water-always-polish-v1');a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--','app','src','tools','tests','reference')
    assert not git('diff','--name-only',a.binary_producer,head,'--','app','src','tools','reference'),'Changed actual program dependency; cannot reuse original binary'
    project=m.e.load(a.input,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference=POLICY,water_polish_policy=a.water_polish_policy)
    a.output.mkdir();meta,case=m.validate_bundle(a.bundle,a.reference_work,project)
    build=(a.bundle/'BUILD.json').read_bytes();assert all('-'+a.optimization in meta['identity'][key] for key in ['kernel_flags','donor_flags'])
    q=dict(status='RUNNING_ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_NOT_QUALIFIED',actual_observer_source=head,actual_binary_producer_source=a.binary_producer,actual_BUILD_sha256=SHA(build),controller_sha256=SHA(Path(__file__).read_bytes()),case=a.input.name,optimization=a.optimization,days=a.days,input_root=str(a.input),input_inventory=m.e.inventory(a.input),build_root=str(a.bundle),selected=metadata(project),unchanged_production_source_bridge=True,BUILD_SOURCE_or_native_rewritten=False,canonical_admission=False)
    save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
    start=time.perf_counter();save()
    try:
        if a.days==2:windows=[(1,2)]
        else:
            text=(a.input/'swap.swp').read_text(encoding='cp1252')
            event_days=[(date.fromisoformat(v['DATE_TILLAGE'])-date.fromisoformat(project.start_date)).days+1 for v in table(text,'DATE_TILLAGE')]
            windows=sorted(set([(max(1,v-2),min(a.days,v+1 if v>1 else 3)) for v in event_days if v<=a.days]+[(32,35)]))
        snapshots=set(range(1,a.days+1))
        if a.reuse_trajectory_from_profile:
            prior_raw=(a.reuse_trajectory_from_profile/'RESULT.json').read_bytes();prior=json.loads(prior_raw)
            assert prior['actual_binary_producer_source']==a.binary_producer and prior['actual_BUILD_sha256']==SHA(build)
            assert prior['optimization']==a.optimization and prior['days']==a.days and dict(prior['input_inventory'])==dict(q['input_inventory'])
            assert prior['trajectory']['status']=='SHORT_PASS' and prior['trajectory']['days']==a.days
            full=a.reuse_trajectory_from_profile/'trajectory';data=m.rows(full);m.check(data)
            q['trajectory']=prior['trajectory'];q['reused_actual_warm_profile']=dict(path=str(a.reuse_trajectory_from_profile),original_RESULT_sha256=SHA(prior_raw),original_observer_status=prior['status'],original_observer_error=prior.get('error'),original_records_rewritten=False)
        else:
            full=a.output/'trajectory';q['trajectory'],data=m.trajectory(a.bundle,a.reference_work,project,full,a.days,snapshots,180)
        if a.days==35:
            positive=[int(v['day']) for v in data if v.get('active_tillage_state',{}).get('nraidt',0)>0 and v['day']<=33]
            if not positive:raise ValueError('Multi-type host did not exercise nonzero original reconsolidation forcing')
            extra=(positive[0],positive[0]+2)
            if extra not in windows:windows.append(extra)
            q['nonzero_original_nraidt_cold_origin_day']=positive[0]
            assert len({tuple(v['active_tillage_memory'][3:]) for v in data})>1,'Reconsolidation density stayed inactive'
        q['cold']=[];save()
        for low,high in windows:
            existing=(a.reuse_trajectory_from_profile/('own-'+str(low))) if a.reuse_trajectory_from_profile else None
            if existing is not None and not (existing/f'accepted-column-1-day-{high}.zip').is_file():existing=None
            q['cold'].append(own(a.bundle,a.reference_work,project,full,data,low,high,a.output/('own-'+str(low)),existing));save()
        q['status']='ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_PHYSICAL_NATIVE_EXACT_COLD_AND_ORIGINAL_OUTPUT_PASS_NOT_ADMITTED'
    except Exception as error:q.update(status='FAILED_ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_NOT_QUALIFIED',error=repr(error));raise
    finally:q['seconds']=time.perf_counter()-start;save()
    assert git('rev-parse','HEAD').decode().strip()==head and (a.bundle/'BUILD.json').read_bytes()==build
    print(q['status'],a.input.name,a.optimization,a.days,q['seconds'],flush=True)

if __name__=='__main__':main()
