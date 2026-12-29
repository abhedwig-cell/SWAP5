"""Compile unchanged default bodies and compare the optional owner's warm path."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import zipfile

R=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('provider','candidate','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();out=a.output.resolve();out.mkdir()
    case=a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
    args=[sys.executable,'-B',str(R/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER',
          '--experimental-project',str(case),'--original-output','--reference-work',str(a.provider),
          '--kernel-opt',a.opt,'--donor-opt',a.opt]
    report=dict(status='RUNNING',events=[],scope='Actual newly compiled unchanged default application bodies; optional private policy absent')
    def save():(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    for label,extra in [('bundle',['--build-only']),('direct',['--build-bundle',str(out/'bundle'),'--days','152','--checkpoint-at','152','--timeout-seconds','20'])]:
        command=[*args,*extra,'--output',str(out/label)];tick=time.monotonic()
        with (out/(label+'.stdout')).open('wb') as stdout,(out/(label+'.stderr')).open('wb') as stderr:
            q=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},timeout=180)
        report['events'].append(dict(label=label,argv=command,returncode=q.returncode,seconds=time.monotonic()-tick));save()
        assert q.returncode==0,(label,q.returncode)
    physical=lambda r:{k:v for k,v in r.items() if k!='revision'}
    rows=lambda root:[physical(json.loads(s)) for s in (root/'daily.jsonl').read_text().splitlines()]
    assert rows(out/'direct')==rows(a.candidate/'direct')
    filename='accepted-column-1-day-152.zip'
    with zipfile.ZipFile(out/'direct'/filename) as old,zipfile.ZipFile(a.candidate/'direct'/filename) as new:
        assert old.read('result.end')==new.read('result.end')
        prefix=new.read('macro.bin').index(b'S5PVT010')
        assert old.read('macro.bin')==new.read('macro.bin')[:prefix]
        report['unchanged_existing_native_bytes']=len(old.read('macro.bin'))
    report.update(status='ACTUAL_WARM_PHYSICAL_RECEIPTS_AND_PREEXISTING_NATIVE_EXACT',
                  physical_days=152,reference_default_source_emission_authority='DEFAULT_PRESERVATION10.json; exact afec068 source inverse')
    save();print(report['status'])


if __name__=='__main__':main()
