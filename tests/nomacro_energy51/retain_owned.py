"""Actual owned-state custody, deduplicating only fully read previous Git bytes."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
OLD='950e7aed95ec8a1785d2c0389c7ca62e9da5f03e';OP='integration/nomacro-energy51/RAW/ENERGY51_COMPONENT_LOCAL_RAW_V1.zip'
PATH='integration/nomacro-energy51/RAW/ENERGY51_OWNED_LOCAL_RAW_V1.zip';REF='refs/heads/codex/nomacro-energy51-owned-data'
def retain(audit,build,output):
    scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir()
    oldbody=git('cat-file','blob',OLD+':'+OP);assert H(oldbody)=='f46915730bd2a057e8318bb2b71a1cd009ddcb6ea1353daf1193f9e850fb7617'
    external={}
    with zipfile.ZipFile(io.BytesIO(oldbody))as z:
        for n in z.namelist():
            b=z.read(n)
            if n.startswith('payload/'):
                assert H(b)==n.split('/')[1];external[H(b)]=dict(commit=OLD,archive=OP,archive_sha256=H(oldbody),member=n)
    inventory={};payload={};actors={actor,OLD}
    def add(name,b):
        sha=H(b);row=dict(bytes=len(b),sha256=sha)
        if sha in external:row['external']=external[sha]
        else:row['member']='payload/'+sha;payload.setdefault(sha,b)
        inventory[name]=row
    for label,root in [('audit',audit),('owned-build',build)]:
        for p in sorted(root.rglob('*')):
            if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p.read_bytes())
    actors.add(json.loads((build/'build/BUILD.json').read_bytes())['actual_source'])
    actors.add(json.loads((audit/'OWNED_QUALIFICATION_V1.json').read_bytes())['actual_reader_source'])
    for path in git('ls-tree','-r','--name-only','HEAD','tests/nomacro_energy51','app/soil_energy51','integration/nomacro-energy51','src/process/mod_partial_phase_soil51.f90').decode().splitlines():add('actual-source/'+path,git('cat-file','blob','HEAD:'+path))
    for a in sorted(actors):add('actual-actors/'+a+'.commit',git('cat-file','commit',a))
    manifest=dict(schema='E51_PRIMARY_MASS_OWNED_ALL_ACTUAL_RAW_CUSTODY_V1',actual_storage_checkout=actor,source_scope=scope,accepted_external_data=OLD,all_external_actual_members_crc_sha_read=True,original_paths=inventory,actual_source_actors=sorted(actors),whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    archive=output/'ENERGY51_OWNED_LOCAL_RAW_V1.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for sha,b in sorted(payload.items()):z.writestr('payload/'+sha,b)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+chr(10))
    body=archive.read_bytes();sha=H(body)
    def verify(blob):
        assert H(blob)==sha
        with zipfile.ZipFile(io.BytesIO(blob))as z,zipfile.ZipFile(io.BytesIO(oldbody))as old:
            assert json.loads(z.read('MANIFEST.json'))==manifest
            for n in z.namelist():
                b=z.read(n)
                if n.startswith('payload/'):assert H(b)==n.split('/')[1]
            for row in inventory.values():
                if 'external'in row:b=old.read(row['external']['member'])
                else:b=z.read(row['member'])
                assert len(b)==row['bytes']and H(b)==row['sha256']
    verify(body)
    for label,root in [('audit',audit),('owned-build',build)]:
        for p in root.rglob('*'):
            if p.is_file():assert H(p.read_bytes())==inventory[label+'/'+p.relative_to(root).as_posix()]['sha256']
    assert git('rev-parse','HEAD').decode().strip()==actor
    env={**os.environ,'GIT_INDEX_FILE':str(output/'git-index')}
    def command(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input)
    command('read-tree','--empty');oid=command('hash-object','-w','--stdin',input=body).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+PATH)
    tree=command('write-tree').decode().strip();parents=[]
    for a in sorted(actors):parents+=['-p',a]
    commit=command('commit-tree',tree,*parents,input=b'Retain genuine E51 primary state, real refusals and fresh-process cold evidence\n').decode().strip()
    verify(git('cat-file','blob',commit+':'+PATH));command('update-ref',REF,commit)
    receipt=dict(status='ALL_ACTUAL_GIT_CRC_SHA_AND_EXTERNAL_ORIGINAL_BYTES_READ_BACK',data_commit=commit,ref=REF,path=PATH,sha256=sha,bytes=len(body),original_paths=len(inventory),new_distinct_bodies=len(payload),accepted_external_data=OLD,actual_storage_checkout=actor,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'CUSTODY.json').write_text(json.dumps(receipt,indent=2)+chr(10));print(receipt);return receipt
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();retain(a.audit,a.build,a.output)
