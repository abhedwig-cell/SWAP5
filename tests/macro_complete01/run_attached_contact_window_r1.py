"""Bounded original day64 discriminator or literal current-candidate continuation."""
from pathlib import Path
import sys,json,subprocess
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01'
res=json.loads((R/'RESOURCE_PATHS.json').read_text());opt=sys.argv[1]
assert opt in ['O0','O2']
b=Path(res[opt]['path']);ref=Path(res['O2']['path'])/'original-worker-reference'
args=[sys.executable,'-B',str(ROOT/'tests/macro_complete01/run_attached_contact_context.py'),
 '--parent',str(b/'worker-coupled-original-geometry-v33'),
 '--bundle',str(b/'worker-coupled-attached-contact-v39r1'),'--reference',str(ref),
 '--checkpoint',str(b/'GEOMETRY_V33_DAY64/accepted-column-1-day-64.zip'),
 '--cut','64','--end','65','--output',str(b/'ATTACHED_V39R1_CONTEXT64TO65'),'--cap-seconds','20']
raise SystemExit(subprocess.call(args,cwd=ROOT))
