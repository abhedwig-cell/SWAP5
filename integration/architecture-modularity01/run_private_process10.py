"""Actual ordinary build/direct/prefix/cold execution of private owner state."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
import zipfile

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--provider',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--opt',choices=('O0','O2'),required=True)
    p.add_argument('--case',choices=('2.grassgrowth','1.hupselbrook','4.salinitystress-04dS'),default='2.grassgrowth')
    p.add_argument('--case-path',type=Path)
    p.add_argument('--days',type=int,default=3)
    p.add_argument('--cut',type=int,default=2)
    p.add_argument('--build',type=Path)
    p.add_argument('--policy',choices=('original-private-crop-root-heat-v1',
                                      'compact-module-state-v1','compact-module-state-v2'))
    a=p.parse_args();out=a.output.resolve();out.mkdir()
    case=a.case_path or a.provider/'distribution/SWAP_4.3.1/cases'/a.case
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    from private_process_state10 import POLICY
    from experimental_project import load
    project=load(case,original_output=True)
    policy=a.policy or POLICY
    command=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model',project.model,
             '--experimental-project',str(case),'--original-output','--private-state-policy',policy,
             '--reference-work',str(a.provider),'--kernel-opt',a.opt,'--donor-opt',a.opt]
    report=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
                opt=a.opt,case=a.case,days=a.days,cut=a.cut,policy=policy,events=[])
    def save():(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(label,extra):
        tick=time.monotonic();argv=[*command,*map(str,extra),'--output',str(out/label)]
        row=dict(label=label,argv=argv);report['events'].append(row);save()
        with (out/(label+'.stdout')).open('wb') as stdout,(out/(label+'.stderr')).open('wb') as stderr:
            q=subprocess.run(argv,cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},timeout=180)
        row.update(returncode=q.returncode,seconds=time.monotonic()-tick);save()
        if q.returncode:raise RuntimeError((label,q.returncode))
    save()
    try:
        bundle=a.build.resolve() if a.build else out/'bundle'
        if not a.build:run('bundle',['--build-only'])
        run('direct',['--build-bundle',bundle,'--days',a.days,'--checkpoint-at',a.days,'--timeout-seconds',20])
        run('prefix',['--build-bundle',bundle,'--days',a.cut,'--checkpoint-at',a.cut,'--timeout-seconds',20])
        origin=out/'prefix'/f'accepted-column-1-day-{a.cut}.zip';digest=H(origin)
        run('cold',['--build-bundle',bundle,'--days',a.days,'--checkpoint-at',a.days,'--restart',origin,'--restart-day',a.cut,'--timeout-seconds',20])
        assert H(origin)==digest
        for label in ('direct','prefix','cold'):
            r=json.loads((out/label/'RESULT.json').read_text());assert r['first_refusal'] is None
        end=f'accepted-column-1-day-{a.days}.zip'
        with zipfile.ZipFile(out/'direct'/end) as x,zipfile.ZipFile(out/'cold'/end) as y:
            for n in host.CHECKPOINT_FILES:assert x.read(n)==y.read(n),('Cold native differs',n)
        rows=lambda label:[json.loads(s) for s in (out/label/'daily.jsonl').read_text().splitlines()]
        direct=rows('direct');cold=rows('cold')
        assert len(cold)==a.days-a.cut
        physics=lambda row:{k:v for k,v in row.items() if k!='revision'}
        assert [physics(r) for r in direct[a.cut:]]==[physics(r) for r in cold]
        # Host receipts include process/path timing metadata; compare physics
        # under their explicit physical/numerical receipt owners in the auditor.
        report.update(status='ACTUAL_DIRECT_AND_COLD_PASS',complete_native_byte_exact=True,
                      direct_rows=len(direct),cold_rows=len(cold),unchanged_origin_sha256=digest)
    except Exception as error:
        report.update(status='ACTUAL_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(report['status'],a.opt,a.case)


if __name__=='__main__':main()
