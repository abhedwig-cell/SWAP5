"""Restore only exact retained selected input bytes, never old runtime output."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
H=lambda raw:hashlib.sha256(raw).hexdigest()
BASE='TILLAGE50_WINDOWS_BASE_PAIRED_INPUT_UNITS_TWELVE_CONTEXTS_AND_OBSERVER_FAILURES_RAW_V1'
INLINE='TILLAGE50_WINDOWS_EIGHT_INLINE_CONTEXTS_NATIVE_PUBLIC_AND_TWELVE_BASE_PUBLIC_SEAMS_RAW_V1'
EXPECTED={BASE:'ab1ddb84083dd2049e61759bf683eee5aa2a32dbda414ac23c58324f9e3a33b2',INLINE:'c3aeaee6d726fc6021945a7dae8e365f67ab8e0d0a85a486946289e6050b74f9'}


def materialize(repository,output):
 repository,output=map(Path,(repository,output));assert output.is_dir() and not list(output.iterdir())
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repository).decode().strip();records=[]
 with ExitStack() as stack:
  for stem,prefix,folder in [(BASE,'work/t50baseiv2/','base'),(INLINE,'work/t50tilliv2/','tillage')]:
   archive=Archive(GitArchiveSource(repository,head),stem,stack);assert archive.record['sha256']==EXPECTED[stem]
   names=sorted(n for n in archive.names if n.startswith(prefix));assert names
   for name in names:
    target=output/folder/name[len(prefix):];payload=archive.get(name);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload)
   records.append(dict(archive=stem,archive_sha256=EXPECTED[stem],member_count=len(names),root=str(output/folder)))
 q=dict(status='EXACT_RETAINED_SIX_BASE_AND_FOUR_TILLAGE_INPUT_UNITS_MATERIALIZED_NO_MODEL_OR_COMPILER',actual_materializer_source=head,records=records,original_SOURCE_or_inputs_rewritten=False,model_executions=0,compiler_executions=0)
 (output/'MATERIALIZATION.json').write_text(json.dumps(q,indent=2)+'\n');return q
