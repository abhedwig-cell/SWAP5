"""Draft exact materialization of retained prepared49 input bytes."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,json,subprocess
H=lambda b:hashlib.sha256(b).hexdigest()
STEM='TILLAGE49_PREPARED_INPUTS_READER_OBSERVERS_AND_FOCUSED_SEAM_CONTROLLERS_RAW_V1'
EXPECTED='822453f8a4153c6aa536860400c5e7fae3255c1f9bfb70e39399f2f36a7f9ed7'

def materialize(repository,output):
 from optional_selector33_archives import Archive
 from frost_boundary_git_archive import GitArchiveSource
 repository=Path(repository);output=Path(output);assert output.is_dir() and not list(output.iterdir())
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repository).decode().strip()
 with ExitStack() as stack:
  archive=Archive(GitArchiveSource(repository,head),STEM,stack);assert archive.record['sha256']==EXPECTED
  prefix='work/tillage49-original-depth-inputs-v1/'
  raw=archive.get(prefix+'SOURCE.json');source=json.loads(raw);assert len(source['rows'])==42
  (output/'SOURCE.json').write_bytes(raw)
  for row in source['rows']:
   target=output/row['case'];target.mkdir()
   for name,digest in row['inventory'].items():
    payload=archive.get(prefix+row['case']+'/'+name);assert H(payload)==digest
    path=target/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
 result=dict(status='EXACT_ORIGINAL42_PREPARED_INPUTS_MATERIALIZED_NO_MODEL_OR_COMPILER',actual_materializer_source=head,original_input_creation_source=source['actual_creation_HEAD'],original_SOURCE_sha256=H(raw),original_archive_sha256=EXPECTED,original_creation_flags_or_SOURCE_rewritten=False,model_executions=0,compiler_executions=0)
 (output/'MATERIALIZATION.json').write_text(json.dumps(result,indent=2)+'\n');return result
