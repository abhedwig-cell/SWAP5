"""One actual full-season CLI observation under the unchanged twenty-second cap."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

R=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('provider','bundle','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True)
    p.add_argument('--days',type=int,default=366)
    p.add_argument('--case-path',type=Path)
    p.add_argument('--default',action='store_true',help='Ordinary reference without optional private policy')
    p.add_argument('--compact',action='store_true',help='Opt-in compact candidate, same public model and deadline')
    a=p.parse_args();a.output.mkdir()
    case=a.case_path or a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
    argv=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER',
          '--experimental-project',str(case),'--original-output',
          '--reference-work',str(a.provider),'--kernel-opt',a.opt,'--donor-opt',a.opt,
          '--build-bundle',str(a.bundle),'--days',str(a.days),'--checkpoint-at',str(a.days),
          '--timeout-seconds','20','--output',str(a.output/'actual')]
    assert not(a.default and a.compact)
    if not a.default:argv+=['--private-state-policy','compact-module-state-v1' if a.compact else 'original-private-crop-root-heat-v1']
    report=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
                argv=argv,days=a.days,default_reference=a.default,BUILD_sha256=hashlib.sha256((a.bundle/'BUILD.json').read_bytes()).hexdigest())
    def save():(a.output/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    save();start=time.monotonic()
    with (a.output/'stdout').open('wb') as stdout,(a.output/'stderr').open('wb') as stderr:
        q=subprocess.run(argv,cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},timeout=90)
    report.update(returncode=q.returncode,outer_seconds=time.monotonic()-start)
    result=a.output/'actual/RESULT.json'
    if result.exists():report['actual_result']=json.loads(result.read_text())
    rows=a.output/'actual/daily.jsonl'
    report['actual_rows']=len(rows.read_text().splitlines()) if rows.exists() else 0
    report['status']='ACTUAL_REQUESTED_ROUTE_CLI_PASS' if q.returncode==0 and report['actual_result'].get('committed_days')==a.days else 'ACTUAL_FAILURE_OR_CENSOR_RETAINED'
    save();print(report['status'],a.opt,report['actual_rows'])


if __name__=='__main__':main()
