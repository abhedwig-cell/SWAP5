"""Bounded real boundary compositions; preserve every actual host identity."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from active_tillage48_host_science import observe
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--seed',required=True)
 p.add_argument('--existing-pilot',type=Path);p.add_argument('--existing-pilot-build',type=Path);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 source_raw=(a.inputs/'SOURCE.json').read_bytes();source=json.loads(source_raw)
 rows=[v for v in source['rows'] if v['original47_seed']==a.seed and v['creation_role']=='NEW_BOUNDARY_COMPOSITION_NOT_HOST_QUALIFIED'];assert len(rows)==15
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_NEW_BOUNDARY_COMPOSITIONS_NOT_ADMITTED',actual_controller_source=head,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_input_source_sha256=SHA(source_raw),seed=a.seed,optimization=a.optimization,selected_cases=[v['case'] for v in rows],unchanged47_baseline_not_repeated=True,physical_reference='be602460e1f008522cf7d430c646d84f1fe0fdaa949dcde029e89da9b6303828',reference_policy='tillage-saturated-redistribution-reference48-v1',contexts=[],commands=[],canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1')
 if os.name=='nt':env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 def run(cmd,label):
  started=time.perf_counter()
  with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:child=subprocess.run(list(map(str,cmd)),cwd=R,env=env,stdout=out,stderr=err,timeout=300)
  q['commands'].append(dict(command=list(map(str,cmd)),actual_source=head,returncode=child.returncode,seconds=time.perf_counter()-started,stdout=label+'.stdout',stderr=label+'.stderr'));save();child.check_returncode()
 save()
 try:
  for row in rows:
   case=row['case'];inputs=a.inputs/case
   for name,digest in row['inventory'].items():assert SHA((inputs/name).read_bytes())==digest
   reuse=a.existing_pilot is not None and case=='model1-redist2-calendar-depths5-drain0-bottom6'
   if reuse:
    assert a.existing_pilot_build is not None
    result=json.loads((a.existing_pilot/'RESULT.json').read_bytes());assert result['days']==35 and result['optimization']==a.optimization
    assert not git('diff','--name-only',result['actual_binary_producer_source'],head,'--','app','src','tools','reference')
    bundle=a.existing_pilot_build;profile=a.existing_pilot
   else:
    bundle=a.build/case/'bundle';profile=a.output/case
    cmd=[sys.executable,'-B',R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',inputs,'--original-output','--experimental-tillage-reference',q['reference_policy'],'--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle]
    run(cmd,case+'-build')
    cmd=[sys.executable,'-B',R/'tests/nomacro_drainage/active_tillage48_runtime.py','--input',inputs,'--reference-work',a.reference_work,'--bundle',bundle,'--binary-producer',head,'--optimization',a.optimization,'--days','35','--output',profile]
    run(cmd,case+'-host')
   value=observe(profile,bundle,inputs);independent=a.output/(case+'-INDEPENDENT.json');independent.write_text(json.dumps(value,indent=2)+'\n')
   raw=(profile/'RESULT.json').read_bytes();result=json.loads(raw)
   q['contexts'].append(dict(case=case,actual_profile=str(profile),actual_profile_RESULT_sha256=SHA(raw),actual_build=str(bundle),actual_binary_producer=result['actual_binary_producer_source'],actual_BUILD_sha256=result['actual_BUILD_sha256'],days=value['days'],native_samples=len(value['native']),cold_windows=len(value['cold']),reused_actual_previous_pilot_without_new_model_execution=reuse,independent_record=independent.name,independent_record_sha256=SHA(independent.read_bytes())));save();print('ACTUAL_BOUNDARY48_HOST_AND_INDEPENDENT_PASS',a.optimization,case,len(q['contexts']),15,flush=True)
  assert len(q['contexts'])==15
  q['status']='FIFTEEN_REAL_NEW_BOUNDARY_COMPOSITIONS_INDEPENDENT_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED';save()
 except Exception as error:q.update(status='FAILED_NEW_BOUNDARY_COMPOSITION_NOT_ADMITTED',error=repr(error));save();raise
 assert git('rev-parse','HEAD').decode().strip()==head

if __name__=='__main__':main()
