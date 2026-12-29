"""Fresh Linux qualification of the full coherent weather/boundary batch.

Original conditional-domain failures remain failures, distinct from valid
compositions. No old Windows period is represented as a Linux execution.
"""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
import user_prepare
from tillage_weather54_source_snapshot import capture
from tillage_weather54_materialize import materialize as pulsed
from tillage_weather54_wider_inputs import materialize as wider
from tillage_weather54_restore_inputs import materialize as retained
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert os.name=='posix';a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 q=dict(status='RUNNING_ACTUAL_LINUX_WEATHER54_COHERENT_BATCH_NOT_ADMITTED',actual_producer=head,optimization=a.optimization,commands=[],families={},source_only_provider_model_executions=0,old_qualified_full_periods_reexecuted=0,canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n')
 def run(command,label,expected=(0,)):
  item=dict(role=label,command=list(map(str,command)));start=time.perf_counter()
  try:
   with (a.output/(label+'.stdout')).open('xb') as stdout,(a.output/(label+'.stderr')).open('xb') as stderr:r=subprocess.run(item['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=5100)
   item['returncode']=r.returncode
  finally:item['seconds']=time.perf_counter()-start;q['commands'].append(item);save()
  assert r.returncode in expected,item
 try:
  provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider);q['actual_PREPARED_sha256']=hashlib.sha256((provider/'PREPARED.json').read_bytes()).hexdigest()
  workflow='.github/workflows/nomacro-tillage-weather54.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF'];(a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-workflow-path.txt').write_text(workflow+'\n');(a.output/'actual-source.txt').write_text(head+'\n');(a.output/'actual-tree.txt').write_bytes(subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=R));source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json')
  inputs=a.output/'pulsed-inputs';inputs.mkdir();pulsed(R,inputs);build=a.output/'pulsed-builds';build.mkdir();out=a.output/'pulsed-observations'
  run([sys.executable,'-B',R/'tests/nomacro_drainage/tillage_weather54_cohort.py','--inputs',inputs,'--reference-work',provider,'--build',build,'--output',out,'--optimization',a.optimization,'--expected-head',head],'pulsed');q['families']['pulsed']=json.loads((out/'RESULT.json').read_bytes());save()
  inputs=a.output/'wider-inputs';inputs.mkdir();wider(R,inputs)
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,head),'TILLAGE54_WIDER34_INPUTS_68_ORIGINAL_COMPONENT_WITNESSES_RAW_V6',stack);raw=archive.get('evidence/tillage54-wider34-original-v1/RESULT.json');(inputs/'ORIGINAL_PROBES.json').write_bytes(raw)
  build=a.output/'wider-builds';build.mkdir();out=a.output/'wider-observations'
  run([sys.executable,'-B',R/'tests/nomacro_drainage/tillage_weather54_wider_cohort.py','--inputs',inputs,'--original-probes',inputs/'ORIGINAL_PROBES.json','--reference-work',provider,'--build',build,'--output',out,'--optimization',a.optimization,'--expected-head',head],'wider',expected=(1,))
  result=json.loads((out/'RESULT.json').read_bytes());assert result['attempted_contexts']==34 and result['passed_contexts']==26 and not result['unattempted_cases'];specs={v['case']:v for v in json.loads((inputs/'SOURCE.json').read_bytes())['rows']};commands={v['role']:v for v in result['commands']}
  for c in result['contexts']:
   if specs[c['case']]['bottom'] in (3,4):
    assert c['status']=='FAILED_WIDER54_CONTEXT_NOT_QUALIFIED' and commands[c['case']+'-build']['returncode']==0 and commands[c['case']+'-period']['returncode']==1
    profile=Path(c['actual_profile']);assert len((profile/'trajectory/daily.jsonl').read_bytes().splitlines())==4 and b'The groundwater level descends below the lower boundary' in (profile/'trajectory/original/swap.err').read_bytes()
   else:assert c['status']=='WIDER54_CONTEXT_PHYSICAL_ROOT_NATIVE_PUBLIC_FOCUSED_PASS_NOT_ADMITTED'
  q['families']['wider']=result;save()
  for family in ['named','inline','optional']:
   inputs=a.output/(family+'-inputs');inputs.mkdir();retained(R,inputs,family);build=a.output/(family+'-builds');build.mkdir();out=a.output/(family+'-observations')
   run([sys.executable,'-B',R/'tests/nomacro_drainage/tillage_weather54_interior_cohort.py','--family',family,'--inputs',inputs,'--original-probes',inputs/'ORIGINAL_PROBES.json','--reference-work',provider,'--build',build,'--output',out,'--optimization',a.optimization,'--expected-head',head],family);result=json.loads((out/'RESULT.json').read_bytes());assert result['passed_contexts']==2;q['families'][family]=result;save()
  q['status']='ACTUAL_LINUX33_VALID_FULL_TWO_SHORT_CONTEXTS_EIGHT_ORIGINAL_DOMAIN_FAILURES_NOT_GLOBAL_MIGRATION_OR_EQUIVALENCE'
 except Exception as error:q.update(status='FAILED_ACTUAL_LINUX_WEATHER54_BATCH_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,head,flush=True)
if __name__=='__main__':main()
