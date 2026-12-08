"""Preserve actual native/local interface bytes and all original setup roles once."""
import argparse,hashlib,importlib.util,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
WORK=pathlib.Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600')
AUDIT=WORK/'energy27-soil-snow-contract-v1'
BASE='377eee4e0d5f20a520f8775046a74d58aa164b5a';SCI='d00302d77358a5455b49e32e70b1cabac5c85284'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    api=json.loads((AUDIT/'SCI_NATIVE_API.json').read_bytes())
    assert api['source']==SCI and api['run']==48137931250
    assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
    for a in api['artifacts']:
        b=(AUDIT/'native'/(str(a['id'])+'.zip')).read_bytes()
        assert len(b)==a['size_in_bytes'] and H(b)==a['digest'].split(':')[1]
        r=json.loads((AUDIT/'native'/('read-'+str(a['id'])+'.json')).read_bytes())
        assert r['actual_scientific_source']==SCI and r['original_HTTP_sha256']==H(b)
        assert r['status']=='INDEPENDENT_NATIVE_COUPLED_SOIL_SNOW_COMPLETE_INVENTORY_AND_RETRY_HTTP_PASS'
    members={};inventory={};duplicates={};known={}
    def add(n,b):
        inventory[n]=dict(bytes=len(b),sha256=H(b))
        if H(b) in known:
            prior=known[H(b)];assert members[prior]==b;duplicates[n]=prior
        else:members[n]=b;known[H(b)]=n
    roots=[('audit',AUDIT)]+[(n,WORK/n) for n in ('energy27-coupled-O0-v2','energy27-coupled-O0-v3','energy27-coupled-O2-v1','energy27-coupled-O0-v5')]
    for label,root in roots:
        for p in sorted(root.rglob('*')):
            if not p.is_file():continue
            assert not p.is_symlink() and '__pycache__' not in p.parts
            assert p.suffix.lower() not in ('.url',)
            add(label+'/'+p.relative_to(root).as_posix(),p.read_bytes())
    for p in sorted((ROOT/'tests/nomacro_energy27').glob('*')):
        if p.is_file():add('method/'+p.name,p.read_bytes())
    add('component/mod_soil_snow_energy27.f90',(ROOT/'src/process/mod_soil_snow_energy27.f90').read_bytes())
    add('contract/CONTRACT.md',(ROOT/'integration/nomacro-energy27/CONTRACT.md').read_bytes())
    members['ORIGINAL_FILE_INVENTORY.json']=(json.dumps(inventory,indent=2)+'\n').encode()
    members['IDENTICAL_FILE_MAP.json']=(json.dumps(duplicates,indent=2)+'\n').encode()
    manifest=dict(schema='SWAP5_ENERGY27_NATIVE_LOCAL_AND_FAILURE_RAW_V1',scientific_source=SCI,scientific_run=48137931250,
        actual_writer_source=git('rev-parse','HEAD').decode().strip(),baseline=BASE,
        roles=dict(native='Actual final five-positive/32-refusal/37-retry science; manufactured controls, not field data',
            first_native='Actual original source-selection failures before compiler execution; retain raw API/logs/HTTP',
            second_native='Actual cancelled setup before qualification; not numerical PASS',
            early_local='Actual source 8b6/92c numerical feedback; incomplete atmospheric-owner qualification, not final SCI',
            final_local='Actual aa7 local source with37 controls; not rebound to final SCI d003'),
        original_files=len(inventory),exact_internal_duplicates=len(duplicates),
        closed_E26_retained_once=dict(science='86344ab8a8e706c87ad7eb15050e04e08f62baae',native_data='74021602367e88d10f931eb6d0c9d34cdbd46e4c',admission_data='e07c4e7ebafa9602253b15f0e3c2cf1f22fc0be2'),
        old_model_periods_repeated=0,excluded_pair_actual_selections=0,
        files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())})
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    body=buffer.getvalue();assert len(body)<40*1024**2
    spec=importlib.util.spec_from_file_location('energy27_git_custody_writer',ROOT/'tests/nomacro_energy13/retain_raw.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    path='integration/nomacro-energy27/RAW/ENERGY27_RAW_V1.zip'
    stage=m.put_files(BASE,{path:body},'refs/heads/codex/nomacro-energy27-data-staging','Preserve actual energy27 source objects and all failed/cancelled native setup roles')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',BASE,'-p',SCI,
        '-m','Retain full original soil snow energy interface qualification and actual source lineage').decode().strip()
    actual=git('cat-file','blob',commit+':'+path);assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in manifest['files'].items():b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
        for n,pin in inventory.items():
            b=z.read(duplicates.get(n,n));assert len(b)==pin['bytes'] and H(b)==pin['sha256']
    git('update-ref','refs/heads/codex/nomacro-energy27-data01',commit,'0'*40)
    result=dict(data_commit=commit,path=path,sha256=H(actual),bytes=len(actual),members=len(members),original_files=len(inventory),
        scientific_source=SCI,scientific_run=48137931250,all_actual_Git_bytes_and_original_file_mappings_verified=True)
    (AUDIT/'RAW_CUSTODY_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':retain()
