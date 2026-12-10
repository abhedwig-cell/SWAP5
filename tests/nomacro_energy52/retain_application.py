"""Read exact retained payloads before reusing them; preserve every new raw byte."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
EXTERNAL=[('d7a6513025bf177bb14ce2bcef4fb6c55919fe82', 'integration/nomacro-energy51/RAW/ENERGY51_APPLICATION_LOCAL_RAW_V1.zip.parts.json', '54c8dcd4c8d3ae94b9886b03be8a6fa68b67a6503d4e62570048620ccd7c5065'), ('015e2210caa66943902d6f4527eda64d9e759acc', 'integration/nomacro-energy52/RAW/ENERGY52_OWNED_LOCAL_RAW_V1.zip', '224f706eecdd29c800bafde64ccef92308bd6dec892d682011f019d0afccf32a'), ('950e7aed95ec8a1785d2c0389c7ca62e9da5f03e', 'integration/nomacro-energy51/RAW/ENERGY51_COMPONENT_LOCAL_RAW_V1.zip', 'f46915730bd2a057e8318bb2b71a1cd009ddcb6ea1353daf1193f9e850fb7617'), ('7d15093707601d83708bb5d9d6fbcb7973863e58', 'integration/nomacro-energy51/RAW/ENERGY51_OWNED_LOCAL_RAW_V1.zip', 'dc73cbeb0e73d719ad4c6ff5c3b0ab6b9e47bdf3b9b9ecd85251dd7287398e7a'), ('048ea9c3af837e8d90c80fdb974caae07a22c895', 'integration/nomacro-energy50/RAW/ENERGY50_APPLICATION_V1_FAILURE_RAW_V1.zip', '6d7c96d0c55c7701d285aced492796a51cda8cfb92c3ef0684742c58f2531abf'), ('b020eeae86c54185ccd01031b129c2ef24bba1ea', 'integration/nomacro-energy52/RAW/ENERGY52_COMPONENT_LOCAL_RAW_V1.zip', 'a28c4696b2a3cea04da6850b6364a2195fd91311dbb7a00943c37b6a8d566291')]
PATH='integration/nomacro-energy52/RAW/ENERGY52_APPLICATION_LOCAL_RAW_V1.zip';REF='refs/heads/codex/nomacro-energy52-application-local-data'
def retain(audit,builds,prepared,output):
    scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir()
    payload={};inventory={};actors={actor};roots=[('audit',audit),('prepared-inputs',prepared),*[(f'application-build{i+1}',p)for i,p in enumerate(builds)]]
    def add(name,b):
        sha=H(b);payload.setdefault(sha,b);inventory[name]=dict(bytes=len(b),sha256=sha,storage=dict(kind='payload',member='payload/'+sha))
    for label,root in roots:
        for p in sorted(root.rglob('*')):
            if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p.read_bytes())
        if label.startswith('application-build'):actors.add(json.loads((root/'build/BUILD.json').read_bytes())['actual_source'])
    actors.add(json.loads((audit/'INDEPENDENT_V2.json').read_bytes())['actual_reader_source'])
    for p in audit.rglob('EXECUTION.json'):
        m=json.loads(p.read_bytes())
        if m.get('actual_runtime_source'):actors.add(m['actual_runtime_source'])
    for p in prepared.rglob('PREPARED52.json'):actors.add(json.loads(p.read_bytes())['actual_source'])
    for path in git('ls-tree','-r','--name-only','HEAD','tests/nomacro_energy52','app/soil_energy52','integration/nomacro-energy52','src/process/mod_terminal_explicit_soil52.f90').decode().splitlines():add('method-and-current-source/'+path,git('cat-file','blob','HEAD:'+path))
    archives={};external={};checked=[]
    for ref,path,pin in EXTERNAL:
        b=git('cat-file','blob',ref+':'+path)
        if path.endswith('.parts.json'):
            ix=json.loads(b);parts=[]
            for row in ix['parts']:
                part=git('cat-file','blob',ref+':'+row['path']);assert len(part)==row['bytes']and H(part)==row['sha256'];parts.append(part)
            b=b''.join(parts);assert len(b)==ix['bytes']and H(b)==ix['sha256']
        assert H(b)==pin;z=zipfile.ZipFile(io.BytesIO(b));archives[ref]=z;actors.add(ref);names=set(z.namelist());used=0
        for sha,body in payload.items():
            if sha in external:continue
            member='payload/'+sha
            if member in names:
                original=z.read(member);assert H(original)==sha and original==body
                external[sha]=dict(kind='accepted_original_zip_member',data=ref,path=path,archive_sha256=pin,member=member);used+=1
        checked.append(dict(data=ref,path=path,sha256=pin,actually_read_matching_payloads=used))
    for name,row in inventory.items():
        if row['sha256']in external:row['storage']=external[row['sha256']]
    manifest=dict(schema='E52_ACTUAL_ORIGINAL_WATER_TRANSITION_FULL_LOCAL_CUSTODY_V1',actual_storage_checkout=actor,source_scope=scope,actual_source_actors=sorted(actors),original_paths=inventory,external_archives=checked,external_used_members_actually_crc_sha_read=True,first_application_and_reader_failures_preserved_with_original_roles=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    archive=output/'ENERGY52_APPLICATION_LOCAL_RAW_V1.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for sha,b in sorted(payload.items()):
            if sha not in external:z.writestr('payload/'+sha,b)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+chr(10))
    body=archive.read_bytes();sha=H(body)
    def verify(blob):
        assert H(blob)==sha
        with zipfile.ZipFile(io.BytesIO(blob))as z:
            assert json.loads(z.read('MANIFEST.json'))==manifest
            for name in z.namelist():
                b=z.read(name)
                if name.startswith('payload/'):assert H(b)==name.split('/')[1]
            verified=set()
            for row in inventory.values():
                pin=row['sha256']
                if pin in verified:continue
                storage=row['storage'];b=archives[storage['data']].read(storage['member'])if storage['kind']=='accepted_original_zip_member'else z.read(storage['member'])
                assert len(b)==row['bytes']and H(b)==pin;verified.add(pin)
    verify(body)
    for label,root in roots:
        now={p.relative_to(root).as_posix():p for p in root.rglob('*')if p.is_file()};expected={n[len(label)+1:]for n in inventory if n.startswith(label+'/')};assert now.keys()==expected
        for n,p in now.items():assert H(p.read_bytes())==inventory[label+'/'+n]['sha256']
    assert git('rev-parse','HEAD').decode().strip()==actor
    env={**os.environ,'GIT_INDEX_FILE':str(output/'git-index')}
    def command(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input)
    command('read-tree','--empty');parts=[]
    for i,start in enumerate(range(0,len(body),8*1024*1024),1):
        b=body[start:start+8*1024*1024];p=PATH+f'.part{i:03d}';oid=command('hash-object','-w','--stdin',input=b).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+p);parts.append(dict(path=p,bytes=len(b),sha256=H(b)))
    index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(body),sha256=sha,parts=parts);ib=(json.dumps(index,indent=2)+chr(10)).encode();oid=command('hash-object','-w','--stdin',input=ib).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+PATH+'.parts.json')
    tree=command('write-tree').decode().strip();parents=[]
    for a in sorted(actors):parents+=['-p',a]
    commit=command('commit-tree',tree,*parents,input=b'Retain genuine E52 actual original-water partial terminal bare full energy and all fifteen cold primaries raw\n').decode().strip()
    actual_index=json.loads(git('cat-file','blob',commit+':'+PATH+'.parts.json'));assert actual_index==index;joined=[]
    for row in actual_index['parts']:
        b=git('cat-file','blob',commit+':'+row['path']);assert len(b)==row['bytes']and H(b)==row['sha256'];joined.append(b)
    verify(b''.join(joined));command('update-ref',REF,commit)
    receipt=dict(status='ALL_ACTUAL_GIT_PARTS_CRC_SHA_AND_USED_EXTERNAL_ORIGINAL_BYTES_READ_BACK',data_commit=commit,ref=REF,index_path=PATH+'.parts.json',sha256=sha,bytes=len(body),parts=len(parts),original_paths=len(inventory),new_distinct_bodies=len(payload)-len(external),actual_storage_checkout=actor,external_archives=checked,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'CUSTODY.json').write_text(json.dumps(receipt,indent=2)+chr(10));print(receipt)
    for z in archives.values():z.close()
    return receipt
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--build',type=pathlib.Path,required=True,action='append');p.add_argument('--prepared',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();retain(a.audit,a.build,a.prepared,a.output)
