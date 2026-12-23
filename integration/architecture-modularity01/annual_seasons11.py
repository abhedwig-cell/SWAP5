"""Complete original annual seasons with explicit immutable accepted cold handoffs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('provider','bundle','case','first-year','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True)
    p.add_argument('--default',action='store_true')
    a=p.parse_args();out=a.output.resolve();out.mkdir()
    first=a.first_year;first_result=json.loads((first/'RESULT.json').read_text())
    assert first_result['committed_days']==366 and first_result['first_refusal'] is None
    origin=first/'accepted-column-1-day-366.zip';assert origin.is_file()
    report=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
                original_first_year=str(first),opt=a.opt,events=[],scope='Five complete annual seasons, explicit fresh-process accepted yearly cold; not a whole1827 CLI speed PASS')
    def save():(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    rows=[json.loads(s) for s in (first/'daily.jsonl').read_text().splitlines()]
    save()
    try:
        start=366
        for year,end in zip(range(1981,1985),(731,1096,1461,1827)):
            target=out/str(year);before=H(origin)
            argv=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER',
                  '--experimental-project',str(a.case),'--original-output','--reference-work',str(a.provider),
                  '--kernel-opt',a.opt,'--donor-opt',a.opt,'--build-bundle',str(a.bundle),
                  '--restart',str(origin),'--restart-day',str(start),'--days',str(end),'--checkpoint-at',str(end),
                  '--timeout-seconds','20','--output',str(target)]
            if not a.default:argv+=['--private-state-policy','original-private-crop-root-heat-v1']
            event=dict(year=year,first=start,last=end,origin_sha256=before,argv=argv,status='RUNNING');report['events'].append(event);save();tick=time.monotonic()
            with (out/(str(year)+'.stdout')).open('wb') as stdout,(out/(str(year)+'.stderr')).open('wb') as stderr:
                q=subprocess.run(argv,cwd=R,stdout=stdout,stderr=stderr,timeout=90,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
            event.update(returncode=q.returncode,outer_seconds=time.monotonic()-tick,status='ACTUAL_ANNUAL_COLD_PASS' if q.returncode==0 else 'ACTUAL_FAILURE_RETAINED');save()
            assert H(origin)==before
            if q.returncode:raise RuntimeError((year,q.returncode))
            result=json.loads((target/'RESULT.json').read_text());assert result['first_refusal'] is None and result['committed_days']==end-start
            event['model_and_controller_seconds']=result['model_and_controller_seconds']
            assert event['model_and_controller_seconds']<20
            new=[json.loads(s) for s in (target/'daily.jsonl').read_text().splitlines()]
            assert len(new)==end-start and all(r['committed'] for r in new)
            assert max(abs(r['independent_residual_cm']) for r in new)<=1e-10
            rows.extend(new);origin=target/f'accepted-column-1-day-{end}.zip';start=end;save()
            print('ANNUAL_COLD_PASS',a.opt,year,flush=True)
        assert [r['day'] for r in rows]==list(range(1,1828))
        (out/'ALL_DAYS.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
        report.update(status='ACTUAL_FIVE_COMPLETE_ANNUAL_COLD_SEASONS_PASS',days=len(rows),years=5)
    except Exception as error:
        report.update(status='ACTUAL_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()


if __name__=='__main__':main()
