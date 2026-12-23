"""Read closed E20 actual admissions and original roles, never replay its owner."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='87bbaa08129b64f9c419c3180a654b6a07d45069';DATA='f67305a2799d0a3f0f665da1647ae7bef9ada48c';PREFIX='integration/nomacro-energy20/'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def checked(path,pin):
    b=blob(DATA,PREFIX+path);assert H(b)==pin
    z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
    for n,q in mf['files'].items():assert len(z.read(n))==q['bytes'] and H(z.read(n))==q['sha256']
    return z

def verify():
    status=json.loads(blob(BASE,PREFIX+'STATUS.json'));assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
    receipt=json.loads(blob(BASE,PREFIX+'CANONICAL_ADMISSION_RECEIPT.json'));assert receipt['M']=='6d0064968c5d2d7cc8fc0a6ab380750da758361a'
    audit=checked('AUDIT/ENERGY20_ADMISSION_RAW_V1.zip','b8e8ed49655ca0f05a2fc267c20b8ad2d0a24312182e93ceb922f3908955dc56')
    for actor in ('C','S','M'):
        q=json.loads(audit.read('audit/'+actor+'_SOURCE.json'));assert q['actual_head']==receipt[actor] and q['actual_tree']==receipt['tree']
        assert git('rev-parse',receipt[actor]+'^{tree}').decode().strip()==receipt['tree']
        assert q['status']=='ACTUAL_CURRENT_COMPLETE_SOIL_SKIN_LEAF_EXTERNAL_LATE_REFUSAL_AND_OLD_ABI_FOUR_HOST_PASS'
    for label in ('PR','CANONICAL'):
        q=json.loads(audit.read('audit/'+label+'_SOURCE_HTTP_CUSTODY.json'));b=audit.read('audit/'+str(q['artifact_id'])+'.zip');assert H(b)==q['sha256']
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            member=z.read(q['member']);assert H(member)==q['member_sha256'];r=json.loads(member);assert r['actual_head']==q['actual_head'] and r['actual_tree']==receipt['tree']
    checked('RAW/ENERGY20_RAW_V1.zip','66b27248eeeb8001c57a1e1e9fa66e6e21948a060414cd652fb30a15bb7c1237')
    checked('RAW/ENERGY20_LOCAL_CHECKPOINT01.zip','deb37fb876d90779d5d9bb6690503ede83bb4c108a59be937c5cac36aa8ab56b')
    metadata=checked('AUDIT/ENERGY20_METADATA_SCOPE_V1.zip','3b7c09e52e6ddd8774121bf444e13ce55bfa8f030d1731e93e99eb2324f68c6d')
    mf=json.loads(metadata.read('MANIFEST.json'));assert mf['actors']['M']==BASE
    assert set(git('diff','--name-only',receipt['M'],BASE).decode().splitlines())=={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
    assert all(git('rev-parse',v+'^{tree}').decode().strip()==mf['tree'] for v in mf['actors'].values())
    final=blob(DATA,PREFIX+'AUDIT/ENERGY20_FINAL_RESOURCE_RECEIPT_V1.json');assert H(final)=='f0391137814baa67a7c05f46a83c674d53fbf5d19404b6f46d8a109643522f7e'
    resource=json.loads(final);assert resource['active_migration_task_not_finished'] and resource['code']==receipt['M'] and resource['metadata']==BASE
    return dict(data=DATA,code=receipt['M'],metadata=BASE,admission_sha256='b8e8ed49655ca0f05a2fc267c20b8ad2d0a24312182e93ceb922f3908955dc56',original_admission_metadata_and_failed_initial_S_label_roles_retained=True,old_owners_replayed=False)

if __name__=='__main__':print(json.dumps(verify(),indent=2))
