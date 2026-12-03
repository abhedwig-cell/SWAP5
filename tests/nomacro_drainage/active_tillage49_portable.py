"""Draft fresh portable provider and actual focused49 seam provenance."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
import user_prepare
from active_tillage49_materialize import materialize
from active_tillage49_source_snapshot import capture

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert os.name=='posix';a.output.mkdir();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider)
 (a.output/'actual-source.txt').write_text(head+'\n');(a.output/'actual-tree.txt').write_bytes(subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=R))
 workflow_ref=os.environ.get('GITHUB_WORKFLOW_REF','')
 workflow_path=('.github/workflows/'+workflow_ref.split('.github/workflows/',1)[1].split('@',1)[0]) if '.github/workflows/' in workflow_ref else '.github/workflows/nomacro-tillage49-focused.yml'
 assert workflow_path in ('.github/workflows/nomacro-tillage49-focused.yml','.github/workflows/nomacro-tillage49-resume-O0.yml')
 (a.output/'actual-workflow.yml').write_bytes((R/workflow_path).read_bytes());(a.output/'actual-workflow-path.txt').write_text(workflow_path+'\n')
 source=a.output/'source';source.mkdir()
 snapshot=capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json')
 print('EXACT_CURRENT_SOURCE_CAPTURED_WITHOUT_LAZY_FETCH',head,len(snapshot['files']),flush=True)
 inputs=a.output/'inputs';inputs.mkdir();material=materialize(R,inputs)
 build=a.output/'builds';build.mkdir();observed=a.output/'observations'
 command=[sys.executable,'-B',str(R/'tests/nomacro_drainage/active_tillage49_focused_cohort.py'),'--inputs',str(inputs),'--reference-work',str(provider),'--build',str(build),'--output',str(observed),'--optimization',a.optimization,'--expected-head',head]
 start=time.perf_counter()
 with (a.output/'cohort.stdout').open('xb') as stdout,(a.output/'cohort.stderr').open('xb') as stderr:q=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,timeout=1800)
 report=dict(actual_producer=head,optimization=a.optimization,command=command,returncode=q.returncode,seconds=time.perf_counter()-start,actual_PREPARED_sha256=hashlib.sha256((provider/'PREPARED.json').read_bytes()).hexdigest(),source_only_provider_model_executions=0,materialization=material,old_qualified_full_periods_reexecuted=0,new_full35day_periods_selected=0)
 (a.output/'PORTABLE.json').write_text(json.dumps(report,indent=2)+'\n');q.check_returncode()
 print('FOCUSED_ORIGINAL_DEPTH49_PORTABLE_ACTUAL_CURRENT_SEAMS_PASS',a.optimization,head,flush=True)

if __name__=='__main__':main()
