"""Actual failed-step rollback and direct-small retry; no accepted-retry claim."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01'
res=json.loads((R/'RESOURCE_PATHS.json').read_text());reports=[];reference={}
for opt in ['O0','O2']:
 b=Path(res[opt]['path']);normal=b/'REJECTION38_NORMAL_CONTEXT64TO65';direct=b/'REJECTION38_DIRECT_CONTEXT64TO65'
 events=[l.split() for l in (normal/'original/replay_events.txt').read_text().splitlines()]
 big=[x for x in events if int(x[0])==2 and float(x[2])==.002]
 assert len(big)==1 and big[0][4]=='T' and float(big[0][6])==1. and int(big[0][7])==0,big
 names=['physical','matrix'];mutated=[]
 for kind in names:
  origin=(normal/f'original/replay_begin_{kind}.bin').read_bytes()
  assert origin==(normal/f'original/replay_restored_{kind}.bin').read_bytes()
  assert origin==(normal/f'original/replay_small_begin_{kind}.bin').read_bytes()
  assert origin==(direct/f'original/replay_begin_{kind}.bin').read_bytes()
  assert origin==(direct/f'original/replay_small_begin_{kind}.bin').read_bytes()
  mutated.append((normal/f'original/replay_rejected_{kind}.bin').read_bytes()!=origin)
 assert any(mutated)
 hashes={}
 for kind in ['physical','matrix','flux']:
  aa=(normal/f'original/replay_small_return_{kind}.bin').read_bytes();bb=(direct/f'original/replay_small_return_{kind}.bin').read_bytes();assert aa==bb
  digest=hashlib.sha256(aa).hexdigest();hashes[kind]=digest
  if opt=='O0':reference[kind]=digest
  else:assert reference[kind]==digest
 for d in [normal,direct]:
  q=json.loads((d/'RESULT.json').read_text());assert q['status']=='FAILED' and not q['rows'] and q['elapsed_seconds']<20
  assert not list(d.glob('accepted-column-1-day-65.zip'))
 reports.append(dict(opt=opt,unforced_large_rejection_event=big[0],physical25_and_matrix_origin_restore_small_begin_exact=True,rejected_trial_mutated=mutated,normal_direct_smaller_trial_physical_matrix_flux_exact=True,smaller_trial_hashes=hashes,smaller_trial_not_accepted=True,day65_not_accepted=True))
out=dict(scope='Actual V36 originalday64->65 at35859.892, natural .002 failure, exact rollback and directnative smaller-retry comparison. Smaller attempts also fail; not an accepted retry or daily restart qualification.',results=reports,models_launched=0)
(R/'BLOCK38_REJECTION_RESTORE_QUALIFICATION.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
