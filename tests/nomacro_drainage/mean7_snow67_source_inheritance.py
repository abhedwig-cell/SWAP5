"""Whole literal inverse of reviewed Snow/mean7 bridges; no source/HEAD projection."""
from pathlib import Path
import hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]
PARENT='eb778d199e00657812c506381ec7f8a569863f6f'
REVIEWED='20139cd3e2906f995355e55abccaefc60bf5d3e0'
RECORD='integration/f-ci/nomacro-complete01/SWKMEAN67_LITERAL_PRODUCTION_BRIDGE_INVERSES_V1.json'
RECORD_SHA256='a7b5ab72ae173c11e5e1eccca751e648d1b1807d06a8197f1f5c5b8af1706268'
H=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)


def production():
 head=git('rev-parse','HEAD');raw=git('cat-file','blob','HEAD:'+RECORD);assert H(raw)==RECORD_SHA256
 q=json.loads(raw);assert q['actual_parent_canonical']==PARENT and q['actual_reviewed_postimage']==REVIEWED
 names=set(git('diff','--name-only',PARENT,'HEAD','--','app').decode().splitlines());assert names==set(q['bridges'])|set(q['added'])
 for name,pin in q['bridges'].items():
  before=git('cat-file','blob',PARENT+':'+name);current=git('cat-file','blob','HEAD:'+name);assert H(before)==pin['original_sha256'] and H(current)==pin['reviewed_postimage_sha256']
  assert current==git('cat-file','blob',REVIEWED+':'+name)
  inverse=current.decode('utf-8')
  for edit in reversed(pin['literal_edits']):
   assert edit['new'] and inverse.count(edit['new'])==1
   inverse=inverse.replace(edit['new'],edit['old'],1)
  assert inverse.encode('utf-8')==before
 for name,pin in q['added'].items():assert H(git('cat-file','blob','HEAD:'+name))==pin['sha256']
 for scope in ('src','tools','reference'):assert git('rev-parse','HEAD:'+scope)==git('rev-parse',PARENT+':'+scope)
 assert git('rev-parse','HEAD')==head
 return dict(actual_head=head.decode().strip(),actual_canonical_parent=PARENT,actual_reviewed_program=REVIEWED,whole_existing_bridge_inverses=len(q['bridges']),whole_SRC_tools_reference_unchanged=True,original_Snow_mean7_equation_and_state_owners_unchanged=True,source_or_HEAD_projection=False)


if __name__=='__main__':print(json.dumps(production(),indent=2))
