import hashlib, io, json, os, subprocess, zipfile
from pathlib import Path
E=Path(__file__).parent
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
def g(*args, **kw):
 return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=R,**kw)
H=lambda b:hashlib.sha256(b).hexdigest()
parent='c51cc0f3950f255a9489a996d331d543b3a7fd19'
C='56da8e6afb7a6e8bb5e918606585b798d8d30d1e'
base='integration/f-ci/nomacro-complete01/'
stem='COEFFICIENT55_CURRENT_SOURCE_ADMISSION_CONTROLS_RAW_V12'
manifest=json.loads(g('show',parent+':'+base+stem+'.json'))
payload=g('show',parent+':'+base+stem+'.zip')
assert len(payload)==manifest['bytes'] and H(payload)==manifest['sha256']
with zipfile.ZipFile(io.BytesIO(payload)) as z:
 assert z.testzip() is None
 assert set(z.namelist())==set(manifest['members'])
 for name,item in manifest['members'].items():
  raw=z.read(name)
  assert len(raw)==item['bytes'] and H(raw)==item['sha256']
  if name.startswith('actual-indexed-methods/'):
   assert raw==g('show',C+':'+name.removeprefix('actual-indexed-methods/'))
  elif (E/name).is_file():assert raw==(E/name).read_bytes()
 controls=json.loads(z.read('COEFFICIENT55_FOUR_ACTUAL_CURRENT_NEGATIVES_V1.json'))['controls']
 for item in controls:
  assert item['actual_head'] in g('rev-list','--parents','-n','1',parent).decode().split()[1:]
  assert z.read('COEFFICIENT55_GENUINE_CONTROL_GIT_COMMIT_'+item['actual_head']+'.bin')==g('cat-file','commit',item['actual_head'])
 rawcontrol=next(x for x in controls if x['role']=='RAW')
 assert rawcontrol['path']==base+'COEFFICIENT55_DUAL_HOST_ARCHIVED_SCIENCE_AND_METHOD_CUSTODY_RAW_V10.zip'
 assert H(g('show',C+':'+rawcontrol['path']))==rawcontrol['original_sha256']
 assert H(g('show',rawcontrol['actual_head']+':'+rawcontrol['path']))==rawcontrol['mutated_sha256']
record=dict(status='EXACT_GIT_BYTES_CRC_ALL_MEMBER_HASHES_METHODS_AND_GENUINE_CONTROL_COMMITS_VERIFIED',data12=parent,candidate=C,archive_sha256=H(payload),members=len(manifest['members']),raw_control_actual_path=rawcontrol['path'],clarification='The preserved V12 packaging script contains an unused literal RAW path changed from V10 to V12 while adapting the packaging script. That literal was used only to enumerate actual_head/actual_anchor commits. It did not execute a control or modify any original control record, gate, source or artifact. The original controller, independent Git verifier and control records all retain the actual V10 path. Those original bytes and original roles remain authoritative.',models_or_compilers_executed=0,source_or_HEAD_projected=False,excluded_tillage9_model_periods=0,canonical_admission=False)
name='COEFFICIENT55_CURRENT_CONTROLS_CUSTODY_CLARIFICATION_V1.json'
raw=(json.dumps(record,indent=2)+'\n').encode();(E/name).write_bytes(raw)
idx=E.parent/'t54final-index-v1/coefficient55-data13.index'
assert not idx.exists()
env=dict(os.environ,GIT_INDEX_FILE=str(idx))
g('read-tree',parent,env=env)
for path,b in [(name,raw),(Path(__file__).name,Path(__file__).read_bytes())]:
 blob=g('hash-object','-w','--stdin',input=b).decode().strip()
 g('update-index','--add','--cacheinfo','100644,'+blob+','+base+path,env=env)
tree=g('write-tree',env=env).decode().strip()
commit=g('commit-tree',tree,'-p',parent,'-m','Verify exact current55 control custody and clarify unused packaging literal').decode().strip()
ref='refs/heads/codex/nomacro-coefficient55-data01'
g('update-ref',ref,commit,parent)
assert g('rev-parse','HEAD').decode().strip()==C and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false','-c','pack.threads=2','-c','pack.window=0','push','origin',ref+':'+ref],cwd=R,check=True,timeout=180)
print(json.dumps(dict(commit=commit,**record)),flush=True)
