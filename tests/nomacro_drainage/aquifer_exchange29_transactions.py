"""Actual public accept/discard/replay/recovery inside the unchanged RIA period."""
import argparse,json,subprocess,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from explicit_bottom9_runtime import m
from daily_coupling import CoupledDailyColumn
from age_calendar_controls import physical


def controls(profile,reference,out,origin_day=2):
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    prior=json.loads((profile/'RESULT.json').read_text())
    assert prior['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
    project=m.e.load(prior['input_root'],original_output=True,time_step_policy=prior.get('time_step_policy','original-adaptive-day-seed-v1'),water_polish_policy=prior.get('water_polish_policy',m.h.ALWAYS_WATER_POLISH))
    build=Path(prior['build_root']);m.validate_bundle(build,reference,project)
    assert origin_day in (2,15) and prior['days']>=origin_day+2
    full=profile/'trajectory';data=m.rows(full);source=full/('accepted-column-1-day-'+str(origin_day)+'.zip');digest=m.sha(source)
    out.mkdir();q=dict(status='RUNNING_ACTUAL_RIA12_TRANSACTIONS',actual_observer=head,actual_binary_producer_source=prior['actual_binary_producer_source'],actual_profile_source=prior['actual_source'],actual_BUILD_sha256=m.sha(build/'BUILD.json'),origin_day=origin_day,actual_controller_raw_sha256=m.sha(Path(__file__)),controller_in_Git_at_execution=True,compiler_executions=0,full_periods_replayed=0,canonical_admission=False)
    save=lambda:(out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');save()
    try:
        column=CoupledDailyColumn(build,reference,out/'external',project,'original-output',origin=source,day=origin_day,adopt_native=True)
        trial=column.prepare();assert physical(trial)==m.physical([data[origin_day]])
        column.discard(trial);assert column.day==origin_day
        replay=column.prepare();assert replay.budget==trial.budget;column.accept(replay)
        recovered=CoupledDailyColumn(build,reference,out/'recovered',project,'original-output',origin=column.checkpoint,day=origin_day+1)
        endpoint=recovered.prepare();assert physical(endpoint)==m.physical([data[origin_day+1]]);recovered.discard(endpoint)
        assert m.sha(source)==digest
        endpoints=[]
        for relative,day in [('external/trial-1/accepted-column-1-day-'+str(origin_day+1)+'.zip',origin_day+1),('external/trial-2/accepted-column-1-day-'+str(origin_day+1)+'.zip',origin_day+1),('external/accepted-column-1-day-'+str(origin_day+1)+'.zip',origin_day+1),('recovered/trial-1/accepted-column-1-day-'+str(origin_day+2)+'.zip',origin_day+2)]:
            with zipfile.ZipFile(out/relative) as actual,zipfile.ZipFile(full/('accepted-column-1-day-'+str(day)+'.zip')) as expected:
                for name in ['macro.bin','result.end']:assert actual.read(name)==expected.read(name),(relative,name)
            endpoints.append(dict(path=relative,day=day,complete_native_and_original_end_exact=True))
        q['complete_public_native_endpoints']=endpoints
        q.update(status='ACTUAL_RIA12_DISCARD_REPLAY_ACCEPT_AND_RECOVERED_FOLLOWING_DAY_PASS',discard_no_day_advance=True,replay_exact=True,accept_exact=True,recovered_next_day_exact=True,origin_unchanged=True)
    except Exception as error:q.update(status='FAILED_ACTUAL_RIA12_TRANSACTIONS_NOT_QUALIFIED',error=repr(error));raise
    finally:save()
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
    return q


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['profile','reference-work','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--origin-day',type=int,choices=[2,15],default=2)
    a=p.parse_args();print(controls(a.profile,a.reference_work,a.output,a.origin_day)['status'],flush=True)
