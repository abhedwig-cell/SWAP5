"""Retain original HTTP ZIPs once and every actual fresh proof with byte custody."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check,git
from tests.nomacro_energy51.read_http import SCI,RUN,DATA
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2)+chr(10)).encode()
PATH='integration/nomacro-energy51/RAW/ENERGY51_NATIVE_RAW_V1.zip';REF='refs/heads/codex/nomacro-energy51-native-data'
LOCAL='d7a6513025bf177bb14ce2bcef4fb6c55919fe82'
def retain(http,local,owned_o2,output):
    scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir()
    api=json.loads((http/'API.json').read_bytes());closure=json.loads((http/'NATIVE4_CLOSURE_V1.json').read_bytes());assert closure['scientific_actor']==SCI and closure['run_id']==RUN and closure['native_four_contexts_qualified']
    inventory={};bodies={};originals={};readers=set();actors={actor,SCI,LOCAL,DATA,'8539a2462579f317f682fd06612713daddde7133',closure['actual_closure_source']}
    for a in api['artifacts']:
        body=(http/f'{a["id"]}.zip').read_bytes();assert len(body)==a['size_in_bytes']and H(body)==a['digest'][7:];originals[f'original-http/{a["id"]}.zip']=body
        with zipfile.ZipFile(io.BytesIO(body))as z:
            expected=json.loads((http/f'read-{a["id"]}-v2/MEMBERS.json').read_bytes());actual={n:dict(bytes=len(z.read(n)),sha256=H(z.read(n)))for n in z.namelist()if not n.endswith('/')};assert actual==expected
        r=json.loads((http/f'read-{a["id"]}-v2/RESULT.json').read_bytes());readers.add(r['actual_reader_source'])
    actors.update(readers)
    def add(name,b):
        sha=H(b);bodies.setdefault(sha,b);inventory[name]=dict(bytes=len(b),sha256=sha,member='payload/'+sha)
    roots=[('http-local',http),('native-local',local),('local-O2-build',owned_o2)]
    for label,root in roots:
        for p in sorted(root.rglob('*')):
            if not p.is_file():continue
            if label=='http-local'and p.parent==http and p.suffix=='.zip':continue
            add(label+'/'+p.relative_to(root).as_posix(),p.read_bytes())
    for path in git('ls-tree','-r','--name-only','HEAD','tests/nomacro_energy51','app/soil_energy51','integration/nomacro-energy51','src/process/mod_partial_phase_soil51.f90','.github/workflows/nomacro-energy51.yml').decode().splitlines():add('actual-current-source/'+path,git('cat-file','blob','HEAD:'+path))
    # Original workflow was omitted by Actions' hidden-path default, not lost.
    # Preserve both exact producer byte variants only where original hashes bind them.
    canonical=git('cat-file','blob',SCI+':.github/workflows/nomacro-energy51.yml')
    for a in api['artifacts']:
        r=json.loads((http/f'read-{a["id"]}-v2/RESULT.json').read_bytes())
        for row in r['omitted_hidden_HTTP_workflow_recovered_only_from_actual_Git']:
            v=next(b for b in[canonical,canonical.replace(b'\n',b'\r\n')]if H(b)==row['sha256']);add('original-Git-workflow/'+row['sha256']+'.yml',v)
    for a in sorted(actors):add('actual-actors/'+a+'.commit',git('cat-file','commit',a))
    manifest=dict(schema='E51_ORIGINAL_HTTP_AND_ACTUAL_FRESH_READ_NATIVE_RAW_CUSTODY_V1',actual_storage_source=actor,original_scientific_actor=SCI,original_run_id=RUN,actual_independent_readers=sorted(readers),actual_source_actors=sorted(actors),original_HTTP={n:dict(bytes=len(b),sha256=H(b))for n,b in originals.items()},original_paths=inventory,local_actual_application_data=LOCAL,original_Git_workflow_storage_separate_from_HTTP=True,all_first_refusal_and_negative_roles_preserved=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    archive=output/'ENERGY51_NATIVE_RAW_V1.zip'
    with zipfile.ZipFile(archive,'w')as z:
        for n,b in originals.items():z.writestr(n,b,compress_type=zipfile.ZIP_STORED)
        for sha,b in sorted(bodies.items()):z.writestr('payload/'+sha,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        z.writestr('MANIFEST.json',ENC(manifest),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    body=archive.read_bytes();sha=H(body)
    def verify(blob):
        assert H(blob)==sha
        with zipfile.ZipFile(io.BytesIO(blob))as z:
            assert json.loads(z.read('MANIFEST.json'))==manifest
            for name in z.namelist():
                b=z.read(name)
                if name.startswith('payload/'):assert H(b)==name.split('/')[1]
            for name,row in manifest['original_HTTP'].items():
                b=z.read(name);assert len(b)==row['bytes']and H(b)==row['sha256'];aid=int(pathlib.PurePosixPath(name).stem)
                with zipfile.ZipFile(io.BytesIO(b))as original:
                    expected=json.loads((http/f'read-{aid}-v2/MEMBERS.json').read_bytes())
                    for n,v in expected.items():q=original.read(n);assert len(q)==v['bytes']and H(q)==v['sha256']
            for row in inventory.values():q=z.read(row['member']);assert len(q)==row['bytes']and H(q)==row['sha256']
    verify(body)
    for label,root in roots:
        for p in root.rglob('*'):
            if p.is_file():
                if label=='http-local'and p.parent==http and p.suffix=='.zip':assert p.read_bytes()==originals['original-http/'+p.name]
                else:assert H(p.read_bytes())==inventory[label+'/'+p.relative_to(root).as_posix()]['sha256']
    assert git('rev-parse','HEAD').decode().strip()==actor
    env={**os.environ,'GIT_INDEX_FILE':str(output/'git-index')}
    def command(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input)
    command('read-tree','--empty');parts=[]
    for i,start in enumerate(range(0,len(body),8*1024*1024),1):
        b=body[start:start+8*1024*1024];p=PATH+f'.part{i:03d}';oid=command('hash-object','-w','--stdin',input=b).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+p);parts.append(dict(path=p,bytes=len(b),sha256=H(b)))
    index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(body),sha256=sha,parts=parts);ib=ENC(index);oid=command('hash-object','-w','--stdin',input=ib).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+PATH+'.parts.json');tree=command('write-tree').decode().strip();parents=[]
    for a in sorted(actors):parents+=['-p',a]
    commit=command('commit-tree',tree,*parents,input=b'Retain four original E51 native HTTP archives and genuine independent full-energy cold evidence\n').decode().strip();actual=json.loads(git('cat-file','blob',commit+':'+PATH+'.parts.json'));assert actual==index;joined=[]
    for row in actual['parts']:
        b=git('cat-file','blob',commit+':'+row['path']);assert len(b)==row['bytes']and H(b)==row['sha256'];joined.append(b)
    verify(b''.join(joined));command('update-ref',REF,commit)
    result=dict(status='ALL_ACTUAL_GIT_PARTS_OUTER_AND_ORIGINAL_HTTP_CRC_AND_MEMBER_SHA_READ_BACK',data_commit=commit,ref=REF,index_path=PATH+'.parts.json',sha256=sha,bytes=len(body),parts=len(parts),original_HTTP_archives=4,original_paths=len(inventory),actual_storage_source=actor,original_scientific_actor=SCI,original_run_id=RUN,actual_independent_readers=sorted(readers),all_actual_original_HTTP_members_crc_sha_read_back=True,all_original_source_and_failure_roles_preserved=True,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'CUSTODY.json').write_bytes(ENC(result));(http/'NATIVE_RAW_CUSTODY_V1.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in['http','local','owned-o2','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
    a=p.parse_args();retain(a.http,a.local,a.owned_o2,a.output)
