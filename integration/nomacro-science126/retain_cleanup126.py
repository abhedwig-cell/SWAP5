import json,pathlib,subprocess
W=pathlib.Path(__file__).parent;R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
assert not g('status','--porcelain')
files={p.name:p.read_bytes() for p in W.iterdir() if p.is_file()}
blobs={n:g('hash-object','-w','--stdin',body=b).decode().strip() for n,b in files.items()}
tree=g('mktree',body=''.join('100644 blob '+blobs[n]+'\t'+n+'\n' for n in sorted(files)).encode()).decode().strip()
for d in ['nomacro-science126','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{d}\n'.encode()).decode().strip()
ref='refs/heads/codex/nomacro-science126-audit-storage-data-v1';assert not g('for-each-ref','--format=%(refname)',ref)
data=g('commit-tree',tree,'-p','a6bc9cf1dd6984bc563e42df4b03f94c2005bb88',body=b'Retain exact completed125 audit cleanup and current completion audit records; main goal remains incomplete and active\n').decode().strip()
g('update-ref',ref,data,'0'*40)
for n,b in files.items():assert g('cat-file','blob',data+':integration/nomacro-science126/'+n)==b
print(json.dumps(dict(data=data,ref=ref,files=len(files),actual_Git_bytes_read_back=True,root_task_finished=False)))
