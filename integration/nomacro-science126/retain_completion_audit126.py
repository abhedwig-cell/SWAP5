import json,pathlib,subprocess,sys
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
W=pathlib.Path(__file__).parent
q=json.loads((W/'GOAL_COMPLETION_AUDIT126_V1.json').read_bytes())
assert q['actual_canonical']==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
assert not q['completion_claim'] and len(q['requirements'])==24
files={p.name:p.read_bytes() for p in W.iterdir() if p.is_file()}
prior=W.parent/'science125-full-energy-frontier-audit-v1'
for p in prior.iterdir():
 if p.is_file():files['prior125/'+p.name]=p.read_bytes()
manifest=dict(schema='SCIENCE126_COMPLETION_AUDIT_EXACT_CUSTODY_V1',actual_canonical=q['actual_canonical'],
 files={n:dict(bytes=len(b),sha256=H(b)) for n,b in files.items()},
 claims=dict(completion=False,root_task_finished=False,historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False),
 prior_goal_turn='Progress through code admission and clean Git restoration.',current_goal_turn='Requirement audit confirms unresolved scope, not new scientific qualification.')
files['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
blobs={n:g('hash-object','-w','--stdin',body=b).decode().strip() for n,b in files.items()}
def tree_for(prefix):
 entries=[];dirs=set()
 for name in sorted(files):
  if not name.startswith(prefix):continue
  rest=name[len(prefix):]
  if '/' in rest:dirs.add(rest.split('/',1)[0])
  else:entries.append('100644 blob '+blobs[name]+'\t'+rest+'\n')
 for d in sorted(dirs):entries.append('040000 tree '+tree_for(prefix+d+'/')+'\t'+d+'\n')
 return g('mktree',body=''.join(entries).encode()).decode().strip()
tree=tree_for('')
for d in ['nomacro-science126','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{d}\n'.encode()).decode().strip()
ref='refs/heads/codex/nomacro-science126-completion-audit-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
args=['commit-tree',tree]
for p in [q['actual_canonical'],'8bce451049353faefeb114b6757e304618f2384d','268c62155a76ca79299b6f2103ad4437758f56da','67d72a20d875e98b2c3c527f0d6a59cd24f36e37']:args+=['-p',p]
data=g(*args,body=b'Retain full goal requirement audit without claiming historical/scientific completion; original practical package and63 original source units actually read; no model replay\n').decode().strip();g('update-ref',ref,data,'0'*40)
for n,b in files.items():assert g('cat-file','blob',data+':integration/nomacro-science126/'+n)==b
pin=dict(data=data,ref=ref,files={n:dict(path='integration/nomacro-science126/'+n,blob=blobs[n],bytes=len(b),sha256=H(b)) for n,b in files.items()},all_actual_Git_bytes_read_back=True)
(W/'COMPLETION_AUDIT_DATA_PIN126.json').write_text(json.dumps(pin,indent=2)+'\n');print(json.dumps(dict(data=data,ref=ref,files=len(files),completion_claim=False,actual_Git_bytes_read_back=True)))
