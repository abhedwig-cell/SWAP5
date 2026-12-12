"""Read closed E21 real C/S/M, source HTTPs and custody; never replay its owner."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';DATA='05712ea86de43802bd9845cb2b263f2cee167bc9';PREFIX='integration/nomacro-energy21/';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def checked(path,pin):
 b=blob(DATA,PREFIX+path);assert H(b)==pin;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,q in mf['files'].items():assert len(z.read(n))==q['bytes'] and H(z.read(n))==q['sha256']
 return z
def verify():
 status=json.loads(blob(BASE,PREFIX+'STATUS.json'));assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
 receipt=json.loads(blob(BASE,PREFIX+'CANONICAL_ADMISSION_RECEIPT.json'));assert receipt['M']=='1933f99d301405a3dc520b41179ba619a4dda240'
 audit=checked('AUDIT/ENERGY21_ADMISSION_RAW_V1.zip','c840ba21db0dc06a064e788f7921868078ab46c738c797766bd706f594daa8bc')
 for actor in ('C','S','M'):
  q=json.loads(audit.read('audit/'+actor+'_SOURCE.json'));assert q['actual_head']==receipt[actor] and q['actual_tree']==receipt['tree'] and git('rev-parse',receipt[actor]+'^{tree}').decode().strip()==receipt['tree']
  assert q['status']=='ACTUAL_CURRENT_ORIGINAL_DRY_SIMPLE_CROP_COMPLETE_ENERGY_POST_B1_THERMAL_ROLLBACK_FOUR_HOST_PASS'
 for label in ('PR','CANONICAL'):
  q=json.loads(audit.read('audit/'+label+'_SOURCE_HTTP_CUSTODY.json'));b=audit.read('audit/'+str(q['artifact_id'])+'.zip');assert H(b)==q['sha256']
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   member=z.read(q['member']);assert H(member)==q['member_sha256'];r=json.loads(member);assert r['actual_head']==q['actual_head'] and r['actual_tree']==receipt['tree']
 checked('RAW/ENERGY21_RAW_V1.zip','c03a6913c39b1a20402a874531d2992a8b9f35abc0a0cd68ba3e7fcf8c8069e7')
 checked('RAW/ENERGY21_LOCAL_CHECKPOINT01.zip','b7c894db7ff22416b9c2929cd1c60f4d527d49c8a4b94b94e52e4dbf6a80a025')
 metadata=checked('AUDIT/ENERGY21_METADATA_SCOPE_V1.zip','0ea7ee40fb535d86f9d866423693cac5b001dd72b868b2009ac6d9691e217925');mf=json.loads(metadata.read('MANIFEST.json'));assert mf['actors']['M']==BASE
 assert set(git('diff','--name-only',receipt['M'],BASE).decode().splitlines())=={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 assert all(git('rev-parse',v+'^{tree}').decode().strip()==mf['tree'] for v in mf['actors'].values())
 final=blob(DATA,PREFIX+'AUDIT/ENERGY21_FINAL_RESOURCE_RECEIPT_V1.json');assert H(final)=='69b09584acf83d7280814c60e4a09234009834da592225b778d6dd0f5da530ed';resource=json.loads(final);assert resource['active_migration_task_not_finished'] and resource['code']==receipt['M'] and resource['metadata']==BASE
 return dict(data=DATA,code=receipt['M'],metadata=BASE,original_admission_raw_sha256='c840ba21db0dc06a064e788f7921868078ab46c738c797766bd706f594daa8bc',original_negative_setup_failure_roles_retained=True,old_owners_replayed=False)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
