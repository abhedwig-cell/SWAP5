"""Read actual closed E22 science/admission; never replay its owner at E23."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='b1d0b88d921d1a1d0b29a251817505635f8bfa55';DATA='24eb50f202e4b2c6462ec31887d7e1cb7d50cd80';PREFIX='integration/nomacro-energy22/';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def checked(path,pin):
 body=blob(DATA,PREFIX+path);assert H(body)==pin;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():assert len(z.read(n))==p['bytes'] and H(z.read(n))==p['sha256']
 return z
def verify():
 status=json.loads(blob(BASE,PREFIX+'STATUS.json'));assert status['qualified'] and status['canonical_admitted'] and not status['whole_SWAP_energy_qualified'] and not status['original_Gash_application_qualified']
 receipt=json.loads(blob(BASE,PREFIX+'CANONICAL_ADMISSION_RECEIPT.json'));assert receipt['M']=='22011557b80e6be949aa9bacf3d723301f6433ae'
 audit=checked('AUDIT/ENERGY22_ADMISSION_RAW_V1.zip','7aff3fe2c96be33bc5996894872e636f410506d07f838f0fded002793e8b3661')
 for actor in ('C','S','M'):
  q=json.loads(audit.read('audit/'+actor+'_SOURCE.json'));assert q['actual_head']==receipt[actor] and q['actual_tree']==receipt['tree'] and git('rev-parse',receipt[actor]+'^{tree}').decode().strip()==receipt['tree'] and q['status']=='ACTUAL_CURRENT_INSTANTANEOUS_WET_BRADEN_CROP_COMPLETE_ENERGY_POST_B1_ROLLBACK_FOUR_HOST_PASS'
 for label in ('PR','CANONICAL'):
  q=json.loads(audit.read('audit/'+label+'_SOURCE_HTTP_CUSTODY.json'));body=audit.read('audit/'+str(q['artifact_id'])+'.zip');assert H(body)==q['sha256']
  with zipfile.ZipFile(io.BytesIO(body)) as z:
   member=z.read(q['member']);assert H(member)==q['member_sha256'];r=json.loads(member);assert r['actual_head']==q['actual_head'] and r['actual_tree']==receipt['tree']
 checked('RAW/ENERGY22_RAW_V1.zip','818c91025a91724ae472ca1c633f6ba11c317429c41664ab97b83ed1f69231b0');checked('RAW/ENERGY22_LOCAL_CHECKPOINT01.zip','71530f99ded9b37fd9b291006dd5972c3eaac9c058addb177e3e7b4ee377ffa3')
 metadata=checked('AUDIT/ENERGY22_METADATA_SCOPE_V1.zip','2f39aa8c1e10b88e5d657cdc6dd763721e8619b278f9b11435a699a4f59c55e8');mf=json.loads(metadata.read('MANIFEST.json'));assert mf['actors']['M']==BASE and mf['exact_four_metadata_files_only'] and mf['actual_genuine_S_not_candidate']
 assert set(git('diff','--name-only',receipt['M'],BASE).decode().splitlines())=={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 assert all(git('rev-parse',head+'^{tree}').decode().strip()==mf['tree'] for head in mf['actors'].values())
 final=blob(DATA,PREFIX+'AUDIT/ENERGY22_FINAL_RESOURCE_RECEIPT_V1.json');assert H(final)=='f8b355eeb9d0b6e2544727bee35de5d00b95b0362e242827f69879631320ce43';resource=json.loads(final);assert resource['active_migration_task_not_finished'] and resource['code']==receipt['M'] and resource['metadata']==BASE
 return dict(data=DATA,code=receipt['M'],metadata=BASE,original_admission_raw_sha256='7aff3fe2c96be33bc5996894872e636f410506d07f838f0fded002793e8b3661',original_source_actor_and_censored_duplicate_read_roles_retained=True,unselected_metadata_post_checkout_role=mf['unselected_post_checkout_cleanup_pending'],old_owners_replayed=False)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
