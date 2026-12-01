"""Repeat selected primitive controls with monotone endpoint value enclosures."""
import json
from pathlib import Path
import subprocess
import sys
import time
import run_science03_piecewise_hydraulics as control

RAW=control.RAW.parent/'piecewise-hydraulics-tight-values';RAW.mkdir(exist_ok=True)


if __name__=='__main__':
    if len(sys.argv)==2:
        control.RAW=RAW;control.child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
