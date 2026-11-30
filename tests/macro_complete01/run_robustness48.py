"""D3 bounded explicit strategy comparison on named original contexts."""
from pathlib import Path
import os,sys,json,subprocess
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text())
opt,mode,day=sys.argv[1:4];day=int(day)
assert opt in ['O0','O2'] and mode in ['NATIVE','STRICT_DESCENT'] and day in [2,42,65,66]
os.environ['SWAP_MACRO_GLOBALIZATION']=mode
b=Path(res[opt]['path']);cut=day-1
parent=b/('worker-coupled-original-geometry-v33' if day==65 else 'worker-coupled-prepared-publisher-v31' if day==42 else 'worker-coupled-attached-restore-v44')
checkpoint=b/('GEOMETRY_V33_DAY64/accepted-column-1-day-64.zip' if day==65 else 'PREPARED_V31_DAY41/accepted-column-1-day-41.zip' if day==42 else 'RESTORE44_CONTEXT64TO65/accepted-column-1-day-65.zip')
out=b/f'ROBUST48_{mode}_DAY{day}'
args=[sys.executable,'-B',str(ROOT/'tests/macro_complete01/run_robustness_context48.py'),'--bundle',str(b/'worker-robustness-linesearch48'),'--parent',str(parent),'--reference',str(Path(res['O2']['path'])/'original-worker-reference'),'--checkpoint',str(checkpoint),'--cut',str(cut),'--end',str(day),'--output',str(out),'--cap-seconds','20']
if day==2:
 args=[sys.executable,'-B',str(ROOT/'tests/macro_complete01/run_worker_window.py'),'--bundle',str(b/'worker-robustness-linesearch48'),'--reference',str(Path(res['O2']['path'])/'original-worker-reference'),'--end','2','--output',str(out),'--cap-seconds','20']
rc=subprocess.call(args,cwd=ROOT)
if (out/'RESULT.json').exists():
 q=json.loads((out/'RESULT.json').read_text());q['explicit_numerical_configuration']=dict(globalization=mode,extra_backtracks=0,extra_iterations=0,implicit_fallback=False);(out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
raise SystemExit(rc)
