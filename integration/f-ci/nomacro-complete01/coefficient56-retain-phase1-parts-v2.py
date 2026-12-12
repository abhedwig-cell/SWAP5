"""Retain the already verified original archive unchanged, split into byte parts."""
from pathlib import Path
import hashlib,json,os,subprocess,zipfile
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
H=lambda b:hashlib.sha256(b).hexdigest();g=lambda *a,**kw:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*a],cwd=R,**kw)
head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
stem='COEFFICIENT56_ORIGINAL_CDE_SHORT_FEEDBACK_AND_STOCK_FAILURE_RAW_V1';out=E/(stem+'.zip');members={}
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for name in z.namelist():
  raw=z.read(name);members[name]=dict(bytes=len(raw),sha256=H(raw))
  if name.startswith('actual-indexed-methods/'):assert raw==g('show',head+':'+name.removeprefix('actual-indexed-methods/'))
 roles=json.loads(z.read('ORIGINAL_ROLES_AND_CONSTITUTIVE_FAILURE_NOT_QUALIFIED.json'))
 assert roles['actual_packaging_observer']==head and roles['genuine_compiled_refusals']==64 and roles['original_reactive_independent_constitutive_stock_qualified'] is False
payload=out.read_bytes();assert len(members)==2809 and len(payload)==95488036
parts=[]
for i,at in enumerate(range(0,len(payload),32*1024*1024),1):
 raw=payload[at:at+32*1024*1024];p=E/(out.name+'.part'+str(i).zfill(3))
 with p.open('xb') as f:f.write(raw)
 parts.append(dict(file=p.name,bytes=len(raw),sha256=H(raw)))
assert b''.join((E/p['file']).read_bytes() for p in parts)==payload
manifest=dict(archive=out.name,bytes=len(payload),sha256=H(payload),parts=parts,members=members,roles=roles,scientific_equivalence='NOT_QUALIFIED',canonical_admission=False)
raw=json.dumps(manifest,indent=2).encode()+b'\n';(E/(stem+'.json')).write_bytes(raw)
failure=dict(status='PACKAGING_SINGLE_BLOB_SIZE_ASSUMPTION_REFUSED_NO_SCIENTIFIC_ROLE_CHANGE',original_archive=out.name,original_archive_bytes=len(payload),original_archive_sha256=H(payload),original_archive_CRC_and_all_member_SHA_verified=True,original_single_blob_limit_bytes=48*1024*1024,correction='Split unchanged original archive into three byte parts; no repackaging or rewritten input, source, executable, result, failed or accepted role.',compiler_executions=0,model_executions=0)
fn='COEFFICIENT56_PHASE1_PACKAGING_SIZE_FAILURE_V1.json';fr=json.dumps(failure,indent=2).encode()+b'\n';(E/fn).write_bytes(fr)
idx=W/'t54final-index-v1/coefficient56-data1.index';assert not idx.exists();env=dict(os.environ,GIT_INDEX_FILE=str(idx));g('read-tree',head,env=env)
mapping=[(stem+'.json',raw)]+[(p['file'],(E/p['file']).read_bytes()) for p in parts]+[(fn,fr),(Path(__file__).name,Path(__file__).read_bytes())]
for name,b in mapping:
 blob=g('hash-object','-w','--stdin',input=b).decode().strip();assert g('cat-file','blob',blob)==b;g('update-index','--add','--cacheinfo','100644,'+blob+',integration/f-ci/nomacro-complete01/'+name,env=env)
tree=g('write-tree',env=env).decode().strip();commit=g('commit-tree',tree,'-p',head,'-m','Preserve exact original CDE56 phase1 evidence in byte parts with failed and accepted roles unchanged').decode().strip();ref='refs/heads/codex/nomacro-coefficient56-data01';g('update-ref',ref,commit,'0'*40)
assert g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false','-c','pack.threads=2','-c','pack.window=0','push','origin',ref+':'+ref],cwd=R,check=True,timeout=180)
print('EXACT_ORIGINAL_PHASE1_CDE56_ARCHIVE_RETAINED',commit,len(members),len(payload),H(payload),len(parts),flush=True)
