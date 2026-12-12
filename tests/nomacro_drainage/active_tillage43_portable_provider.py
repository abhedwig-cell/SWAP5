"""Restore only the exact accepted original SDK; preserve original CI paths."""
from pathlib import Path,PurePosixPath
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM,EXPECTED_SHA
import user_prepare
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    temp=Path(os.environ['RUNNER_TEMP']).resolve();assert str(temp)=='/home/runner/work/_temp'
    provider=temp/'provider';assert not provider.exists();a.output.mkdir();copied={}
    with ExitStack() as stack:
        capsule=Archive(GitArchiveSource(R,'b574e1b677ceead5a80ccafb0bf28c3d9b571a4c'),STEM,stack);assert capsule.record['sha256']==EXPECTED_SHA
        original=AcceptedPlatform(capsule,a.optimization)
        for name in sorted(original.names):
            if not name.startswith('original-provider/'):continue
            assert not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts
            target=provider/name.removeprefix('original-provider/');assert target.resolve().is_relative_to(temp)
            raw=original.get(name);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);assert target.read_bytes()==raw
            copied[name]=dict(bytes=len(raw),sha256=SHA(raw),actual_original_path=str(target))
        expected=json.loads((provider/'PREPARED.json').read_bytes())
        current=user_prepare.toolchain()
        diagnostic=dict(expected_status=expected.get('status'),expected_toolchain=expected['toolchain'],actual_toolchain=current,exact_toolchain_match=expected['toolchain']==current,original_PREPARED_sha256=SHA((provider/'PREPARED.json').read_bytes()),actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),model_executions=0)
        (a.output/'BOOTSTRAP_DIAGNOSTIC.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
        print(json.dumps(diagnostic,indent=2),flush=True)
        user_prepare.validate(provider)
        q=dict(status='EXACT_ACCEPTED_ORIGINAL_SDK_RESTORED_NO_REBUILD_OR_SOURCE_IDENTITY_REBINDING',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),optimization=a.optimization,accepted_capsule_sha256=EXPECTED_SHA,whole_original_archive_sha256=original.original_record['sha256'],original_PREPARED_sha256=SHA((provider/'PREPARED.json').read_bytes()),restored=copied,old_SOURCE_BUILD_or_path_fields_rewritten=False,model_executions=0,compiler_executions=0)
        (a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');print(q['status'],len(copied))

if __name__=='__main__':main()
