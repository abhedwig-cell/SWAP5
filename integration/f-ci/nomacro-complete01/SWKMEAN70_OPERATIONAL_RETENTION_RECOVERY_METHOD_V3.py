"""Recover only original archive custody with batched Git tree reads; zero model calls."""
from pathlib import Path
import hashlib,io,json,os,subprocess,zipfile
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');P='integration/f-ci/nomacro-complete01/';REF='refs/heads/codex/nomacro-original-functional-closure70-data01';H=lambda b:hashlib.sha256(b).hexdigest()
def g(*a,input=None,env=None):return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*a],cwd=R,input=input,env=env)
original='d875e52e03cdc170f6411acc92475c50486fc798';old=g('rev-parse',REF).decode().strip();assert old=='dd218f3b39545caf297b2b377b90b77621d294e9'
stem='SWKMEAN70_ORIGINAL_WINDOWS_O0_ACTIVE_IRRIGATION_DAILY_PASS_PREFIX_FAILURE_COMPLETE_PRIMARY_BUILD_AND_NATIVE_ROLES_RAW_V2';meta=(E/(stem+'.json')).read_bytes();q=json.loads(meta);body=(E/(stem+'.zip')).read_bytes()
assert q['actual_model_source']==original and len(body)==q['bytes'] and H(body)==q['sha256']
with zipfile.ZipFile(io.BytesIO(body)) as z:
 assert z.testzip() is None and set(z.namelist())==set(q['members'])
 for name,pin in q['members'].items():b=z.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
 profile=json.loads(z.read('original-failed-primary-profile/RESULT.json'));assert profile['actual_source']==original and profile['trajectory']['days']==7 and profile['status'].startswith('FAILED_')
 event=dict(status='CONTROLLED_OPERATIONAL_RETENTION_RECOVERY_NO_SCIENTIFIC_ACTOR_REPLAY',original_controller='mean7-irrigation70-retain-failed-pilot-v2.py',own_controller_process_id=43292,old_controller_stopped_after_archive_completion=True,reason='5588 serial git cat-file existence calls replaced by two complete exact ls-tree inventories',original_archive_bytes_unchanged=True,original_model_source=original,original_model_failure_unchanged=True,compiler_executions=0,model_executions=0)
 recovery=json.dumps(event,indent=2).encode()+b'\n'
def entries(ref):return {path:mode.split()[2].decode() for row in g('ls-tree','-r','-z',ref,'--',P).split(b'\0') if row for mode,path in [row.split(b'\t',1)]}
prior,current=entries(old),entries(original)
ix=W/'m70-pilot-custody-index-v2/failed-pilot-recovery-v3.index';assert not ix.exists();env=dict(os.environ,GIT_INDEX_FILE=str(ix));g('read-tree',original,env=env)
for path,oid in prior.items():
 if path not in current:g('update-index','--add','--cacheinfo','100644,'+oid+','+path.decode(),env=env)
payload=[(stem+'.json',meta),('SWKMEAN70_OPERATIONAL_RETENTION_RECOVERY_V3.json',recovery),('SWKMEAN70_OPERATIONAL_RETENTION_RECOVERY_METHOD_V3.py',Path(__file__).read_bytes())]+[(pin['file'],body[i*48*1024*1024:(i+1)*48*1024*1024]) for i,pin in enumerate(q['parts'])]
for name,b in payload:
 oid=g('hash-object','-w','--stdin',input=b).decode().strip();assert g('cat-file','blob',oid)==b;g('update-index','--add','--cacheinfo','100644,'+oid+','+P+name,env=env)
tree=g('write-tree',env=env).decode().strip();data=g('commit-tree',tree,'-p',original,'-p',old,input=b'Preserve unchanged original irrigation70 prefix-failure raw after operational custody recovery\n').decode().strip()
back=b''.join(g('cat-file','blob',data+':'+P+v['file']) for v in q['parts']);assert back==body
with zipfile.ZipFile(io.BytesIO(back)) as z:
 assert z.testzip() is None
 for name,pin in q['members'].items():b=z.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
g('update-ref',REF,data,old)
result=dict(actual_data=data,actual_original_model_source=original,original_raw_archive=stem+'.zip',bytes=len(body),sha256=H(body),members=len(q['members']),parts=len(q['parts']),actual_Git_CRC_every_member_readback=True,original_failure_preserved=True,operational_retention_recovery_only=True,scientific_qualification=False,canonical_admission=False)
(E/'SWKMEAN70_ORIGINAL_FAILED_PILOT_GIT_CUSTODY_V2.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
