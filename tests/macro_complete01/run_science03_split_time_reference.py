"""Reuse the preserved independent split-time executable at the corrected root."""
import json
from pathlib import Path
import subprocess
import sys
import time
import run_science03_constitutive_time_reference as reference
from run_science03_split_time_water import RAW as CASE

RAW=CASE.parent/'split-time-reference';RAW.mkdir(exist_ok=True)


def child(opt,n,panel):
    receipt=json.loads((reference.RAW/(opt+'-build.json')).read_text())
    (RAW/(opt+'-build.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    reference.RAW=RAW;reference.PREVIOUS=CASE
    reference.child(opt,n,panel)


if __name__=='__main__':
    if len(sys.argv)==4:child(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
    else:
        for opt in ('O0','O2'):
            for n,panel in [*( (n,p) for n in (8,10) for p in (0,1,2,3)),(12,2)]:
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n),str(panel)],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+str(n)+'-'+str(panel)+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
