"""Fresh Linux CDE56 qualification with exact retained inputs and actual producers."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import user_prepare
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient56_checkpoint_science import observe
from coefficient56_source_snapshot import capture
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='488b73cdd0f9abd456813118429a31898135a32a'
STEM='COEFFICIENT56_ORIGINAL_CDE_SHORT_FEEDBACK_AND_STOCK_FAILURE_RAW_V1'


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert os.name=='posix';a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 q=dict(status='RUNNING_FRESH_LINUX_CDE56_SIX_NEW_FULL35_CONTEXTS',actual_producer=head,optimization=a.optimization,commands=[],contexts=[],unchanged_qualified_full_periods_reexecuted=0,historical_field_data_claimed=False,canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 def run(command,label,timeout=420):
  item=dict(role=label,command=list(map(str,command)));started=time.perf_counter()
  try:
   with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:v=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=timeout)
   item['returncode']=v.returncode
  finally:item['seconds']=time.perf_counter()-started;q['commands'].append(item);save()
  v.check_returncode()
 try:
  provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider);q['actual_PREPARED_sha256']=H((provider/'PREPARED.json').read_bytes())
  workflow='.github/workflows/nomacro-external-coefficient56.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF'];(a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-workflow-path.txt').write_text(workflow+'\n');(a.output/'actual-source.txt').write_text(head+'\n');(a.output/'actual-tree.txt').write_bytes(subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=R));source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json')
  inputs=a.output/'inputs';inputs.mkdir()
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,DATA),STEM,stack);raw=archive.get('coefficient56-inputs-v2/SOURCE.json');manifest=json.loads(raw);(inputs/'SOURCE.json').write_bytes(raw)
   for row in manifest['rows']:
    for name,digest in row['inventory'].items():
     raw=archive.get('coefficient56-inputs-v2/'+row['name']+'/'+name);assert H(raw)==digest;path=inputs/row['name']/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
  assert len(manifest['rows'])==6
  q['actual_original_input_manifest_sha256']=H((inputs/'SOURCE.json').read_bytes());q['original_input_data']=DATA;save()
  for kind in ['conservative','reactive']:
   case=inputs/('closed-constant-implicit-mean4-'+kind+'-cde');build=a.output/('component-'+kind+'-build');build.mkdir();output=a.output/('component-'+kind)
   run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient56_native_component.py','--provider',provider,'--inputs',case,'--build',build,'--output',output,'--optimization',a.optimization,'--fresh-source-provider'],'component-'+kind)
  for row in manifest['rows']:
   name=row['name'];case=inputs/name;build=a.output/(name+'-build');build.mkdir();full=a.output/(name+'-full35')
   reactive=name.endswith('-reactive-cde');soil='original-external-affine-cde-nonlinear-stock-polish56-v1' if reactive else 'original-external-affine-coefficients-exact-derivative-input-witness55-v1';water='coefficient-strict-water-1e-12-rollback-retry55-v2' if name.startswith('closed-numerical') else 'strict-water-always-polish-v1';options=['--soil-table-policy',soil,'--water-polish-policy',water]
   item=dict(name=name,status='RUNNING',actual_input_inventory=row['inventory'],explicit_soil_policy=soil,explicit_water_policy=water);q['contexts'].append(item);save()
   run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient56_feedback.py','--inputs',case,'--reference-work',provider,'--build',build,'--output',full,'--optimization',a.optimization,'--days','35',*options],name+'-full35')
   item['full35_RESULT_sha256']=H((full/'RESULT.json').read_bytes());item['independent_science']=observe(full,build/'bundle',case);assert item['independent_science']['status'].endswith('_PASS');save()
   for script,label,extra in [('coefficient56_integrated_native_controls.py','native',['--day','34']),('coefficient56_native_stock_probe.py','constitutive',['--day','34','--expect-refusal']),('coefficient56_public_transactions.py','public',[])]:
    output=a.output/(name+'-'+label);run([sys.executable,'-B',R/'tests/nomacro_drainage'/script,'--inputs',case,'--reference-work',provider,'--build',build/'bundle','--profile',full,'--output',output,*options,*extra],name+'-'+label);item[label]=json.loads((output/'RESULT.json').read_bytes());save()
   item['status']='FULL35_STRICT_BUDGETS_NATIVE_LAWS_THREE_EXACT_COLD_NATIVE_REFUSALS_AND_PUBLIC_PASS';save();print('CDE56_LINUX_CONTEXT_PASS',a.optimization,name,flush=True)
  q.update(status='FRESH_LINUX_SIX_CDE56_FULL35_NATIVE_LAWS_COLD_INPUT_CONSTITUTIVE_REFUSALS_AND_PUBLIC_PASS_NOT_ADMITTED',full35_primary_days=210,full35_exact_native_user_output_cold_windows=18,short_feedback_days=0,one_day_public_trials_separate=24)
 except Exception as error:q.update(status='FAILED_FRESH_LINUX_CDE56_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,head,flush=True)


if __name__=='__main__':main()
