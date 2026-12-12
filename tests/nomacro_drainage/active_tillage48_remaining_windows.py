"""One bounded Windows qualification batch, using four independent processes.

Each new management context owns its actual build and complete raw observations.
Closed outputs stay leased until their original scientific bytes are retained.
"""
from pathlib import Path
import argparse,concurrent.futures,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
SEEDS=('model1-redist1-calendar-depths5','model2-redist1-calendar-depths5','model3-redist1-calendar-depths5','model3-redist2-calendar-depths5','model3-redist2-calendar-depths5-future')
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ('work','evidence','reference-work','cleanup'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--task',required=True);p.add_argument('--workers',type=int,choices=(2,4),default=4);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 def storage(*args):
  value=subprocess.run([sys.executable,'-B',str(a.cleanup),*args],cwd=R,env=env,capture_output=True);value.check_returncode();return json.loads(value.stdout)
 started=storage('start','--task',a.task);assert Path(started['work_directory'])==a.work
 preview=storage('cleanup','--task',a.task);eligible=[v for v in preview['results'] if v['status']=='eligible_preview_processes_rechecked_on_apply'];assert not eligible,'Eligible resources need owning provenance review before this batch'
 (a.evidence/'TILLAGE48_REMAINING_FIVE_WINDOWS_CLEANUP_PREVIEW_V1.json').write_text(json.dumps(preview,indent=2)+'\n')
 space=storage('check-space','--large-job');(a.evidence/'TILLAGE48_REMAINING_FIVE_WINDOWS_SPACE_V1.json').write_text(json.dumps(space,indent=2)+'\n');assert space['ok']
 inputs=a.work/'tillage48-coherent-retained-inputs-v1';material=(inputs/'MATERIALIZATION.json').read_bytes();selected=json.loads(material)
 assert all(sum(v['seed']==seed for v in selected['cases'])==15 for seed in SEEDS)
 out=a.evidence/'TILLAGE48_REMAINING_FIVE_WINDOWS_BATCH_V1.json';assert not out.exists()
 q=dict(status='RUNNING_REMAINING_FIVE_WINDOWS_MANAGEMENT_COHORTS_NOT_ADMITTED',actual_source=head,controller_sha256=SHA(Path(__file__).read_bytes()),task=a.task,materialization_sha256=SHA(material),seeds=list(SEEDS),optimizations=['O0','O2'],workers=a.workers,capacity_at_batch_start=space,estimated_maximum_raw_output_gib=18,cohorts=[],selected_new_full_contexts=150,old_qualified_Windows_periods_selected_again=0,reference_work=str(a.reference_work),closed_outputs_current_dependency='Original scientific evidence pending immutable archive custody for this bounded batch',canonical_admission=False)
 def save():out.write_text(json.dumps(q,indent=2)+'\n')
 jobs=[];save()
 for seed in SEEDS:
  slug=seed.replace('-calendar-depths5','')
  for opt in ('O0','O2'):
   label=f'tillage48-remaining-{slug}-{opt}-v1'
   command=[sys.executable,'-B',str(R/'tests/nomacro_drainage/active_tillage48_coherent_cohort.py'),'--inputs',str(inputs),'--reference-work',str(a.reference_work),'--build',str(a.work/label),'--output',str(a.evidence/label),'--seed',seed,'--optimization',opt]
   allocation=storage('allocate','--task',a.task,'--kind','build','--variant',opt,'--name',label,'--source-ref',head,'--recipe',json.dumps(command)+'; first Windows execution of15 new ref48/cache/V2/V3 compositions; short before full35/native/cold/independent laws, no old qualified period replay')
   assert Path(allocation['path'])==a.work/label
   (a.evidence/(label+'-ALLOCATION.json')).write_text(json.dumps(allocation,indent=2)+'\n');jobs.append(dict(label=label,seed=seed,optimization=opt,command=command))
 def one(job):
  start=time.perf_counter();execution=dict(job,actual_source=head)
  try:
   with (a.evidence/(job['label']+'.stdout')).open('xb') as stdout,(a.evidence/(job['label']+'.stderr')).open('xb') as stderr:
    child=subprocess.run(job['command'],cwd=R,env=env,stdout=stdout,stderr=stderr,timeout=5400)
   execution['returncode']=child.returncode;child.check_returncode()
   cohort=json.loads((a.evidence/job['label']/'RESULT.json').read_bytes());execution.update(status=cohort['status'],passed=cohort['passed'],refused_or_censored=cohort['refused_or_censored'],actual_RESULT_sha256=SHA((a.evidence/job['label']/'RESULT.json').read_bytes()))
  except Exception as error:execution.update(status='FAILED_OR_CENSORED_WINDOWS_COHORT_CONTROLLER_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc())
  finally:
   execution['seconds']=time.perf_counter()-start;(a.evidence/(job['label']+'-EXECUTION.json')).write_text(json.dumps(execution,indent=2)+'\n')
  return execution
 with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
  for future in concurrent.futures.as_completed([pool.submit(one,job) for job in jobs]):
   value=future.result();q['cohorts'].append(value);save();print('TERMINAL_REMAINING_WINDOWS_COHORT',value['label'],'PASS',value.get('passed'),'REFUSED_OR_CENSORED',value.get('refused_or_censored'),value['status'],flush=True)
 assert len(q['cohorts'])==10 and git('rev-parse','HEAD').decode().strip()==head
 q.update(status='TEN_REMAINING_WINDOWS_COHORTS_TERMINAL_WITH_EXPLICIT_INDIVIDUAL_VERDICTS_NOT_ADMITTED',passed=sum(v.get('passed',0) for v in q['cohorts']),refused_or_censored=sum(v.get('refused_or_censored',0) for v in q['cohorts']),controller_failures=sum('error' in v for v in q['cohorts']));save()

if __name__=='__main__':main()
