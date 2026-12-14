"""Release only three completed own audit copies with exact retained witnesses."""
import json,subprocess,sys
from pathlib import Path
W=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';TOOL=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py')
pin=json.loads((W/'ACTUAL_SUPERSEDED_AUDIT_STORAGE119_CUSTODY_V1.json').read_bytes());assert pin['original_files']==1812 and pin['all_original_and_actual_Git_and_external_archive_member_bytes_read_back'];assert git('ls-remote','origin',pin['ref']).decode().split()[0]==pin['data'];a=RetainedArchive(pin);groups=a.manifest['original_roots'];events=[]
def run(args,allow=(0,)):
 p=subprocess.run([sys.executable,'-B',str(TOOL),*args],cwd=TOOL.parents[2],capture_output=True);events.append(dict(argv=args,returncode=p.returncode,stdout=p.stdout.decode(),stderr=p.stderr.decode()));(W/'SUPERSEDED_AUDIT_RELEASE_EVENTS119.json').write_text(json.dumps(events,indent=2)+'\n');assert p.returncode in allow,events[-1];return json.loads(p.stdout)
for group in groups.values():
 root=Path(group['root']);assert root.parent==W.parent;expected={n:row for n,row in a.manifest['files'].items() if n.startswith(root.name+'/')};actual=[p for p in root.rglob('*') if p.is_file()];assert len(expected)==len(actual)==group['files']
 for p in actual:
  n=root.name+'/'+p.relative_to(root).as_posix();assert p.read_bytes()==a.read(n)
 run(['release','--task',TASK,'--path',str(root)])
preview=run(['cleanup','--task',TASK]);(W/'SUPERSEDED_AUDIT_CLEANUP_PREVIEW119.json').write_text(json.dumps(preview,indent=2)+'\n');assert all(Path(r['path']).is_relative_to(W.parent) for r in preview['results'] if r['status'] in ['eligible','delete'])
result=run(['cleanup','--apply','--task',TASK],allow=(0,3));(W/'SUPERSEDED_AUDIT_CLEANUP_APPLY119.json').write_text(json.dumps(result,indent=2)+'\n')
a=RetainedArchive(pin);removed=[];retained=[]
for n,row in a.manifest['files'].items():
 b=a.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256']
 if n.startswith('operator/'):continue
 p=W.parent/n
 if p.exists():assert p.read_bytes()==b;retained.append(n)
 else:removed.append(n)
assert len(removed)+len(retained)==1812
q=dict(storage_only_pin=pin,original_files=1812,actual_Git_and_external_archive_images_read_after_cleanup=1812,deleted_files=len(removed),retained_files=len(retained),all_original_roles_hashes_and_source_identities_preserved=True,scientific_qualification_changed=False,original_periods_reexecuted=0,compiler_executions=0,root_task_active=True,root_lifecycle_finished=False,cleanup=result,events=events)
(W/'SUPERSEDED_AUDIT_POSTDELETE119.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k not in ['events','cleanup','storage_only_pin']}));print(json.dumps({k:v for k,v in result.items() if k!='results'}))
