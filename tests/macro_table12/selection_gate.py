"""Select only current literal source and retained original table raw checks."""
import json,sys
from pathlib import Path
from source import check
r=json.loads(Path(sys.argv[1]).read_text());assert r['bounded_publication_owner']=='MACRO-TABLE12'and r['native_limit_seconds']==20 and not r['physics_changes']and not r['budget_changes']
print(json.dumps(dict(selection='CURRENT_SOURCE_AND_IMMUTABLE_RAW_ONLY',source=check(),model_campaign_selected=False)))
