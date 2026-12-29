"""Restore accepted original SDK/reader bytes at their genuine original CI paths."""
from contextlib import ExitStack
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM,EXPECTED_SHA
import user_prepare
SHA=lambda b:hashlib.sha256(b).hexdigest()
PARENT='b574e1b677ceead5a80ccafb0bf28c3d9b571a4c'
ADMISSION='22dc808d77fda62f1377cc8626c50eabb4427571'


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 receipt=json.loads(git('show',ADMISSION+':integration/f-ci/nomacro-complete01/HYDRAULIC25_MERGE_RECEIPT_V1.json'))
 assert receipt['actual_merge']==PARENT and receipt['canonical_admission'] is True and receipt['coadmission']['contexts']==1900
 temporary=Path(os.environ['RUNNER_TEMP']).resolve();assert str(temporary)=='/home/runner/work/_temp'
 provider=temporary/'provider';proof=temporary/'proof';assert not provider.exists() and not proof.exists();a.output.mkdir()
 copied={}
 with ExitStack() as stack:
  capsule=Archive(GitArchiveSource(R,PARENT),STEM,stack);assert capsule.record['sha256']==EXPECTED_SHA
  original=AcceptedPlatform(capsule,a.optimization)
  for name in sorted(original.names):
   target=None
   if name.startswith('original-provider/'):target=provider/name.removeprefix('original-provider/')
   elif name.startswith('reader/'):target=proof/name
   elif name.startswith('compiled-reader/') and '/' not in name.removeprefix('compiled-reader/'):target=proof/name
   if target is None:continue
   assert not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts and target.resolve().is_relative_to(temporary)
   raw=original.get(name);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb') as f:f.write(raw)
   assert target.read_bytes()==raw;copied[name]=dict(path=str(target),bytes=len(raw),sha256=SHA(raw))
  oracle_raw=(proof/'reader/RESULT.json').read_bytes();oracle=json.loads(oracle_raw)
  assert oracle['actual_source']=='b5c49d1888e8f79fca53e1a80d7657cee3d11549' and oracle['optimization']==a.optimization
  executable=Path(oracle['executable']);assert executable==proof/'compiled-reader/original_reader.exe'
  assert executable.read_bytes()==original.get('reader/original_reader.exe') and SHA(executable.read_bytes())==oracle['executable_sha256']
  executable.chmod(executable.stat().st_mode|0o111)
  for path,item in oracle['actual_original_module_interfaces'].items():assert SHA((executable.parent/path).read_bytes())==item['sha256']
  user_prepare.validate(provider)
  q=dict(status='EXACT_ACCEPTED_ORIGINAL_PLATFORM_SDK_AND_READER_RESTORED_NO_MODELS_OR_BUILD_REBINDING',actual_source=head.decode().strip(),optimization=a.optimization,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_admitted_parent=PARENT,actual_parent_admission_source=ADMISSION,accepted_member_subset_sha256=EXPECTED_SHA,whole_original_archive_sha256=original.original_record['sha256'],original_provider_record_sha256=SHA((provider/'PREPARED.json').read_bytes()),original_oracle_record_sha256=SHA(oracle_raw),original_reader_executable_path_preserved=str(executable),original_reader_executable_sha256=oracle['executable_sha256'],restored=copied,old_SOURCE_BUILD_or_path_fields_rewritten=False,current_toolchain_exact=True,compiler_executions=0,model_executions=0,canonical_admission=False)
  (a.output/'RESULT.json').write_bytes((json.dumps(q,indent=2)+'\n').encode())
 assert git('rev-parse','HEAD')==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],a.optimization,len(copied),flush=True)


if __name__=='__main__':main()
