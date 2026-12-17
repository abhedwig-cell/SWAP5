"""Frozen-source focused native contract; no regional qualification."""
import argparse
from pathlib import Path
from pg62_prepared_run import run
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args()
 run(a.output.resolve()/'saturation_driver',a.opt,'saturation_driver')
 run(a.output.resolve()/'saturation_surface_driver',a.opt,'saturation_surface_driver')
