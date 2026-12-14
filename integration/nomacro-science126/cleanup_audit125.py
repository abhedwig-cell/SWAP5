import json,os,pathlib,subprocess,sys
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
W=pathlib.Path(__file__).parent;OLD=W.parent/'science125-full-energy-frontier-audit-v1'
pin=json.loads((W/'COMPLETION_AUDIT_DATA_PIN126.json').read_bytes())
rows={n.removeprefix('prior125/'):row for n,row in pin['files'].items() if n.startswith('prior125/')}
assert set(rows)=={p.relative_to(OLD).as_posix() for p in OLD.rglob('*') if p.is_file()}
for n,row in rows.items():
 b=(OLD/n).read_bytes();assert len(b)==row['bytes'] and H(b)==row['sha256'] and git('show',pin['data']+':'+row['path'])==b
assert git('ls-remote','origin',pin['ref']).decode().split()[0]==pin['data']
TOOL='C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py';TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
def cli(label,*a):
 p=subprocess.run([sys.executable,'-B',TOOL,*a],capture_output=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'},timeout=300)
 (W/('AUDIT125_CLEANUP_'+label+'126.json')).write_bytes(p.stdout)
 if p.stderr:(W/('AUDIT125_CLEANUP_'+label+'126.stderr')).write_bytes(p.stderr)
 return p.returncode,json.loads(p.stdout)
code,r=cli('RELEASE','release','--task',TASK,'--path',str(OLD));assert code==0
code,p=cli('PREVIEW','cleanup','--task',TASK);assert code==0
for r in p['results']:
 if r['status'] not in ['retained','blocked']:assert pathlib.Path(r['path']).resolve()==OLD.resolve()
code,r=cli('APPLIED','cleanup','--apply','--task',TASK);assert code in [0,3]
for n,row in rows.items():
 b=git('show',pin['data']+':'+row['path']);assert len(b)==row['bytes'] and H(b)==row['sha256']
out=dict(status='FINISHED125_AUDIT_RELEASED_AFTER_EXACT_GIT_CUSTODY',path=str(OLD),physical_directory_absent=not OLD.exists(),fresh_post_cleanup_Git_file_reads=len(rows),retained_data=pin['data'],cleanup_exit_code=code,blocked=[x for x in r['results'] if x['status']=='blocked'],net_free_change=r['net_free_change'],free_after=r['free_after'],root_task_finished=False)
(W/'AUDIT125_CLEANUP_POST126.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
