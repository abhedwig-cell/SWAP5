"""Restore exact original-accepted hourly inputs, preserving their software roles."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
DATA='53a81e20bf907ef07162db2631072dd7f2d8e2fc'
H=lambda raw:hashlib.sha256(raw).hexdigest()

def materialize(repository,output):
 output=Path(output);assert output.is_dir() and not list(output.iterdir());rows=[]
 specs=[('constant','TILLAGE53_ORIGINAL_HOURLY_READER_INPUTS_FAILURES_AND_ZERO_DAY_ACCEPTANCE_RAW_V1','evidence/tillage53-original-hourly-tillage-reader-v5/RESULT.json','work/t53origiv5/O0-constant/'),('analytical','TILLAGE53_ORIGINAL_HOURLY_READER_FIVE_ADDITIONAL_ZERO_DAY_ACCEPTANCES_RAW_V2','evidence/tillage53-original-hourly-tillage-reader-v6/RESULT.json','work/t53origiv6/O0-analytical/'),('numerical','TILLAGE53_ORIGINAL_HOURLY_READER_FIVE_ADDITIONAL_ZERO_DAY_ACCEPTANCES_RAW_V2','evidence/tillage53-original-hourly-tillage-reader-v6/RESULT.json','work/t53origiv6/O0-numerical/')]
 with ExitStack() as stack:
  for mode,stem,record,prefix in specs:
   archive=Archive(GitArchiveSource(repository,DATA),stem,stack);q=json.loads(archive.get(record));case=next(v for v in q['records'] if v['optimization']=='O0' and v['mode']==mode)
   assert case['original_reader_accepted'] and case['original_density_observations']==35
   for name,digest in case['input_inventory'].items():
    raw=archive.get(prefix+name);assert H(raw)==digest
    target=output/mode/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
   rows.append(dict(mode=mode,inventory=case['input_inventory'],source_archive=stem,source_prefix=prefix,original_reader_binary_producer=case['actual_original_binary_producer']))
 q=dict(status='THREE_EXACT_ORIGINAL_ACCEPTED_HOURLY_TILLAGE_INPUTS_RESTORED',data=DATA,rows=rows,synthetic_software_composition_not_authentic_historical_case=True,model_executions=0,compiler_executions=0)
 (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n');return q
