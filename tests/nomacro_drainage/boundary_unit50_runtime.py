"""Focused actual boundary-unit trajectories; no frozen predecessor admission."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from active_tillage48_runtime import own
from historical_tspack_archive_science import ledger
from initial_profile_age_ledger import read as age_ledger
from prescribed_head_flux_boundary import selection
H=lambda raw:hashlib.sha256(raw).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ('input','reference-work','bundle','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--binary-producer',required=True);p.add_argument('--optimization',choices=('O0','O2'),required=True)
 p.add_argument('--reuse-trajectory-from-profile',type=Path)
 a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip()
 assert not git('diff','--name-only',a.binary_producer,head,'--','app','src','tools','reference')
 assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 project=m.e.load(a.input,original_output=True,time_step_policy='original-adaptive-day-seed-v1')
 selected=selection(a.input,True);assert selected
 meta,case=m.validate_bundle(a.bundle,a.reference_work,project);build=(a.bundle/'BUILD.json').read_bytes()
 assert all('-'+a.optimization in meta['identity'][key] for key in ('kernel_flags','donor_flags'))
 a.output.mkdir();q=dict(status='RUNNING_BOUNDARY_UNIT50_PREFIX_NOT_QUALIFIED',actual_observer_source=head,actual_binary_producer_source=a.binary_producer,actual_BUILD_sha256=H(build),controller_sha256=H(Path(__file__).read_bytes()),case=a.input.name,optimization=a.optimization,days=3,input_root=str(a.input),input_inventory=m.e.inventory(a.input),build_root=str(a.bundle),selected=selected,BUILD_SOURCE_or_native_rewritten=False,canonical_admission=False,old_qualified_full_periods_reexecuted=0)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');started=time.perf_counter();save()
 try:
  if a.reuse_trajectory_from_profile:
   raw=(a.reuse_trajectory_from_profile/'RESULT.json').read_bytes();prior=json.loads(raw)
   assert prior['actual_binary_producer_source']==a.binary_producer and prior['actual_BUILD_sha256']==H(build)
   assert prior['optimization']==a.optimization and prior['days']==3 and dict(prior['input_inventory'])==dict(q['input_inventory'])
   assert prior['trajectory']['status']=='SHORT_PASS' and prior['trajectory']['days']==3
   full=a.reuse_trajectory_from_profile/'trajectory';data=m.rows(full);m.check(data);q['trajectory']=prior['trajectory']
   q['reused_actual_warm_profile']=dict(path=str(a.reuse_trajectory_from_profile),original_RESULT_sha256=H(raw),original_status=prior['status'],original_error=prior.get('error'),original_metadata_rewritten=False,compiler_executions=0,model_executions=0)
  else:
   full=a.output/'trajectory';q['trajectory'],data=m.trajectory(a.bundle,a.reference_work,project,full,3,{1,2,3},120)
  chemical=selected['kind']=='cde'
  _,q['independent_primary_budget']=ledger((full/'daily.jsonl').read_bytes(),0,3,chemical)
  if selected['kind']=='age':
   stdout=(full/'original/donor.stdout').read_text()
   initial=next(tuple(map(float,line.split()[1:])) for line in stdout.splitlines() if line.startswith('HYBRID_AGE_CUMULATIVE '))
   q['independent_primary_AGE']=age_ledger(data,initial)
  q['cold']=[own(a.bundle,a.reference_work,project,full,data,1,3,a.output/'own-1')]
  _,q['independent_cold_budget']=ledger((a.output/'own-1/daily.jsonl').read_bytes(),1,3,chemical)
  if selected['kind']=='age':q['cold_AGE']='Exact complete physical and native equality with independently measured warm AGE trajectory; no solute ledger substituted for AGE'
  q['status']='BOUNDARY_UNIT50_THREE_DAY_PHYSICAL_DECIMAL_BUDGET_EXACT_NATIVE_OWN_COLD_AND_USER_OUTPUT_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_BOUNDARY_UNIT50_PREFIX_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-started;save()
 assert git('rev-parse','HEAD').decode().strip()==head and (a.bundle/'BUILD.json').read_bytes()==build
 print(q['status'],a.input.name,a.optimization,q['seconds'],flush=True)


if __name__=='__main__':main()
