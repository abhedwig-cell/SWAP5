"""Preserve one exact probe input; do not promote it to historical/model evidence."""
from pathlib import Path
import hashlib,json,os,subprocess
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=E.parent
p=W/'c58extramathv2/growth/inputs/swap.swp';raw=p.read_bytes();H=lambda b:hashlib.sha256(b).hexdigest()
g=lambda *a,**kw:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*a],cwd=R,**kw)
M='1d2a926f014a3bcc7abc9c1b3eceb5ddc16cbea4';assert g('rev-parse','HEAD').decode().strip()==M
blob=g('hash-object','-w','--stdin',input=raw).decode().strip();assert g('cat-file','blob',blob)==raw
record=dict(status='EXACT_READONLY_PROBE_INPUT_STORAGE_CUSTODY_ONLY_NOT_NEW_SCIENTIFIC_ADMISSION',original_physical_path=str(p),original_relative_path='growth/inputs/swap.swp',retained_path='probe-inputs/growth/inputs/swap.swp',bytes=len(raw),sha256=H(raw),blob=blob,role='Original read-only archived-science probe input; differs from original runtime input; retain exact probe bytes without reclassifying the original runtime or native evidence',actual_science_data='7ff38807416edb6798100cafc94054820b186804',actual_source=M,compiler_executions=0,model_executions=0,canonical_admission=False)
idx=W/'t54final-index-v1/coefficient58-extra2-storage.index';assert not idx.exists();env=dict(os.environ,GIT_INDEX_FILE=str(idx));g('read-tree','--empty',env=env)
body=json.dumps(record,indent=2).encode()+b'\n'
for name,b in [(record['retained_path'],raw),('manifest.json',body),('controller.py',Path(__file__).read_bytes())]:
 oid=g('hash-object','-w','--stdin',input=b).decode().strip();assert g('cat-file','blob',oid)==b;g('update-index','--add','--cacheinfo','100644,'+oid+','+name,env=env)
tree=g('write-tree',env=env).decode().strip();commit=g('commit-tree',tree,'-p',M,'-m','Retain exact completed calendar58 readonly probe input with original role').decode().strip();ref='refs/heads/codex/storage-retained/closed58-extra2-probe-input-20261204';g('update-ref',ref,commit,'0'*40)
assert g('cat-file','blob',commit+':'+record['retained_path'])==raw and g('cat-file','blob',commit+':manifest.json')==body
record.update(retained_ref=ref,retained_commit=commit)
with (E/'COEFFICIENT58_EXTRA2_PROBE_INPUT_STORAGE_CUSTODY_V1.json').open('x',encoding='utf8') as f:json.dump(record,f,indent=2);f.write('\n')
subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false','-c','pack.threads=2','-c','pack.window=0','push','origin',ref+':'+ref],cwd=R,check=True,timeout=180)
print(record['status'],commit,len(raw),H(raw),flush=True)
