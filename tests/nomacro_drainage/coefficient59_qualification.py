"""Bounded calendar59 native/public/constitutive qualification with literal reuse."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from coefficient59_policies import policies
from coefficient59_age_checkpoint_science import observe as age
from coefficient59_cde_checkpoint_science import observe as cde
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','reference-work','build','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--existing-cohort',type=Path);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 a.output.mkdir();a.build.mkdir(exist_ok=True);manifest=json.loads((a.inputs/'SOURCE.json').read_bytes());assert len(manifest['rows'])==8
 reuse=json.loads(a.existing_cohort.read_bytes()) if a.existing_cohort else None
 q=dict(status='RUNNING_BOUNDED_CALENDAR59_TARGETED_QUALIFICATION',actual_observer=head,method_sha256=H(Path(__file__).read_bytes()),actual_input_manifest_sha256=H((a.inputs/'SOURCE.json').read_bytes()),optimization=a.optimization,contexts=[],commands=[],canonical_admission=False,old_primary_periods_reexecuted=0)
 if reuse:q['actual_reuse_selection_sha256']=H(a.existing_cohort.read_bytes())
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 def run(command,label,timeout):
  item=dict(command=list(map(str,command)),role=label);q['commands'].append(item);save();started=time.perf_counter()
  try:
   with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:v=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=timeout)
   item['returncode']=v.returncode;v.check_returncode()
  finally:item['seconds']=time.perf_counter()-started;save()
 try:
  for i,row in enumerate(manifest['rows']):
   name=row['name'];inputs=a.inputs/name;soil,water=policies(inputs)
   assert all(H((inputs/n).read_bytes())==v for n,v in row['inventory'].items())
   if reuse:
    old=next(v for v in reuse['contexts'] if v['name']==name);profile=Path(old['profile']);bundle=Path(old['build']);raw=(profile/'RESULT.json').read_bytes();prior=json.loads(raw);assert prior['status']=='BOUNDED_EXTERNAL_CALENDAR59_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED' and prior['days']==4 and len(prior['own_cold'])==1 and prior['optimization']==a.optimization
    assert prior['actual_BUILD_sha256']==H((bundle/'BUILD.json').read_bytes())
   else:
    build=a.build/('c'+str(i));build.mkdir();profile=a.output/('c'+str(i)+'-profile');bundle=build/'bundle'
    run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient59_feedback.py','--inputs',inputs,'--reference-work',a.reference_work,'--build',build,'--output',profile,'--optimization',a.optimization,'--days','4','--soil-table-policy',soil,'--water-polish-policy',water],'c'+str(i)+'-feedback',420)
    raw=(profile/'RESULT.json').read_bytes();prior=json.loads(raw);assert prior['status']=='BOUNDED_EXTERNAL_CALENDAR59_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED'
   item=dict(name=name,profile=str(profile),build=str(bundle),actual_profile_sha256=H(raw),actual_model_source=prior['actual_source'],actual_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),retained_primary_without_reexecution=bool(reuse));q['contexts'].append(item);save()
   science=(age if i<4 else cde)(profile,bundle,inputs);assert science['status'].endswith('_PASS');(a.output/('c'+str(i)+'-native-laws.json')).write_text(json.dumps(science,indent=2)+'\n',encoding='utf8')
   for script,label,extra in [('coefficient57_integrated_native_controls.py','native',['--day','2']),('coefficient57_age_native_probe.py' if i<4 else 'coefficient56_native_stock_probe.py','constitutive',['--day','2','--expect-refusal']),('coefficient59_public_transactions.py','public',['--day','2'])]:
    out=a.output/('c'+str(i)+'-'+label)
    run([sys.executable,'-B',R/'tests/nomacro_drainage'/script,'--inputs',inputs,'--reference-work',a.reference_work,'--build',bundle,'--profile',profile,'--output',out,'--soil-table-policy',soil,'--water-polish-policy',water,*extra],'c'+str(i)+'-'+label,600)
    item[label]=str(out);save()
  q.update(status='EIGHT_CALENDAR59_NATIVE_CONSTITUTIVE_REFUSALS_PUBLIC_TRANSACTIONS_AND_COLD_PASS_NOT_ADMITTED',claimed_primary_days=32,new_primary_days=0 if reuse else 32,retained_primary_days=32 if reuse else 0,full_native_output_cold_windows=8,public_one_day_trials=32,full_heat_energy_PDE_equivalence_claimed=False,all_stress_claimed=False,internal_donor_substep_rollback_claimed=False)
 except Exception as error:q.update(status='FAILED_CALENDAR59_TARGETED_QUALIFICATION_NOT_ADMITTED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
