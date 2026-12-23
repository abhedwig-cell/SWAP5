"""One fresh public application and its selected interface controls."""
import argparse,json,os,platform,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--postimage',action='store_true');a=p.parse_args();root=a.root.resolve();root.mkdir(parents=True,exist_ok=False)
r=dict(scope='Bounded actual canonical startup/cold/interfaces'if a.postimage else'One complete authentic public Andelst original481dayapplication and selected interfaces',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),platform=platform.platform(),optimization=a.opt,commands=[],complete=False,canonical_admitted=False,native_limit_seconds=20)
def persist():(root/'PORTABLE.json').write_text(json.dumps(r,indent=2)+'\n')
def execute(label,args,limit=None):
 start=time.monotonic();argv=[sys.executable,'-B',*map(str,args)]
 try:q=subprocess.run(argv,cwd=ROOT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,timeout=limit);c=dict(argv=argv,returncode=q.returncode,stdout=q.stdout,stderr=q.stderr,censored=False)
 except subprocess.TimeoutExpired as e:c=dict(argv=argv,returncode=None,stdout=e.stdout or b'',stderr=e.stderr or b'',censored=True)
 (root/(label+'.stdout')).write_bytes(c.pop('stdout'));(root/(label+'.stderr')).write_bytes(c.pop('stderr'));c.update(orchestration_seconds=time.monotonic()-start,orchestration_limit_seconds=limit);r['commands'].append(c);persist();assert c['returncode']==0 and not c['censored'],(label,(root/(label+'.stderr')).read_text(errors='replace')[-3000:])
bundle=root/f'macro-release06-{a.opt}/build006';ev=root/'macro-release06-evidence';run=ev/'public-run';launcher=ROOT/'tools/solute/run_water.py'
execute('source',['tests/macro_release06/preservation_inverse.py','--output',root/'PRESERVATION.json'],60)
execute('build',[launcher,'--macro-v5-water','--build-only','--input',ROOT/'reference/swap-4.3.1/projects/3.macroporeflow','--output',bundle,'--kernel-opt',a.opt])
args=[launcher,'--macro-v5-water','--build-bundle',bundle,'--output',run,'--checkpoint-at','2']
if a.postimage:args+=['--days','3']
else:
 for day in[232,365,480,481]:args+=['--checkpoint-at',str(day)]
execute('application',args)
hot=json.loads((run/'RESULT.json').read_text());assert hot['accepted_day']==(3 if a.postimage else 481)
if not a.postimage:execute('full-independent-read',['tests/macro_release06/audit_public_period.py','--bundle',bundle,'--run',run,'--output',root/'FULL_AUDIT.json'],60)
for before,after in([(2,3)]if a.postimage else[(2,3),(232,233),(365,366),(480,481)]):
 cold=ev/f'cold-{before}-{after}';execute(f'cold-{before}-{after}',[launcher,'--macro-v5-water','--build-bundle',bundle,'--restart',run/f'accepted-day-{before}.zip','--output',cold,'--days',str(after)])
 assert(cold/f'day-{after:04d}/native.bin').read_bytes()==(run/f'day-{after:04d}/native.bin').read_bytes()
 assert(cold/'daily.csv').read_bytes().splitlines()==(run/'daily.csv').read_bytes().splitlines()[:after+1]
execute('preflight-refusals',['tests/macro_release06/public_refusals.py','--bundle',bundle,'--checkpoint',run/'accepted-day-2.zip','--output',ev/'preflight-refusals'])
execute('accepted-output',['tests/macro_release06/accepted_output_controls.py','--root',root,'--opt',a.opt])
execute('independent-output',['tests/macro_release06/accepted_output_controls.py','--root',root,'--opt',a.opt,'--label','independent009','--independent'])
r.update(complete=True,actual_public_full_period=not a.postimage,actual_public_own_cold_and_complete_output_exact=True,eight_preflight_refusals=True,accepted_only_output_and_actual_rejection_rollback_retry=True,independent_configuration_hot_cold_and_component_balances=True,maximum_public_native_seconds=max(x['seconds']for x in hot['day_routes']),maximum_public_cumulative_residual_cm=hot['maximum_cumulative_residual_cm']);persist();print(json.dumps(r))
