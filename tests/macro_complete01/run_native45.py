"""Only original64->66 versus current own65->66; twenty seconds per route."""
from pathlib import Path
import sys,json,subprocess
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01'
res=json.loads((R/'RESOURCE_PATHS.json').read_text());opt,mode=sys.argv[1:3]
assert opt in ['O0','O2'] and mode in ['CONTINUOUS','OWN']
b=Path(res[opt]['path']);ref=Path(res['O2']['path'])/'original-worker-reference'
if mode=='CONTINUOUS':
 args=[str(ROOT/'tests/macro_complete01/run_attached_contact_context.py'),
  '--parent',str(b/'worker-coupled-original-geometry-v33'),
  '--checkpoint',str(b/'GEOMETRY_V33_DAY64/accepted-column-1-day-64.zip'),'--cut','64']
else:
 args=[str(ROOT/'tests/macro_complete01/run_worker_window.py'),
  '--checkpoint',str(b/'RESTORE44_CONTEXT64TO65/accepted-column-1-day-65.zip'),'--cut','65']
args=[sys.executable,'-B',*args,'--bundle',str(b/'worker-coupled-attached-restore-v44'),
 '--reference',str(ref),'--end','66','--output',str(b/('NATIVE45_'+mode)), '--cap-seconds','20']
raise SystemExit(subprocess.call(args,cwd=ROOT))
