"""Retain the compact completed cleanup audit using in-memory Git trees."""
from pathlib import Path
import json,subprocess,hashlib
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');P='integration/f-ci/nomacro-complete01';REF='refs/heads/codex/nomacro-release06-data01';TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
def git(*a,input=None):return subprocess.check_output(['git','-c','gc.auto=0',*a],cwd=R,input=input)
prior=git('rev-parse',REF).decode().strip();assert prior=='80bac7b3ba28099ed40a7e74e23830403a5c0468'
state=json.loads(Path('C:/Users/Veldh012/.codex/storage/swap5/state.json').read_text());remaining={key:r for key,r in state['resources'].items() if r.get('task')==TASK and r.get('status')=='registered' and not r.get('released')}
assert not any('release06-' in r['path'] for r in remaining.values())
disposition=dict(role='Storage disposition, no scientific admission or completion of the broader historical task',practical_release_complete=True,current_final_canonical='c44348fda5bab6acbd7bbfcc8ce5f17a125dcf41',completed_release_probes_released_and_deleted=4,storage_lifecycle_state=state['tasks'][TASK]['state'],reason='Pre-existing resumable historical resources include unassessed scientific raw/input or baseline dependencies. They are preserved without a new model campaign or an assumption of disposability. This does not block delivery of the completed practical core.',remaining_owned_unreleased_resources=remaining)
(E/'RELEASE06_FINAL_STORAGE_DISPOSITION_V1.json').write_text(json.dumps(disposition,indent=2)+'\n',encoding='utf8',newline='\n')
files={n:(E/n).read_bytes() for n in ['RELEASE06_FINAL_PROBE_RELEASES_V3.json','RELEASE06_FINAL_CLEANUP_PREVIEW_V3.json','RELEASE06_FINAL_CLEANUP_APPLY_V3.json','RELEASE06_FINAL_STORAGE_DISPOSITION_V1.json']}
for n in ['release06-release-completed-probes-v3.py','release06-retain-cleanup-audit-v1.py']:files['RELEASE06_METHOD_'+n]=(E/n).read_bytes()
def entries(spec):
 return {name:header for row in git('ls-tree','-z',spec).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
rows=entries(prior+':'+P)
for name,body in files.items():
 oid=git('hash-object','-w','--stdin',input=body).strip();rows[name.encode()]=b'100644 blob '+oid
tree=git('mktree','-z',input=b''.join(header+b'\t'+name+b'\0' for name,header in sorted(rows.items()))).decode().strip()
parts=P.split('/')
for index in range(len(parts)-1,-1,-1):
 parent='/'.join(parts[:index]);rows=entries(prior+':'+parent if parent else prior);rows[parts[index].encode()]=b'040000 tree '+tree.encode()
 tree=git('mktree','-z',input=b''.join(header+b'\t'+name+b'\0' for name,header in sorted(rows.items()))).decode().strip()
data=git('commit-tree',tree,'-p',prior,input=b'Retain completed release probe cleanup audit and explicit historical storage disposition\n').decode().strip()
for name,body in files.items():assert git('cat-file','blob',data+':'+P+'/'+name)==body
git('update-ref',REF,data,prior)
(E/'RELEASE06_FINAL_CLEANUP_GIT_CUSTODY_V1.json').write_text(json.dumps(dict(data_commit=data,previous_data=prior,all_new_audit_blobs_read_back=True,files={n:hashlib.sha256(b).hexdigest() for n,b in files.items()}),indent=2)+'\n',encoding='utf8');print(data,'remaining historical resources',len(remaining))
