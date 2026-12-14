import json,pathlib,subprocess,sys
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
W=pathlib.Path(__file__).parent
OLD=W.parent/'science124-public-energy-route-audit-v1'
q=json.loads((W/'CURRENT_FULL_ENERGY_FRONTIER125_V1.json').read_bytes())
assert q['actual_reader_source']==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
assert len(q['semantic_counterfactuals'])==3 and len(q['current_source'])==5
ref='refs/heads/codex/nomacro-science125-frontier-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
files={p.name:p.read_bytes() for p in W.iterdir() if p.is_file()}
files['SCIENCE124_FINAL_DATA_PIN.json']=(OLD/'FINAL_RECOVERY_DATA_PIN124.json').read_bytes()
manifest=dict(schema='SCIENCE125_SOURCE_ONLY_CURRENT_FRONTIER_RECOVERY_V1',actual_source=q['actual_reader_source'],
 files={n:dict(bytes=len(b),sha256=H(b)) for n,b in files.items()},
 semantic_controls=3,original_and_current_relevant_source_Git_objects_preserved_by_parent=True,
 canonical_changes=0,model_executions=0,compiler_executions=0,new_scientific_qualification=False,
 whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',root_task_active=True)
files['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
blobs={n:g('hash-object','-w','--stdin',body=b).decode().strip() for n,b in files.items()}
tree=g('mktree',body=''.join('100644 blob '+blobs[n]+'\t'+n+'\n' for n in sorted(files)).encode()).decode().strip()
for d in ['nomacro-science125','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{d}\n'.encode()).decode().strip()
data=g('commit-tree',tree,'-p',q['actual_reader_source'],'-p','6c5f623336f2b6b71ed6995f4e0d0017dcc87882',body=b'Retain current original-material full energy frontier and three semantic source controls; no new model qualification or canonical source change\n').decode().strip()
g('update-ref',ref,data,'0'*40)
for n,b in files.items():assert g('cat-file','blob',data+':integration/nomacro-science125/'+n)==b
pin=dict(data=data,ref=ref,files={n:dict(path='integration/nomacro-science125/'+n,blob=blobs[n],bytes=len(b),sha256=H(b)) for n,b in files.items()},actual_Git_bytes_read_back=True)
(W/'FRONTIER_DATA_PIN125.json').write_text(json.dumps(pin,indent=2)+'\n');print(json.dumps(dict(data=data,ref=ref,files=len(files),actual_Git_bytes_read_back=True)))
