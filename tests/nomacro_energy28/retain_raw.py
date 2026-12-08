"""One exact central copy of final native bytes and all original attempt roles."""
import argparse,hashlib,importlib.util,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy16.build import provider_archive
from tests.nomacro_energy13.retain_raw import put_files
BASE='a1b92baadcd1df91963de3ce7c1afd7aa0061ab0';SCI='771dc381e723cc31e624d9874d841bfbadefff68'
PREFIX='integration/nomacro-energy28/RAW/'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def encode(value):return (json.dumps(value,indent=2)+'\n').encode()
def packed(members,extra):
    manifest=dict(**extra,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())})
    all_files=dict(members,**{'MANIFEST.json':encode(manifest)})
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(all_files.items()):z.writestr(n,b)
    body=out.getvalue();z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
    for n,b in all_files.items():assert z.read(n)==b
    return body,manifest
def retain(audit,build_root,recovered,output):
    assert not git('status','--porcelain=v1','--untracked-files=all');output.mkdir(exist_ok=False)
    writer=git('rev-parse','HEAD').decode().strip()
    api=json.loads((audit/'native-complete-day-v1/API.json').read_bytes())
    assert api['source']==SCI and api['run']==48163233231
    assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
    current={'API.json':encode(api)};contexts=set()
    for item in api['artifacts']:
        ident=str(item['id']);b=(audit/'native-complete-day-v1'/(ident+'.zip')).read_bytes()
        assert len(b)==item['size_in_bytes'] and H(b)==item['digest'].split(':')[1]
        current['native/'+ident+'.zip']=b
        folder=audit/('read-native-'+ident+'-v1');r=json.loads((folder/'READ_HTTP_RESULT.json').read_bytes())
        assert r['status']=='INDEPENDENT_ORIGINAL_HTTP_APPLICATION_ENERGY_NATIVE_REFUSAL_AND_CLEAN_RETRY_PASS'
        assert r['actual_scientific_source']==SCI and r['original_HTTP_sha256']==H(b)
        contexts.add((r['compiler_host'],r['optimization']))
        for p in folder.glob('*.json'):current['read/'+ident+'/'+p.name]=p.read_bytes()
    assert contexts=={(host,opt) for host in ('Windows','Ubuntu') for opt in ('O0','O2')}
    for p in sorted((ROOT/'tests/nomacro_energy28').glob('*.py')):current['method/'+p.name]=p.read_bytes()
    current['application/runtime.f90']=(ROOT/'app/soil_energy28/runtime.f90').read_bytes()
    current['contract/CONTRACT.md']=(ROOT/'integration/nomacro-energy28/CONTRACT.md').read_bytes()
    current_body,current_manifest=packed(current,dict(schema='SWAP5_ENERGY28_FINAL_NATIVE_ORIGINAL_RAW_V1',
      scientific_source=SCI,scientific_run=48163233231,actual_writer_source=writer,baseline=BASE,
      scope='Bounded positive-ice warm bare G0 daily Snow/E08 soil plus explicit retained TIME-EVENT-CLOSURE-01',
      historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,old_model_periods_repeated=0,excluded_pair_actual_selections=0))
    print('Packed current actual four-native science',len(current_body),flush=True)
    payload={};inventory={};nested={};containers=[];direct={}
    for n,b in current.items():direct.setdefault(H(b),[]).append((b,n))
    for p in sorted(audit.glob('native-*/*.zip')):
        b=p.read_bytes();sha=H(b);label='CURRENT' if p.parent.name=='native-complete-day-v1' else 'HISTORY'
        container='native/'+p.name if label=='CURRENT' else 'payload/'+sha
        if label=='HISTORY':payload[container]=b
        z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;containers.append(z)
        for n in z.namelist():
            if n.endswith('/'):continue
            data=z.read(n);nested.setdefault(H(data),[]).append((z,n,dict(kind='nested',archive=label,container=container,member=n)))
    # Actual old Git bytes, not a claim that the imported provider can be rebuilt.
    old,old_manifest,prefix,parent,provenance=provider_archive('O0',False);external={}
    for n in old.namelist():
        if n.startswith(('local/O0/process/provider/','local/O0/process/parent/')) and not n.endswith('/'):
            b=old.read(n);external.setdefault(H(b),[]).append((old,n,dict(kind='existing_git_archive',
              data=provenance['data'],path=provenance['raw_path'],archive_sha256=provenance['raw_sha256'],member=n)))
    def add(name,b):
        sha=H(b);storage=None
        for original,n in direct.get(sha,[]):
            if original==b:storage=dict(kind='current_member',member=n);break
        if storage is None:
            for z,n,descriptor in nested.get(sha,[])+external.get(sha,[]):
                if z.read(n)==b:storage=descriptor;break
        if storage is None:
            n='payload/'+sha
            if n in payload:assert payload[n]==b
            else:payload[n]=b
            storage=dict(kind='payload',member=n)
        inventory[name]=dict(bytes=len(b),sha256=sha,storage=storage)
    for label,folder in [('audit',audit),('local-build',build_root),('retained-local-provider',recovered)]:
        for p in sorted(folder.rglob('*')):
            if not p.is_file():continue
            assert not p.is_symlink() and '__pycache__' not in p.parts
            assert p.suffix.lower()!='.url'
            add(label+'/'+p.relative_to(folder).as_posix(),p.read_bytes())
        print('Inventoried exact original files',label,len(inventory),flush=True)
    payload['ORIGINAL_FILE_INVENTORY.json']=encode(inventory)
    payload['RECOVERY.json']=encode(dict(storage_only_deduplication=True,
      no_source_identity_or_scientific_role_changed=True,current_archive='ENERGY28_CURRENT_RAW_V1.zip.parts.json',
      instructions='Resolve payload directly; nested through original HTTP container in CURRENT/HISTORY; existing_git_archive through exact retained data/path/member. Verify bytes/SHA256 for every original path.',
      roles=json.loads((audit/'EARLY_ATTEMPTS.json').read_bytes())))
    history_body,history_manifest=packed(payload,dict(schema='SWAP5_ENERGY28_LOCAL_AND_HISTORICAL_ORIGINAL_RAW_V1',
      baseline=BASE,final_scientific_source=SCI,actual_writer_source=writer,original_files=len(inventory),
      roles='All source/compiler failures, original three earlier native attempts, source-specific Windows successes and incomplete Ubuntu trajectories remain in their original roles. Only final run48163233231 qualifies the declared current composition.',
      scientific_role_relabelled=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0))
    print('Packed all local/history roles once',len(history_body),flush=True)
    files={};indices={}
    for label,body in [('CURRENT',current_body),('HISTORY',history_body)]:
        stem='ENERGY28_'+label+'_RAW_V1.zip';parts=[]
        for i,start in enumerate(range(0,len(body),8*1024**2),1):
            b=body[start:start+8*1024**2];path=PREFIX+stem+'.part'+str(i).zfill(3)
            files[path]=b;parts.append(dict(path=path,bytes=len(b),sha256=H(b)))
        index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(body),sha256=H(body),parts=parts)
        path=PREFIX+stem+'.parts.json';files[path]=encode(index);indices[label]=dict(path=path,**index)
    stage=put_files(BASE,files,'refs/heads/codex/nomacro-energy28-data-staging','Preserve exact current native and all historical energy28 attempt bytes once')
    tree=git('rev-parse',stage+'^{tree}').decode().strip()
    commit=git('commit-tree',tree,'-p',BASE,'-p',SCI,'-p',writer,'-m','Retain actual energy28 native and local history with original source and failure identities').decode().strip()
    actual_archives={}
    for label,index in indices.items():
        pieces=[]
        for part in index['parts']:
            b=git('cat-file','blob',commit+':'+part['path']);assert len(b)==part['bytes'] and H(b)==part['sha256'];pieces.append(b)
        b=b''.join(pieces);assert len(b)==index['bytes'] and H(b)==index['sha256']
        z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;actual_archives[label]=z
        manifest=json.loads(z.read('MANIFEST.json'))
        for n,p in manifest['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
        print('Read actual Git archive and all members',label,flush=True)
    cache={}
    for name,p in inventory.items():
        s=p['storage']
        if s['kind']=='payload':b=actual_archives['HISTORY'].read(s['member'])
        elif s['kind']=='current_member':b=actual_archives['CURRENT'].read(s['member'])
        elif s['kind']=='existing_git_archive':b=old.read(s['member'])
        else:
            key=(s['archive'],s['container'])
            if key not in cache:cache[key]=zipfile.ZipFile(io.BytesIO(actual_archives[s['archive']].read(s['container'])))
            b=cache[key].read(s['member'])
        assert len(b)==p['bytes'] and H(b)==p['sha256'],name
    ref='refs/heads/codex/nomacro-energy28-data01'
    git('update-ref',ref,commit,'0'*40)
    result=dict(data_commit=commit,ref=ref,current=indices['CURRENT'],history=indices['HISTORY'],
      original_files=len(inventory),current_members=len(current_manifest['files']),history_members=len(history_manifest['files']),
      all_actual_Git_bytes_members_and_original_file_recovery_verified=True,scientific_source=SCI,scientific_run=48163233231,
      whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
    (output/'RAW_CUSTODY_RESULT.json').write_bytes(encode(result));(audit/'RAW_CUSTODY_RESULT.json').write_bytes(encode(result))
    print(json.dumps(result),flush=True);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--build-root',type=pathlib.Path,required=True);p.add_argument('--recovered',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    a=p.parse_args();retain(a.audit.resolve(),a.build_root.resolve(),a.recovered.resolve(),a.output.resolve())
