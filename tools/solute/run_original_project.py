"""Build, run or restart a supported original macropore-free SWAP project.

Uses the existing project reader and computational kernel. Unsupported inputs
are refused by that reader; this command does not confer release qualification.
"""
import argparse,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--project',type=Path,required=True,help='Directory containing the original swap.swp and its referenced inputs')
 p.add_argument('--reference-work',type=Path,required=True)
 p.add_argument('--output',type=Path,required=True)
 p.add_argument('--build-only',action='store_true')
 p.add_argument('--build-bundle',type=Path)
 p.add_argument('--kernel-opt',choices=['O0','O2'])
 p.add_argument('--donor-opt',choices=['O0','O2'],help='Generated donor units; the immutable original provider remains O2')
 p.add_argument('--days',type=int)
 p.add_argument('--checkpoint-at',type=int)
 p.add_argument('--restart',type=Path)
 p.add_argument('--restart-day',type=int)
 p.add_argument('--timeout-seconds',type=float,default=300,help='Model/controller wall cap; default 300 seconds, compilation excluded')
 a=p.parse_args(argv)
 sys.path.insert(0,str(ROOT/'app/hybrid_water'))
 from experimental_project import switches
 try:selectors=switches((a.project/'swap.swp').read_text(encoding='cp1252'))
 except (OSError,ValueError) as error:p.error(str(error))
 if selectors.get('SWTILL',0)==1 and selectors.get('SWBOTB')==9:
  p.error('SWTILL=1 with SWBOTB=9 is explicitly excluded')
 cmd=[sys.executable,'-B',str(ROOT/'tools/solute/run_water.py'),'--model','HYBRID_NOMACRO_WATER','--experimental-project',str(a.project.resolve()),'--original-output','--experimental-soil-table-policy','original-tspack-v1','--reference-work',str(a.reference_work.resolve()),'--output',str(a.output.resolve())]
 if a.build_only:cmd.append('--build-only')
 for key in ('build_bundle','kernel_opt','donor_opt','days','checkpoint_at','restart','restart_day','timeout_seconds'):
  value=getattr(a,key)
  if value is not None:cmd+=['--'+key.replace('_','-'),str(value.resolve() if isinstance(value,Path) else value)]
 return subprocess.call(cmd)
if __name__=='__main__':raise SystemExit(main())
