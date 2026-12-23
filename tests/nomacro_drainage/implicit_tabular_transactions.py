"""Actual new monthly implicit CDE reader through existing accept/discard API."""
import argparse,json,subprocess
from pathlib import Path
from implicit_tabular_runtime import R,m,POLICY
from cde_clock_controls import transactions


def main():
    p=argparse.ArgumentParser()
    for name in ('profile','reference-work','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();git=lambda *x:subprocess.check_output(['git',*x],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    prior=json.loads((a.profile/'RESULT.json').read_text())
    assert prior['status']=='ACTUAL_ORIGINAL_IMPLICIT_TABULAR_PHYSICAL_NATIVE_COLD_PASS_NOT_CANONICALLY_ADMITTED'
    assert prior['case']=='soil-tables' and prior['days']==1096
    build=Path(prior['build_root']);project=m.e.load(prior['input_root'],soil_table_policy=POLICY,original_output=True)
    m.validate_bundle(build,a.reference_work,project)
    a.output.mkdir();q=dict(status='RUNNING_ACTUAL_IMPLICIT_TABULAR_CDE_TRANSACTIONS',actual_observer=head,
        actual_binary_producer=prior['actual_binary_producer_source'],actual_full_period_observer=prior['actual_source'],
        actual_BUILD_sha256=m.sha(build/'BUILD.json'),reused_literal_controller='tests/nomacro_scheduled_subsurface/cde_clock_controls.py:transactions',
        literal_controller_sha256=m.sha(R/'tests/nomacro_scheduled_subsurface/cde_clock_controls.py'),
        compiler_executions=0,full_periods_replayed=0,canonical_admission=False)
    save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
    save()
    try:
        q['transactions']=transactions(build,a.reference_work,project,a.profile/'trajectory',a.output/'actual')
        assert all(value is True for value in q['transactions'].values())
        assert git('rev-parse','HEAD').decode().strip()==head
        assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
        q['status']='ACTUAL_IMPLICIT_TABULAR_CDE_DISCARD_REPLAY_ACCEPT_AND_RECOVERY_PASS'
    except Exception as error:q.update(status='FAILED_ACTUAL_IMPLICIT_TABULAR_CDE_TRANSACTIONS',error=repr(error));raise
    finally:save()
    print(q['status'],prior['optimization'],flush=True)


if __name__=='__main__':main()
