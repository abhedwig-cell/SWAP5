"""Fresh Linux coefficient55 compositions; actual source/compiler/native custody."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import user_prepare
from coefficient55_inputs import create,D,STEM
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient55_checkpoint_science import observe
from coefficient55_source_snapshot import capture
from coefficient55_water_polish import POLICY as RETRY
from coefficient55_affine_polish import POLICY as AFFINE
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert os.name=='posix';a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 q=dict(status='RUNNING_FRESH_LINUX_COEFFICIENT55_SEVEN_CONTEXTS',actual_producer=head,optimization=a.optimization,commands=[],contexts=[],old_qualified_full_periods_reexecuted=0,historical_external_field_tables_claimed=False,canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def run(command,label,timeout=420):
  item=dict(role=label,command=list(map(str,command)));start=time.perf_counter()
  try:
   with (a.output/(label+'.stdout')).open('xb') as stdout,(a.output/(label+'.stderr')).open('xb') as stderr:v=subprocess.run(item['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=timeout)
   item['returncode']=v.returncode
  finally:item['seconds']=time.perf_counter()-start;q['commands'].append(item);save()
  v.check_returncode()
 try:
  provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider);q['actual_PREPARED_sha256']=H((provider/'PREPARED.json').read_bytes())
  workflow='.github/workflows/nomacro-external-coefficient55.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF'];(a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-workflow-path.txt').write_text(workflow+'\n');(a.output/'actual-source.txt').write_text(head+'\n');(a.output/'actual-tree.txt').write_bytes(subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=R));source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json')
  inputs=a.output/'inputs';manifest=create(inputs)
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,D),STEM,stack);report=json.loads(archive.get('coefficient55-original-init-v1/RESULT.json'));context=next(v for v in report['contexts'] if v['driver_optimization']=='O0' and v['role']=='derived_external_coefficients');base=inputs/'original-groundwater';base.mkdir()
   for name,digest in context['input_inventory'].items():
    raw=archive.get('coefficient55-original-init-v1/O0-derived_external_coefficients/'+name);assert H(raw)==digest;path=base/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
  plan=[dict(name='original-groundwater',inventory=context['input_inventory'])]+manifest['rows']
  component_build=a.output/'component-build';component_build.mkdir();component=a.output/'component-observations'
  run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient55_native_component.py','--provider',provider,'--inputs',base,'--build',component_build,'--output',component,'--optimization',a.optimization,'--fresh-source-provider'],'component')
  q['component']=json.loads((component/'RESULT.json').read_bytes());save()
  for row in plan:
   name=row['name'];case=inputs/name;build=a.output/(name+'-build');build.mkdir();feedback=a.output/(name+'-feedback');full=a.output/(name+'-full35')
   for filename,digest in row['inventory'].items():assert H((case/filename).read_bytes())==digest
   policy=AFFINE if name=='closed-constant-explicit-mean1' else RETRY if name=='closed-numerical-explicit-mean3' else None
   options=['--water-polish-policy',policy] if policy else []
   item=dict(name=name,status='RUNNING',explicit_water_polish_policy=policy,actual_input_inventory=row['inventory']);q['contexts'].append(item);save()
   run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient55_feedback.py','--inputs',case,'--reference-work',provider,'--build',build,'--output',feedback,'--optimization',a.optimization,'--days','3',*options],name+'-feedback')
   run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient55_existing_full.py','--inputs',case,'--reference-work',provider,'--build',build/'bundle','--feedback',feedback,'--output',full,*options],name+'-full35')
   item['full35_RESULT_sha256']=H((full/'RESULT.json').read_bytes());item['independent_science']=observe(full,build/'bundle',case);save()
   native=a.output/(name+'-native-day34')
   run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient55_integrated_native_controls.py','--inputs',case,'--reference-work',provider,'--build',build/'bundle','--profile',full,'--output',native,'--day','34',*options],name+'-native')
   item['native']=json.loads((native/'RESULT.json').read_bytes());save()
   public=a.output/(name+'-public')
   run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient55_public_transactions.py','--inputs',case,'--reference-work',provider,'--build',build/'bundle','--profile',full,'--output',public,*options],name+'-public')
   item.update(public=json.loads((public/'RESULT.json').read_bytes()),status='FULL35_STRICT_BUDGET_CONVERGENCE_NATIVE_LAWS_COLD_COMPILED_AND_PUBLIC_CONTROLS_PASS');save();print('COEFFICIENT55_LINUX_CONTEXT_PASS',a.optimization,name,flush=True)
  assert len(q['contexts'])==7
  q.update(status='FRESH_LINUX_SEVEN_COEFFICIENT55_CONTEXTS_FULL35_STRICT_BUDGET_CONVERGENCE_NATIVE_COLD_LAWS_AND_PUBLIC_PASS_NOT_ADMITTED',full35_primary_days=245,full35_exact_native_user_output_cold_windows=21,short3_feedback_days_separate=21,one_day_public_trials_separate=28,compiled_refusals=119,genuine_compiled_controls=14,valid_alternative_native_dynamic_state_acceptances=7,public_structural_early_refusals=112,public_endpoints=56)
 except Exception as error:q.update(status='FAILED_FRESH_LINUX_COEFFICIENT55_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,head,flush=True)
if __name__=='__main__':main()
