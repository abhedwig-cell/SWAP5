"""Compile one real application interval caller with the production builder."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import fortran_build as f
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--reuse',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args()
original=f.closure
f.closure=lambda _:original('tests/macro_release06/project_interval_probe.f90')
r=f.build(a.out,a.opt,a.reuse)
print(json.dumps({k:r[k]for k in('status','source_head','optimization','executable','executable_sha256')}))
