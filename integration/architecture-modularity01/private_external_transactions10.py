"""Actual public complete-native discard/retry/accept and disk recovery."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import threading
import time
import zipfile

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('bundle','provider','case','origin','output','trajectory'):p.add_argument('--'+n,required=True,type=Path)
    p.add_argument('--day',type=int,default=150);p.add_argument('--compact',action='store_true')
    p.add_argument('--policy',choices=('original-private-crop-root-heat-v1','compact-module-state-v1','compact-module-state-v2'))
    p.add_argument('--prepare-limit-seconds',type=float)
    a=p.parse_args();out=a.output.resolve();out.mkdir()
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    from daily_coupling import CoupledDailyColumn
    from experimental_project import load
    project=load(a.case,original_output=True);original=H(a.origin);build=H(a.bundle/'BUILD.json')
    if a.compact and a.policy not in (None,'compact-module-state-v1'):raise ValueError('Conflicting private state selections')
    policy=a.policy or ('compact-module-state-v1' if a.compact else 'original-private-crop-root-heat-v1')
    if a.compact or a.policy:
        from daily_coupling import validate_bundle
        meta,_=validate_bundle(a.bundle,a.provider,project)
        assert meta['identity']['private_process_state10']['policy']==policy
    report=dict(status='RUNNING',origin_sha256=original,BUILD_sha256=build,policy=policy)
    def save():(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    def prepare(column):
        if a.prepare_limit_seconds is None:return column.prepare()
        assert 0<a.prepare_limit_seconds<=20
        workers=[];expired=threading.Event();original_start=host.start_process
        def track(*args,**kwargs):
            process,log=original_start(*args,**kwargs);workers.append(process)
            if expired.is_set() and process.poll() is None:process.kill()
            return process,log
        def stop():
            expired.set()
            for process in workers:
                if process.poll() is None:process.kill()
        started=time.monotonic();timer=threading.Timer(a.prepare_limit_seconds,stop)
        host.start_process=track;timer.start()
        try:
            result=column.prepare()
            assert not expired.is_set(),'External prepare reached wall cap'
            return result
        finally:
            timer.cancel();host.start_process=original_start
            report.setdefault('prepare_events',[]).append(dict(seconds=time.monotonic()-started,
                limit_seconds=a.prepare_limit_seconds,censored=expired.is_set()))
            save()
    def images(path):
        with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in host.CHECKPOINT_FILES}
    def physics(row):return {k:v for k,v in row.items() if k not in ('revision','coupling','candidate_only','committed')}
    rows=[json.loads(s) for s in a.trajectory.read_text().splitlines()]
    save()
    c=CoupledDailyColumn(a.bundle,a.provider,out/'external',project,'private-process10',origin=a.origin,day=a.day,adopt_native=True)
    first=prepare(c);first_native=images(c._candidate[3]);assert physics(first.budget)==physics(rows[a.day])
    assert c.day==a.day and c.revision==0
    c.discard(first);assert c.day==a.day and c.revision==0 and H(a.origin)==original
    try:c.accept(first)
    except ValueError:report['stale_discarded_accept_refused']=True
    else:raise AssertionError('Discarded private candidate accepted')
    retry=prepare(c);assert retry.budget==first.budget;assert images(c._candidate[3])==first_native
    c.accept(retry);assert c.day==a.day+1 and c.revision==1
    disk=CoupledDailyColumn(a.bundle,a.provider,out/'cold',project,'private-process10',origin=c.checkpoint,day=a.day+1)
    hot=prepare(c);cold=prepare(disk)
    if not physics(hot.budget)==physics(cold.budget)==physics(rows[a.day+1]):
        report.update(status='ACTUAL_FAILURE_RETAINED',hot=hot.budget,cold=cold.budget,continuous=rows[a.day+1]);save()
        raise AssertionError('Repeated cold physical continuation differs')
    hot_native=images(c._candidate[3]);cold_native=images(disk._candidate[3]);assert hot_native==cold_native
    c.discard(hot);disk.discard(cold)
    assert H(a.origin)==original and H(a.bundle/'BUILD.json')==build
    report.update(status='ACTUAL_COMPLETE_NATIVE_EXTERNAL_DISCARD_RETRY_AND_COLD_PASS',
                  origin_day=a.day,immediate_retry_complete_native_exact=True,disk_recovery_complete_native_exact=True,
                  actual_warm_physical_receipts_exact=True,private_bytes=len(first_native['macro.bin'])-first_native['macro.bin'].index({'original-private-crop-root-heat-v1':b'S5PVT010','compact-module-state-v1':b'S5PVT014','compact-module-state-v2':b'S5PVT016'}[policy]),
                  complete_native={n:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()) for n,b in cold_native.items()})
    save();print(report['status'])


if __name__=='__main__':main()
