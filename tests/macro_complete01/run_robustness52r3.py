"""Bounded original day64 discriminator or literal current-candidate continuation."""
from pathlib import Path
import sys,json,subprocess
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01'
res=json.loads((R/'RESOURCE_PATHS.json').read_text());opt=sys.argv[1];mode='NORMAL';assert mode in ['NORMAL','DIRECT'];import os;os.environ['MACRO_REPLAY_MODE']=mode
assert opt in ['O0','O2']
b=Path(res[opt]['path']);ref=Path(res['O2']['path'])/'original-worker-reference'
args=[sys.executable,'-B',str(ROOT/'tests/macro_complete01/run_robustness_context52r3.py'),
 '--parent',str(b/'worker-coupled-attached-restore-v44'),
 '--bundle',str(b/'worker-robustness-graph52r3'),'--reference',str(ref),
 '--checkpoint',str(b/'RESTORE44_CONTEXT64TO65/accepted-column-1-day-65.zip'),
 '--cut','65','--end','66','--output',str(b/'ROBUST52R3_GRAPH_SHADOW_OWN65TO66'),'--cap-seconds','20']
raise SystemExit(subprocess.call(args,cwd=ROOT))
