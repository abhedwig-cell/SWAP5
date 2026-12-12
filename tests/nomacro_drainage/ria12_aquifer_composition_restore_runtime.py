"""Restore actual accepted-path producer bundles for transaction-only controls."""
from contextlib import ExitStack
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
EXPECTED={'O0':(15481113472,'e05624967f319fc15ca1325cef8008a01891ef922b2792186d70f16a5a96d128'),'O2':(15481013837,'81ffc3212a0614a5f6e389c0e8e33b7146038450d4bbff4d45e471a499df7837')}
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--record',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 root=Path(os.environ['RUNNER_TEMP'])/'proof27';assert str(root)=='/home/runner/work/_temp/proof27' and not root.exists();root.mkdir()
 copied={}
 with ExitStack() as stack:
  store=Archive(GitArchiveSource(R,head),'RIA_AQUIFER27_FIRST_SUCCESS_UBUNTU_'+a.optimization+'_ORIGINAL_V1',stack)
  assert (store.record['official_artifact_id'],store.record['sha256'])==EXPECTED[a.optimization]
  assert store.record['actual_scientific_producer']=='5384eafc1db12ed1794de495492b4169233131f2'
  assert not subprocess.check_output(['git','diff','--name-only',store.record['actual_scientific_producer'],head,'--','app','src','tools','reference'],cwd=R)
  for name in sorted(store.names):
   profile=name.startswith('runtime/profiles/') and (name.endswith('/RESULT.json') or name.endswith('/trajectory/BUILD.json') or name.endswith('/trajectory/daily.jsonl') or any(name.endswith('/trajectory/accepted-column-1-day-'+str(day)+'.zip') for day in [15,16,17]))
   if not (name.startswith('inputs/') or name.startswith('compiled-runtime/') or name=='runtime/BATCH.json' or profile):continue
   relative=PurePosixPath(name);assert not relative.is_absolute() and '..' not in relative.parts
   raw=store.get(name);target=root.joinpath(*relative.parts);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb') as f:f.write(raw)
   assert target.read_bytes()==raw
   if target.name.startswith('day_') and target.suffix in ('','.exe'):target.chmod(target.stat().st_mode|0o111)
   copied[name]=dict(bytes=len(raw),sha256=SHA(raw))
  source=json.loads((root/'inputs/SOURCE.json').read_bytes());batch=json.loads((root/'runtime/BATCH.json').read_bytes());assert len(batch['contexts'])==len(source['records'])==22
  for context in batch['contexts']:
   profile=json.loads((root/'runtime/profiles'/context['actual_output_slot']/'RESULT.json').read_bytes())
   assert Path(profile['build_root'])==root/'compiled-runtime'/context['actual_output_slot']/'bundle'
   assert Path(profile['input_root'])==root/'inputs'/context['case']
 q=dict(status='EXACT_ORIGINAL_M27_UBUNTU_BUNDLES_AND_DAY15_16_17_CHECKPOINTS_RESTORED_NO_MODELS_OR_BUILD_REBINDING',actual_restore_source=head,actual_binary_producer=store.record['actual_scientific_producer'],original_artifact_sha256=store.record['sha256'],original_artifact_id=store.record['official_artifact_id'],original_run=46633576281,files=copied,original_root_preserved=str(root),SOURCE_BUILD_or_checkpoint_envelopes_rewritten=False,compiler_executions=0,model_executions=0)
 a.record.write_bytes((json.dumps(q,indent=2)+'\n').encode());print(q['status'],len(copied),flush=True)


if __name__=='__main__':main()
