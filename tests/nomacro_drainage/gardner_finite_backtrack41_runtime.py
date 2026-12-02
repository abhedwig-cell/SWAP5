"""Original Gardner/Snow35-day host with strict ledgers, complete native/cold/public endpoints."""
from pathlib import Path
from datetime import date
import argparse,hashlib,json,subprocess,sys,time,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface')]
from explicit_bottom9_runtime import m,own
from closed_gardner_state_feedback import ledger
from frost_boundary_convergence import require_convergence
from gardner_finite_backtracking import POLICY,require_project,NATIVE_TAG
SHA=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['input','reference-work','build-root','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 project=m.e.load(a.input,original_output=True,water_polish_policy=POLICY);selected=require_project(project);a.output.mkdir();bundle=a.build_root/'bundle'
 kind='cde' if project.solute else 'water';spec=dict(name=a.input.name,models=selected['models'],kind=kind,snow=1,frost=0,implicit=0,bottom=9,hysteresis=0,calendar='dense',drainage=0)
 q=dict(status='RUNNING_NEW_GARDNER_NUMERICAL_POLICY_NOT_QUALIFIED',actual_source=head,actual_binary_producer=head,case=a.input.name,specification=spec,optimization=a.optimization,days=35,input_root=str(a.input),input_inventory=m.e.inventory(a.input),build_root=str(bundle),time_step_policy=project.time_step_policy,water_polish_policy=project.water_polish_policy,original_failed_reference_roles_preserved=True,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n')
 start=time.perf_counter();save()
 try:
  command=[sys.executable,'-B','tools/solute/run_water.py','--model',project.model,'--experimental-project',str(a.input),'--original-output','--experimental-time-step-policy',project.time_step_policy,'--experimental-water-polish-policy',POLICY,'--reference-work',str(a.reference_work),'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',str(bundle)]
  began=time.perf_counter()
  with (a.output/'build.stdout').open('xb') as out,(a.output/'build.stderr').open('xb') as err:child=subprocess.run(command,cwd=R,stdout=out,stderr=err,timeout=240)
  q['build']=dict(command=command,returncode=child.returncode,seconds=time.perf_counter()-began);save();child.check_returncode()
  meta,_=m.validate_bundle(bundle,a.reference_work,project);q['actual_BUILD_sha256']=SHA((bundle/'BUILD.json').read_bytes());save()
  windows=[(2,4),(7,9),(30,34)];cuts={35,5,6,*[day for pair in windows for day in pair]}
  q['trajectory'],data=m.trajectory(bundle,a.reference_work,project,a.output/'trajectory',35,cuts,240);save()
  q['independent_budgets']=ledger(a.output/'trajectory',kind,35)
  q['actual_snow_maximum_stock_cm']=max(row['stock_end_cm'][2] for row in data);assert q['actual_snow_maximum_stock_cm']>0
  q['native_samples']=[]
  for day in sorted(cuts):
   with zipfile.ZipFile(a.output/'trajectory'/('accepted-column-1-day-'+str(day)+'.zip')) as z:
    raw=z.read('macro.bin');cp=json.loads(z.read('checkpoint.json'));assert raw[:8]==m.e.auxiliary_magic(project) and raw.endswith(NATIVE_TAG)
    assert cp['binding']==meta['binding'] and cp['receipt']==data[day-1]
    for name,digest in cp['files'].items():assert SHA(z.read(name))==digest
    q['native_samples'].append(dict(day=day,bytes=len(raw),sha256=SHA(raw),numerical_identity=NATIVE_TAG.decode()))
  q['cold']=[]
  for lo,hi in windows:q['cold'].append(own(bundle,a.reference_work,project,a.output/'trajectory',data,lo,hi,a.output/('own-'+str(lo))));save()
  from cde_clock_controls import transactions
  q['external_transactions']=transactions(bundle,a.reference_work,project,a.output/'trajectory',a.output/'transactions');assert all(q['external_transactions'].values())
  q['complete_public_native_endpoints']=[]
  for path,day in [('external/trial-1/accepted-column-1-day-5.zip',5),('external/trial-2/accepted-column-1-day-5.zip',5),('external/accepted-column-1-day-5.zip',5),('recovered/trial-1/accepted-column-1-day-6.zip',6)]:
   with zipfile.ZipFile(a.output/'transactions'/path) as actual,zipfile.ZipFile(a.output/'trajectory'/('accepted-column-1-day-'+str(day)+'.zip')) as expected:
    for name in ['macro.bin','result.end']:assert actual.read(name)==expected.read(name),(path,name)
   q['complete_public_native_endpoints'].append(dict(path=path,day=day,complete_native_and_end_bytes_equal_warm=True))
  q['original_convergence']=require_convergence(a.output)
  marker='GARDNER_FINITE_DOMAIN_REFUSAL41';q['actual_finite_domain_refusal_markers']=sum(p.read_bytes().count(marker.encode()) for p in (a.output/'trajectory').rglob('*.stdout'))
  assert git('rev-parse','HEAD').decode().strip()==head and m.e.inventory(a.input)==q['input_inventory']
  q['status']='ACTUAL_GARDNER_FINITE_TRIAL_35DAY_COMPLETE_BUDGET_NATIVE_COLD_AND_PUBLIC_ENDPOINTS_PASS_NOT_QUALIFIED'
 except Exception as error:q.update(status='FAILED_ACTUAL_GARDNER_FINITE_TRIAL_HOST_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-start;save()
 print(q['status'],a.input.name,a.optimization,q['seconds'],flush=True)
if __name__=='__main__':main()
