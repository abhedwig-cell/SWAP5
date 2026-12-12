"""Actual host process57 qualification; retain completed full35 once."""
from pathlib import Path
import argparse,hashlib,json,os,platform,shutil,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from coefficient57_cde_checkpoint_science import observe as cde_observe
from coefficient57_age_checkpoint_science import observe as age_observe
from coefficient57_policies import policies
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','reference-work','build','output']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--existing-map',type=Path);a=p.parse_args()
 if os.name=='nt' and shutil.disk_usage(a.build).free<50*2**30:raise RuntimeError('Local SWAP5 large-job threshold50GiB not met; clean only eligible owned resources first')
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and not list(a.build.iterdir())
 a.output.mkdir();manifest=json.loads((a.inputs/'SOURCE.json').read_bytes());assert len(manifest['rows'])==7
 existing=json.loads(a.existing_map.read_bytes()) if a.existing_map else {}
 assert set(existing)<={row['name'] for row in manifest['rows']}
 q=dict(status='RUNNING_HOST_SEVEN_PROCESS57_FULL35_CONTEXTS',actual_observer=head,actual_host=platform.system(),optimization=a.optimization,commands=[],contexts=[],unchanged_qualified_full_periods_reexecuted=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 def run(cmd,label):
  item=dict(role=label,command=list(map(str,cmd)));start=time.perf_counter()
  try:
   with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:v=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=420)
   item['returncode']=v.returncode
  finally:item['seconds']=time.perf_counter()-start;q['commands'].append(item);save()
  v.check_returncode()
 try:
  for index,row in enumerate(manifest['rows']):
   name=row['name'];inputs=a.inputs/name
   for filename,digest in row['inventory'].items():assert H((inputs/filename).read_bytes())==digest
   soil,water=policies(inputs);options=['--soil-table-policy',soil,'--water-polish-policy',water];is_age=row['kind']=='age';observe=age_observe if is_age else cde_observe
   retained=existing.get(name)
   reuse=retained is not None
   build=Path(retained['build']) if retained else a.build/name/'bundle'
   full=Path(retained['profile']) if retained else a.output/('c'+str(index)+'-full35')
   item=dict(name=name,status='RUNNING',actual_input_inventory=row['inventory'],explicit_soil_policy=soil,explicit_water_policy=water,first_full35_retained_without_reexecution=reuse,build=str(build),profile=str(full));q['contexts'].append(item);save()
   if not reuse:
    build.parent.mkdir();run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient57_feedback.py','--inputs',inputs,'--reference-work',a.reference_work,'--build',build.parent,'--output',full,'--optimization',a.optimization,'--days','35',*options],name+'-full35')
   actual=json.loads((full/'RESULT.json').read_bytes());assert actual['days']==35 and actual['status']=='BOUNDED_EXTERNAL_PROCESS57_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED' and actual['input_inventory']==row['inventory'] and len(actual['own_cold'])==3
   assert actual['optimization']==a.optimization
   item.update(actual_binary_producer=actual['actual_source'],actual_BUILD_sha256=actual['actual_BUILD_sha256'],full35_RESULT_sha256=H((full/'RESULT.json').read_bytes()),independent_science=observe(full,build,inputs));assert item['independent_science']['status'].endswith('_PASS');save()
   for script,label,extra in [('coefficient57_integrated_native_controls.py','native',['--day','34']),('coefficient57_age_native_probe.py' if is_age else 'coefficient56_native_stock_probe.py','constitutive',['--day','34','--expect-refusal']),('coefficient57_public_transactions.py','public',[])]:
    prior=retained.get(label) if retained else None
    if prior:
     raw=(Path(prior)/'RESULT.json').read_bytes();value=json.loads(raw)
     assert label=='native' and value['status']=='REAL_COMPILED_PROCESS57_INPUT_WITNESSES_AND_STRUCTURAL_PUBLIC_EARLY_REFUSALS_PASS'
     assert value['actual_BUILD_sha256']==actual['actual_BUILD_sha256'] and value['actual_original_checkpoint_sha256']==H((full/'trajectory/accepted-column-1-day-34.zip').read_bytes())
     for control in value['controls']:
      target=Path(prior)/control['role'];assert H((target/'origin/macro.bin').read_bytes())==control['native_sha256']
      assert (b'HYBRID_READY' in (target/'donor.stdout').read_bytes())==control['ready']
     item[label]=value;item[label+'_retained_original_path']=prior;item[label+'_retained_original_report_sha256']=H(raw);save();continue
    output=a.output/('c'+str(index)+'-'+label);run([sys.executable,'-B',R/'tests/nomacro_drainage'/script,'--inputs',inputs,'--reference-work',a.reference_work,'--build',build,'--profile',full,'--output',output,*options,*extra],name+'-'+label);item[label]=json.loads((output/'RESULT.json').read_bytes());save()
   item['status']='FULL35_STRICT_BUDGETS_NATIVE_LAWS_THREE_EXACT_COLD_NATIVE_REFUSALS_AND_PUBLIC_PASS';save();print('PROCESS57_HOST_CONTEXT_PASS',a.optimization,name,flush=True)
  q.update(status='HOST_SEVEN_PROCESS57_FULL35_NATIVE_LAWS_COLD_INPUT_CONSTITUTIVE_REFUSALS_AND_PUBLIC_PASS_NOT_ADMITTED',full35_primary_days=245,full35_exact_native_user_output_cold_windows=21,new_full35_executions=sum(not v['first_full35_retained_without_reexecution'] for v in q['contexts']),first_full35_reexecuted=False,one_day_public_trials_separate=28)
 except Exception as error:q.update(status='FAILED_HOST_PROCESS57_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
