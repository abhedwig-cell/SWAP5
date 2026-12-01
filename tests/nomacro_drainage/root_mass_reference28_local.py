"""Actual CLI, full native endpoints and public transactions for root reference."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, sys, time, zipfile
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
from experimental_project import load
from root_mass_reference import POLICY,MAGIC
from daily_coupling import CoupledDailyColumn,validate_bundle
SHA=lambda b:hashlib.sha256(b).hexdigest()


def physical(row):
    # Ownership fields have explicit distinct caller/process semantics.
    return {k:v for k,v in row.items() if k not in ['column','committed','revision','candidate_only','coupling']}


def payload(path):
    with zipfile.ZipFile(path) as z:return {k:z.read(k) for k in ['result.end','macro.bin']}


def main():
    p=argparse.ArgumentParser()
    for key in ['reference-work','input','build-root','output']:p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True)
    p.add_argument('--days',type=int,default=32);a=p.parse_args()
    if not 32<=a.days<=400:p.error('Selected root-reference period must be32..400days')
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1')
    head=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','rev-parse','HEAD'],cwd=R).decode().strip()
    a.output.mkdir();report=dict(source=head,optimization=a.optimization,status='RUNNING',events=[],canonical_admission=False)
    def save():(a.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
    def call(label,cmd,expected=True):
        event=dict(label=label,command=list(map(str,cmd)));report['events'].append(event);save();start=time.perf_counter()
        with (a.output/(label+'.stdout')).open('wb') as stdout,(a.output/(label+'.stderr')).open('wb') as stderr:
            run=subprocess.run(event['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=300 if label=='compile' else 90)
        event.update(returncode=run.returncode,seconds=time.perf_counter()-start,stdout_sha256=SHA((a.output/(label+'.stdout')).read_bytes()),stderr_sha256=SHA((a.output/(label+'.stderr')).read_bytes()));save()
        assert (run.returncode==0)==expected,(label,run.returncode)
    base=[sys.executable,'-B',R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',a.input,
          '--experimental-time-step-policy','configured-dtmax-daily-v1','--experimental-root-mass-reference',POLICY,
          '--reference-work',a.reference_work,'--kernel-opt',a.optimization,'--donor-opt',a.optimization]
    try:
        bundle=a.build_root/'bundle'
        call('compile',base+['--build-only','--output',bundle])
        project=load(a.input,time_step_policy='configured-dtmax-daily-v1',root_mass_reference=POLICY)
        meta,case=validate_bundle(bundle,a.reference_work,project)
        assert meta['identity']['root_mass_reference']['policy']==POLICY
        call('primary',base+['--build-bundle',bundle,'--days',str(a.days),'--checkpoint-at','30','--output',a.output/'primary'])
        origin=a.output/'primary/accepted-column-1-day-30.zip';original_hash=SHA(origin.read_bytes())
        assert payload(origin)['macro.bin'][:8]==MAGIC
        call('cold31to32',base+['--build-bundle',bundle,'--days','32','--restart-day','30','--restart',origin,'--checkpoint-at','32','--output',a.output/'cold'])
        rows=[json.loads(l) for l in (a.output/'primary/daily.jsonl').read_text().splitlines()]
        cold=[json.loads(l) for l in (a.output/'cold/daily.jsonl').read_text().splitlines()]
        assert len(rows)==a.days and len(cold)==2
        assert all(dict(c,revision=c['revision']+30)==w for c,w in zip(cold,rows[30:]))
        column=CoupledDailyColumn(bundle,a.reference_work,a.output/'external',project,'root-corrected-'+a.optimization,origin=origin,day=30,adopt_native=True)
        trial=column.prepare();assert physical(trial.budget)==physical(rows[30]);native1=payload(column._candidate[3])
        assert native1['macro.bin'][:8]==MAGIC and not trial.budget['committed']
        column.discard(trial);assert column.day==30 and column.revision==0 and column.checkpoint==origin.resolve()
        assert not list((a.output/'external').glob('accepted-column-*.zip'))
        replay=column.prepare();assert replay.budget==trial.budget and payload(column._candidate[3])==native1
        accepted=column.accept(replay);assert column.day==31 and column.revision==1 and payload(accepted)==native1
        try:column.accept(trial)
        except ValueError:pass
        else:raise AssertionError('Discarded proposal unexpectedly accepted')
        recovered=CoupledDailyColumn(bundle,a.reference_work,a.output/'recovered',project,'root-corrected-'+a.optimization,origin=accepted,day=31)
        end=recovered.prepare();assert physical(end.budget)==physical(rows[31])
        assert payload(recovered._candidate[3])==payload(a.output/'cold/accepted-column-1-day-32.zip')
        recovered.discard(end);assert recovered.day==31
        assert SHA(origin.read_bytes())==original_hash
        with zipfile.ZipFile(origin) as z:
            parts={k:z.read(k) for k in z.namelist()}
        manifest=json.loads(parts['checkpoint.json']);parts['macro.bin']=b'S5WAT007'+parts['macro.bin'][8:]
        manifest['files']['macro.bin']=SHA(parts['macro.bin']);parts['checkpoint.json']=(json.dumps(manifest,indent=2)+'\n').encode()
        attack=a.output/'foreign-literal-native-valid-envelope.zip'
        with zipfile.ZipFile(attack,'x') as z:
            for name,data in parts.items():z.writestr(name,data)
        call('compiled-old-native-refusal',base+['--build-bundle',bundle,'--days','31','--restart-day','30','--restart',attack,'--output',a.output/'foreign-native'],False)
        journal=a.output/'foreign-native/daily.jsonl'
        assert not journal.exists() or not journal.read_bytes().strip()
        for label,loaded in [('wrong-policy','not-a-root-reference'),('literal-reference',None)]:
            if loaded is None:
                originalproject=load(a.input,time_step_policy='configured-dtmax-daily-v1')
                try:validate_bundle(bundle,a.reference_work,originalproject)
                except ValueError:pass
                else:raise AssertionError('Corrected bundle accepted by literal project')
            else:
                try:load(a.input,time_step_policy='configured-dtmax-daily-v1',root_mass_reference=loaded)
                except ValueError:pass
                else:raise AssertionError('Unknown reference accepted')
        report.update(status='ACTUAL_CORRECTED_ROOT_CLI_COLD_NATIVE_DISCARD_REPLAY_ACCEPT_RECOVERY_AND_FOREIGN_NATIVE_PASS',
            actual_BUILD_sha256=SHA((bundle/'BUILD.json').read_bytes()),actual_origin_sha256=original_hash,
            actual_accepted31_sha256=SHA(accepted.read_bytes()),primary_days=a.days,exact_cold_days=2,
            public_trial_days=3,complete_native_replay_accept_and_recovered_endpoints=True,
            old_literal_codec_refused_by_real_consumer=True,whole_science='NOT_QUALIFIED')
    except Exception as exc:report.update(status='FAILED_NOT_QUALIFIED',error=repr(exc));raise
    finally:save()
    print(report['status'])

if __name__=='__main__':main()
