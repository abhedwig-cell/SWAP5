import json,os,pathlib,subprocess,sys
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
W=pathlib.Path(__file__).parent;OLD=W.parent/'science124-public-energy-route-audit-v1'
pin=json.loads((OLD/'FINAL_RECOVERY_DATA_PIN124.json').read_bytes())
pins=dict(final=pin,completed=json.loads(git('show','HEAD:integration/nomacro-science124/CURRENT_CUSTODY_V1.json'))['completed_native124'])
archives={k:RetainedArchive(p) for k,p in pins.items()};index={}
for k,a in archives.items():
 for logical,row in a.manifest['files'].items():index.setdefault((row['bytes'],row['sha256']),(k,logical))
frontier=json.loads((W/'FRONTIER_DATA_PIN125.json').read_bytes());rows=[]
for p in sorted(OLD.rglob('*')):
 if not p.is_file():continue
 b=p.read_bytes();key=(len(b),H(b))
 if p.name=='FINAL_RECOVERY_DATA_PIN124.json':
  loc=dict(data=frontier['data'],**frontier['files']['SCIENCE124_FINAL_DATA_PIN.json']);assert git('show',loc['data']+':'+loc['path'])==b
 else:
  k,logical=index[key];assert archives[k].read(logical)==b;loc=dict(retained=pins[k],logical=logical)
 rows.append(dict(path=p.relative_to(OLD).as_posix(),bytes=len(b),sha256=H(b),locator=loc))
assert len(rows)==492
(W/'COMPLETED_AUDIT124_PRE_DELETE125.json').write_text(json.dumps(dict(path=str(OLD),files=rows),indent=2)+'\n')
tool='C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py'
task='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
def cli(label,*a):
 p=subprocess.run([sys.executable,'-B',tool,*a],capture_output=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'},timeout=300)
 (W/('AUDIT124_CLEANUP_'+label+'125.json')).write_bytes(p.stdout)
 if p.stderr:(W/('AUDIT124_CLEANUP_'+label+'125.stderr')).write_bytes(p.stderr)
 return p.returncode,json.loads(p.stdout)
code,result=cli('RELEASE','release','--task',task,'--path',str(OLD));assert code==0
code,preview=cli('PREVIEW','cleanup','--task',task);assert code==0
for r in preview['results']:
 if r['status'] not in ['retained','blocked']:assert pathlib.Path(r['path']).resolve()==OLD.resolve()
code,result=cli('APPLIED','cleanup','--apply','--task',task);assert code in [0,3]
fresh={k:RetainedArchive(p) for k,p in pins.items()}
for row in rows:
 loc=row['locator']
 if 'retained' in loc:b=fresh[next(k for k,p in pins.items() if p==loc['retained'])].read(loc['logical'])
 else:b=git('show',loc['data']+':'+loc['path'])
 assert len(b)==row['bytes'] and H(b)==row['sha256']
out=dict(status='FINISHED_124_AUDIT_RELEASED_EXACT_GIT_READ_BACK',physical_directory_absent=not OLD.exists(),actual_post_delete_Git_file_reads=len(rows),
 cleanup_exit_code=code,blocked=[r for r in result['results'] if r['status']=='blocked'],net_free_change=result['net_free_change'],free_after=result['free_after'],root_task_finished=False)
(W/'COMPLETED_AUDIT124_POST_DELETE125.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
