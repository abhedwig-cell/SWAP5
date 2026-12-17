"""Locate actual retained trajectory segments; never manufacture model states."""
import json
from pathlib import Path
def folder(prefix,run,day):
 prefix=Path(prefix);run=Path(run)
 if day<=2:return prefix/f'day-{day:04d}'
 manifest=run/'INHERITED_SEGMENT14.json'
 if manifest.exists():
  m=json.loads(manifest.read_bytes());assert m['role']=='EXACT_IMAGE_TEST_ONLY_WOFOST_RESUMPTION_NOT_NEW_FULL_RUN'
  if day<=m['through_day']:return Path(m['previous_run'])/f'day-{day:04d}'
 return run/f'day-{day:04d}'
