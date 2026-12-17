"""Annual boundary public rollback with the original20s cap per actual day request."""
import argparse
import json
from pathlib import Path
import sys
import threading
import time
import traceback

R=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('provider','bundle','case','origin','trajectory','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--day',type=int,default=366)
    p.add_argument('--compact',action='store_true')
    a=p.parse_args();a.output.mkdir()
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    from daily_coupling import CoupledDailyColumn
    import private_external_transactions10 as original
    report=dict(status='RUNNING',scope='Four actual public day proposals; each original model/controller request independently capped20s. Whole multi-proposal setup time is not a single day request.',requests=[])
    def save():(a.output/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    actual_prepare=CoupledDailyColumn.prepare;start_process=host.start_process
    def guarded_prepare(self,*args,**kwargs):
        processes=[];expired=threading.Event();tick=time.monotonic()
        def track(*args,**kwargs):
            process,log=start_process(*args,**kwargs);processes.append(process);return process,log
        def stop():
            expired.set()
            for process in processes:
                if process.poll() is None:process.kill()
        host.start_process=track;timer=threading.Timer(20,stop);timer.start()
        try:
            result=actual_prepare(self,*args,**kwargs)
            seconds=time.monotonic()-tick
            assert not expired.is_set() and seconds<20
            report['requests'].append(dict(origin_day=self.day,seconds=seconds,under_original20s_cap=True));save()
            return result
        finally:
            timer.cancel();host.start_process=start_process
            for process in processes:
                if process.poll() is None:process.kill()
    save();CoupledDailyColumn.prepare=guarded_prepare;argv=sys.argv
    try:
        sys.argv=['private_external_transactions10.py',*[v for name in ('provider','bundle','case','origin','trajectory') for v in ('--'+name,str(getattr(a,name)))],
                  '--day',str(a.day),'--output',str(a.output/'actual')]
        if a.compact:sys.argv+=['--compact']
        original.main()
        assert len(report['requests'])==4
        report['status']='ACTUAL_ANNUAL_PUBLIC_ROLLBACK_RETRY_REPEATED_COLD_PASS'
    except Exception as error:
        report.update(status='ACTUAL_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:
        sys.argv=argv;CoupledDailyColumn.prepare=actual_prepare;host.start_process=start_process;save()
    print(report['status'])


if __name__=='__main__':main()
