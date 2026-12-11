import hashlib,json,os,subprocess
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=Path(__file__).parent
def git(*a,body=None,env=None):return subprocess.check_output(['git',*a],cwd=R,input=body,env=env)
base='b6dd6ddb11b0ac8096c2dbd33f771d6e4cf4ffdc';assert git('rev-parse','HEAD').decode().strip()==base and not git('status','--porcelain');probe=json.loads((W/'DIAGNOSTIC_SOURCE_CUSTODY67_V1.json').read_bytes())
files={'tests/nomacro_science67/read_diagnostic67.py':(W/'read_diagnostic67.py').read_bytes(),'integration/nomacro-science67/METHOD/PERSIST_DIAGNOSTIC_READER67.py':Path(__file__).read_bytes()};index=W/'diagnostic-reader67-private-index';assert not index.exists();env={**os.environ,'GIT_INDEX_FILE':str(index)};git('read-tree','--empty',env=env)
for path,b in files.items():
 oid=git('hash-object','-w','--stdin',body=b).decode().strip();git('update-index','--add','--cacheinfo','100644,'+oid+','+path,env=env)
tree=git('write-tree',env=env).decode().strip();c=git('commit-tree',tree,'-p',base,'-p',probe['data'],body=b'Persist independent diagnostic67 inventory/native-equation reader before actual read\n').decode().strip();ref='refs/heads/codex/nomacro-science67-diagnostic-reader-data';git('update-ref',ref,c,'0'*40)
for path,b in files.items():assert git('show',c+':'+path)==b
git('push','origin',ref);r=dict(data=c,ref=ref,files={p:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()) for p,b in files.items()},source_persisted_before_read=True);(W/'DIAGNOSTIC_READER_CUSTODY67_V1.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
