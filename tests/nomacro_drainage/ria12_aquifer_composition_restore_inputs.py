"""Restore actual retained input bytes; preserve the original creator SOURCE record."""
from contextlib import ExitStack
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,subprocess
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
STEM='RIA_AQUIFER27_ORIGINAL_PARAMETER_INPUTS_RAW_V1'
EXPECTED='4a9ec0d0701d2db6b62f859267f74c8e4dd89e6082e4482f11f8b3cd59527561'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def restore(output,record):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=R)
 output.mkdir();files={}
 with ExitStack() as stack:
  a=Archive(GitArchiveSource(R,head),STEM,stack);assert a.record['sha256']==EXPECTED
  for name in sorted(a.names):
   p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts
   raw=a.get(name);path=output.joinpath(*p.parts);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);assert path.read_bytes()==raw
   files[name]=dict(bytes=len(raw),sha256=SHA(raw))
 source=json.loads((output/'SOURCE.json').read_bytes());assert len(source['records'])==22
 q=dict(status='EXACT22_RETAINED_ORIGINAL_PARAMETER_INPUT_COMPOSITIONS_RESTORED_ORIGINAL_SOURCE_IDENTITY_UNCHANGED',actual_restore_source=head,actual_retained_archive_sha256=EXPECTED,actual_original_input_creator=source['actual_source'],original_SOURCE_sha256=SHA((output/'SOURCE.json').read_bytes()),files=files,original_source_path_or_scientific_role_fields_rewritten=False,model_executions=0,compiler_executions=0)
 record.write_bytes((json.dumps(q,indent=2)+'\n').encode());return q


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--record',type=Path,required=True);a=p.parse_args();print(restore(a.output,a.record)['status'],flush=True)
