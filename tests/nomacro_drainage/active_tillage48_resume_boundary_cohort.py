"""Continue independent boundary cases while preserving the original refusal."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,time
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from active_tillage48_host_science import observe
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build','output','prior-cohort','existing-pilot','existing-pilot-build'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 prior_raw=(a.prior_cohort/'RESULT.json').read_bytes();prior=json.loads(prior_raw);original=prior['actual_controller_source'];assert prior['status']=='FAILED_NEW_BOUNDARY_COMPOSITION_NOT_ADMITTED' and prior['error']=='AssertionError()' and len(prior['contexts'])==1
 assert not git('diff','--name-only',original,head,'--','app','src','tools','reference')
 selected=json.loads((a.inputs/'SOURCE.json').read_bytes());rows=[v for v in selected['rows'] if v['original47_seed']==prior['seed'] and v['creation_role']=='NEW_BOUNDARY_COMPOSITION_NOT_HOST_QUALIFIED'];assert len(rows)==15
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_REMAINING_INDEPENDENT_BOUNDARY_CASES',actual_source=head,optimization=a.optimization,original_cohort_source=original,original_cohort_RESULT_sha256=SHA(prior_raw),original_refusal_not_reclassified=True,physical_reference='be602460e1f008522cf7d430c646d84f1fe0fdaa949dcde029e89da9b6303828',reference_policy='tillage-saturated-redistribution-reference48-v1',contexts=[],failed_contexts=[],commands=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1')
 if os.name=='nt':env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 def run(cmd,label):
  started=time.perf_counter()
  with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:child=subprocess.run(list(map(str,cmd)),cwd=R,env=env,stdout=out,stderr=err,timeout=300)
  q['commands'].append(dict(command=list(map(str,cmd)),actual_source=head,returncode=child.returncode,seconds=time.perf_counter()-started,stdout=label+'.stdout',stderr=label+'.stderr'));save();child.check_returncode()
 save()
 for row in rows:
  case=row['case']
  if case=='model1-redist2-calendar-depths5-drain0-bottom2':
   profile=a.prior_cohort/case;record=json.loads((profile/'RESULT.json').read_bytes());assert record['days']==35 and record['status'].endswith('_PASS_NOT_ADMITTED')
   q['failed_contexts'].append(dict(case=case,role='ORIGINAL_INDEPENDENT_CUMULATIVE_WATER_PREFIX_REFUSAL_PRESERVED_NOT_REEXECUTED',original_host_RESULT_sha256=SHA((profile/'RESULT.json').read_bytes()),original_actual_binary_producer=record['actual_binary_producer_source'],old_host_PASS_not_independent_scientific_PASS=True));save();continue
  try:
   inputs=a.inputs/case
   for name,digest in row['inventory'].items():assert SHA((inputs/name).read_bytes())==digest
   existing=next((v for v in prior['contexts'] if v['case']==case),None)
   reuse=existing is not None or case=='model1-redist2-calendar-depths5-drain0-bottom6'
   if existing is not None:bundle=Path(existing['actual_build']);profile=Path(existing['actual_profile'])
   elif reuse:bundle=a.existing_pilot_build;profile=a.existing_pilot
   else:
    bundle=a.build/case/'bundle';profile=a.output/case
    cmd=[sys.executable,'-B',R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',inputs,'--original-output','--experimental-tillage-reference',q['reference_policy'],'--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle];run(cmd,case+'-build')
    cmd=[sys.executable,'-B',R/'tests/nomacro_drainage/active_tillage48_runtime.py','--input',inputs,'--reference-work',a.reference_work,'--bundle',bundle,'--binary-producer',head,'--optimization',a.optimization,'--days','35','--output',profile];run(cmd,case+'-host')
   value=observe(profile,bundle,inputs);independent=a.output/(case+'-INDEPENDENT.json');independent.write_text(json.dumps(value,indent=2)+'\n');raw=(profile/'RESULT.json').read_bytes();record=json.loads(raw)
   q['contexts'].append(dict(case=case,actual_profile=str(profile),actual_profile_RESULT_sha256=SHA(raw),actual_build=str(bundle),actual_binary_producer=record['actual_binary_producer_source'],actual_BUILD_sha256=record['actual_BUILD_sha256'],days=value['days'],native_samples=len(value['native']),cold_windows=len(value['cold']),reused_actual_previous_host_without_new_model_execution=reuse,independent_record=independent.name,independent_record_sha256=SHA(independent.read_bytes())));save();print('REMAINING_REAL_BOUNDARY48_HOST_SCIENCE_PASS',a.optimization,case,len(q['contexts']),flush=True)
  except Exception as error:
   q['failed_contexts'].append(dict(case=case,role='NEW_ACTUAL_BOUNDARY_COMPOSITION_REFUSAL_NOT_QUALIFIED',error=repr(error),actual_observer=head));save();print('REMAINING_REAL_BOUNDARY48_REFUSAL_PRESERVED',a.optimization,case,repr(error),flush=True)
 assert len(q['contexts'])+len(q['failed_contexts'])==15
 q['status']='BOUNDARY48_FIRST_SEED_TERMINAL_WITH_EXPLICIT_ORIGINAL_AND_ANY_NEW_REFUSALS_NOT_ADMITTED';save();assert git('rev-parse','HEAD').decode().strip()==head

if __name__=='__main__':main()
