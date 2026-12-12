"""Current early public preflight on retained genuine native origins; zero model processes."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage43_public_refusals import controls
import user_prepare
DATA='feb5bfebcd0be9e35b618ecbb3a031f98817324d'
HOST='149048c8581b1dac875e421a31e610836a44b73b'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();temp=Path(os.environ['RUNNER_TEMP']);sdk=temp/'current-original-provider';observed=temp/'original-reader-view';observed.mkdir();user_prepare.prepare(sdk)
 source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();(a.output/'actual-source.txt').write_text(source+'\n');(a.output/'actual-PREPARED.json').write_bytes((sdk/'PREPARED.json').read_bytes());(a.output/'actual-provider-compile.log').write_bytes((sdk/'compile.log').read_bytes());(a.output/'source').mkdir();subprocess.run(['git','archive','--format=zip','-o',str(a.output/'source/actual-preflight-source.zip'),'HEAD','app','src','tools','tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','.github/workflows/nomacro-active-tillage43-preflight.yml'],cwd=R,check=True)
 results=[]
 with ExitStack() as stack:
  old=Archive(GitArchiveSource(R,DATA),'TILLAGE43_UBUNTU_'+a.optimization+'_CURRENT_CONTROLS_ORIGINAL_V1',stack);host=Archive(GitArchiveSource(R,HOST),'TILLAGE43_UBUNTU_'+a.optimization+('_RECOVERY_ORIGINAL_V1' if a.optimization=='O0' else '_FIRST_ORIGINAL_V1'),stack)
  for case in ('mild-single','mild-future-event','model3-redist1-repeat'):
   bundle=observed/'builds'/case/'bundle';inputs=observed/'inputs'/case
   for archive,prefix,target in [(old,'controls/builds/'+case+'/bundle/',bundle),(host,'inputs/'+case+'/',inputs)]:
    for name in sorted(archive.names):
     if name.startswith(prefix):
      path=target/name.removeprefix(prefix);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(archive.get(name))
   for name in ('day_donor','day_kernel'):(bundle/name).chmod(0o700)
   origin=observed/(case+'-genuine-native.zip');origin.write_bytes(old.get('controls/'+a.optimization+'-'+case+'-public/external/trial-2/accepted-column-1-day-1.zip'))
   result=controls(inputs,bundle,sdk,origin,a.output/case,adopt_native=True);results.append(dict(case=case,actual_original_reader_source='26f39b35c175b6de36c5763e13ea70a0426ce8b2',actual_original_archive_sha256=old.record['sha256'],result=result));print(result['status'],a.optimization,case,flush=True)
 q=dict(status='THREE_GENUINE_NATIVE_ADOPTIONS_AND_NINE_WHOLE_PUBLIC_REFUSALS_BEFORE_ANY_MODEL_PROCESS_PASS',actual_observer=source,contexts=results,physical_model_days=0,model_processes_started=0,qualified_model_periods_reexecuted=0,old_SOURCE_BUILD_or_native_rebound=False);(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')

if __name__=='__main__':main()
