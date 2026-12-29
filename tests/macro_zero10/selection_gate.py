"""Select only current source and retained raw, without replaying model periods."""
import json,sys
from pathlib import Path
from source import check
r=json.loads(Path(sys.argv[1]).read_text());assert r['bounded_publication_owner']=='MACRO-ZERO10'and r['native_limit_seconds']==20
assert r['physics_changes']is False and r['budget_changes']is False
print(json.dumps(dict(selection='CURRENT_SOURCE_AND_IMMUTABLE_RAW_ONLY',source=check(),model_campaign_selected=False)))
