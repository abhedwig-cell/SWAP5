"""Continue the selected original first-day source forcing from own native state."""
import argparse,json,subprocess
from pathlib import Path
from macro_public08 import prepare

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--input',type=Path,required=True);p.add_argument('--v5-declaration',type=Path,required=True)
 p.add_argument('--native',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
 p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 p.add_argument('--to-source-boundary',action='store_true',help='Continue the remaining first dry source window to its original forcing boundary')
 a=p.parse_args()
 if a.output.exists():raise ValueError('Output already exists')
 if not a.checkpoint.is_file():raise ValueError('Own native checkpoint is missing')
 m=prepare(a.input,json.loads(a.v5_declaration.read_text()),a.work)
 argv=[str(a.native.resolve()),'prefix'if a.to_source_boundary else'wet',str(a.work.resolve()),str(a.checkpoint.resolve()),str(a.output.resolve()),str(m.material_id)]
 q=subprocess.run(argv,timeout=20)
 if q.returncode:raise SystemExit(q.returncode)
if __name__=='__main__':main()
