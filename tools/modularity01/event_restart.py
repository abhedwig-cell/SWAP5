"""Additional cold windows that actually cross next mechanical tillage events."""
import hashlib,json,subprocess,sys,time,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];W=R.parent/'modularity-execution'
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tools/solute')]
import daily_host as h
import experimental_project as e
from daily_coupling import validate_bundle
from check_hupsel51_repair import bounded
from compose import ledger
p=e.load(W/'tillage/input',original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference='tillage-saturated-redistribution-reference48-v1',water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')
out=W/'tillage-event-restart';out.mkdir()
q=dict(status='RUNNING',source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),reason='Original three cold windows did not cross a subsequent mechanical event; add day5 and day15 event crossings without rerunning warm trajectories or compiling.',profiles=[])
try:
 for opt in ('O0','O2'):
  bundle=R.parent/('modularity-'+opt)/'tillage';meta,case=validate_bundle(bundle,W/'provider',p)
  full=W/('tillage-'+opt)/'full';data=[json.loads(v) for v in (full/'daily.jsonl').read_text().splitlines()]
  for start,end in ((4,6),(14,16)):
   source=full/f'accepted-column-1-day-{start}.zip';digest=h.sha(source)
   origin=out/(opt+'-origin-'+str(start));receipt=h.verify_checkpoint(source,start,meta['binding'],origin)
   target=out/(opt+'-cold-'+str(start));target.mkdir()
   result,seconds=bounded(60,lambda:h.run(h.executable(bundle,'day_donor'),h.executable(bundle,'day_kernel'),case,target,end,checkpoint_day=start,origin=origin,origin_receipt=receipt,runtime=True,publish_day=end,checkpoint_binding=meta['binding'],project=p))
   assert result['first_refusal'] is None
   actual=[json.loads(v) for v in (target/'daily.jsonl').read_text().splitlines()]
   for row,warm in zip(actual,data[start:end],strict=True):
    assert row['revision']==row['day']-start
    for k in set(row)|set(warm):
     if k not in ('revision','active_tillage_state'):assert row[k]==warm[k],(opt,start,k)
   with zipfile.ZipFile(full/f'accepted-column-1-day-{end}.zip') as warm,zipfile.ZipFile(target/f'accepted-column-1-day-{end}.zip') as cold:
    exact={}
    for n in ('result.end','macro.bin'):assert warm.read(n)==cold.read(n);exact[n]=hashlib.sha256(warm.read(n)).hexdigest()
   assert h.sha(source)==digest
   q['profiles'].append(dict(optimization=opt,start=start,end=end,mechanical_event_day=start+1,source_checkpoint_unchanged=True,all_scientific_receipt_fields_exact=True,complete_native_exact=exact,water=ledger(target/'daily.jsonl'),seconds=seconds,new_compiler_executions=0))
 q['status']='NEXT_MECHANICAL_EVENTS_CROSSED_EXACT_FULL_NATIVE_COLD_PASS'
finally:(out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
print(q['status'])
