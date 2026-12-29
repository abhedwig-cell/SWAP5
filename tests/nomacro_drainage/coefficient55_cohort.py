"""Execute independent related coefficient feedback blocks and preserve every failure."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2];H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','reference-work','build','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--case',action='append');p.add_argument('--days',choices=[3,8,35],type=int,default=3);p.add_argument('--existing-feedback',type=Path);p.add_argument('--water-polish-policy');a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and (a.existing_feedback is not None or not list(a.build.iterdir()));a.output.mkdir();source=json.loads((a.inputs/'SOURCE.json').read_bytes());rows=[v for v in source['rows'] if not a.case or v['name'] in a.case];assert rows and (not a.case or set(a.case)=={v['name'] for v in rows})
 existing=json.loads(a.existing_feedback.read_bytes()) if a.existing_feedback else None
 if existing is not None:assert a.days==35 and {v['name'] for v in rows}<=existing.keys()
 q=dict(status='RUNNING_RELATED_EXTERNAL_COEFFICIENT55_COHORT_NOT_ADMITTED',actual_source=head,optimization=a.optimization,selected_days=a.days,actual_input_manifest_sha256=H((a.inputs/'SOURCE.json').read_bytes()),selected_contexts=[v['name'] for v in rows],contexts=[],unchanged_qualified_full_periods_reexecuted=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 for row in rows:
  name=row['name'];inputs=a.inputs/name
  for filename,digest in row['inventory'].items():assert H((inputs/filename).read_bytes())==digest
  build=a.build/name;output=a.output/name
  if existing is None:
   build.mkdir();cmd=[sys.executable,'-B',R/'tests/nomacro_drainage/coefficient55_feedback.py','--inputs',inputs,'--reference-work',a.reference_work,'--build',build,'--output',output,'--optimization',a.optimization,'--days',str(a.days)]
  else:
   feedback=Path(existing[name]);meta=json.loads((feedback/'RESULT.json').read_bytes());assert meta['optimization']==a.optimization and meta['trajectory']['days']==3
   cmd=[sys.executable,'-B',R/'tests/nomacro_drainage/coefficient55_existing_full.py','--inputs',inputs,'--reference-work',a.reference_work,'--build',build/'bundle','--feedback',feedback,'--output',output]
  if a.water_polish_policy:cmd+=['--water-polish-policy',a.water_polish_policy]
  start=time.perf_counter();item=dict(name=name,command=list(map(str,cmd)),status='RUNNING_NOT_QUALIFIED');q['contexts'].append(item);save()
  try:
   with (a.output/(name+'.stdout')).open('xb') as stdout,(a.output/(name+'.stderr')).open('xb') as stderr:v=subprocess.run(item['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=420)
   item['returncode']=v.returncode
  except subprocess.TimeoutExpired as error:item.update(returncode=None,error=repr(error))
  item['seconds']=time.perf_counter()-start
  if (output/'RESULT.json').exists():
   raw=(output/'RESULT.json').read_bytes();value=json.loads(raw);item.update(actual_result_sha256=H(raw),actual_outcome=value['status'],primary_days_reported=value.get('independent_water_budgets',{}).get('primary_days',0),actual_BUILD_sha256=value.get('actual_BUILD_sha256'))
   if 'actual_binary_producer' in value:item['actual_binary_producer']=value['actual_binary_producer']
  item['status']='PASS_NOT_ADMITTED' if item.get('returncode')==0 else 'FAILED_OR_CENSORED_NOT_QUALIFIED';save();print('COEFFICIENT55_COHORT_CONTEXT',a.optimization,name,item['status'],flush=True)
 q.update(status='RELATED_EXTERNAL_COEFFICIENT55_COHORT_TERMINAL_ALL_ORIGINAL_OUTCOMES_RETAINED_NOT_ADMITTED',successful_contexts=sum(v['status']=='PASS_NOT_ADMITTED' for v in q['contexts']),failed_or_censored_contexts=sum(v['status']!='PASS_NOT_ADMITTED' for v in q['contexts']));save()
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 print(q['status'],q['successful_contexts'],q['failed_or_censored_contexts'],flush=True)

if __name__=='__main__':main()
