"""Run preregistered cases in fresh Python processes; retain refusals."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
MATRIX=ROOT/"research/literature/manuscript_synthesis/scale_e1p/SCALE_E1P_EXPERIMENT_MATRIX.csv"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level",choices=["D0","D1","D2"],required=True)
    parser.add_argument("--fixture",required=True,type=Path)
    parser.add_argument("--mf6",required=True,type=Path)
    parser.add_argument("--libmf6",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    cases=[row for row in csv.DictReader(MATRIX.open()) if row["level"]==args.level]
    summary=[]
    for row in cases:
        key=row["case_id"]
        target=args.output/(key+".json")
        if target.exists():
            raise RuntimeError(f"refusing overwrite of raw case evidence {target}")
        cmd=[sys.executable,str(HERE/"run_case.py"),"--case-id",key,
             "--fixture",str(args.fixture.resolve()),"--mf6",str(args.mf6.resolve()),
             "--libmf6",str(args.libmf6.resolve()),"--output",str(target)]
        if row["representation"]=="effective":
            cmd+=["--common-reference",str(args.output/(key.removesuffix("_effective")+"_explicit.json"))]
        run=subprocess.run(cmd)
        if target.exists():
            rec=json.loads(target.read_text())
        else:
            rec={"case":row,"status":"PROCESS_FAILURE_NO_RECEIPT","exit_code":run.returncode}
            target.write_text(json.dumps(rec,indent=2)+"\n")
        summary.append({"case_id":key,"status":rec["status"],"return_code":run.returncode,
                        "receipt":target.name})
    (args.output/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    return 0 if all(x["status"]=="PASS" and x["return_code"]==0 for x in summary) else 1

if __name__=="__main__":
    raise SystemExit(main())
