"""Retain exact new observations; accepted old provider bodies remain once."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];SCIENCE='f9a27900618b5a13aec250801f22122be256fc56'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work,evidence):
    old_data='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048';old_path='integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip'
    old=git('cat-file','blob',old_data+':'+old_path);assert H(old)=='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90'
    original=zipfile.ZipFile(io.BytesIO(old));assert original.testzip() is None
    old_manifest=json.loads(original.read('MANIFEST.json'))['files'];index={}
    for name,pin in old_manifest.items():index.setdefault((pin['sha256'],pin['bytes']),name)
    members={};reused={}
    for opt in ('O0','O2'):
        root=work/('energy16-'+opt+'-v1')
        for required in ('qtop-v2/RESULT.json','qtop-v2/METEO_RESULT.json'):
            assert (root/required).is_file()
        for path in root.rglob('*'):
            if not path.is_file():continue
            assert '__pycache__' not in path.parts
            name='local/'+opt+'/'+path.relative_to(root).as_posix();b=path.read_bytes();key=(H(b),len(b))
            if 'provider' in path.relative_to(root).parts and key in index:
                member=index[key];assert original.read(member)==b
                reused[name]=dict(data=old_data,archive=old_path,member=member,sha256=key[0],bytes=key[1],role='Exact accepted provider bytes; current path/context retained, no regeneration claim')
            else:members[name]=b
    root=work/'energy16-meteo-water-v1'
    for path in root.iterdir():
        if path.is_file() and not path.name.startswith('download-'):members['audit/'+path.name]=path.read_bytes()
    for path in (ROOT/'tests/nomacro_energy16').iterdir():
        if path.suffix in ('.py','.f90'):members['method/'+path.name]=path.read_bytes()
    metadata=json.loads(members['audit/SCI_HTTP_METADATA_FINAL.json'])['artifacts'];assert len(metadata)==4
    for item in metadata:
        b=members['audit/'+str(item['id'])+'.zip'];assert H(b)==item['digest'].removeprefix('sha256:')
        assert item['workflow_run']['head_sha']==SCIENCE and item['workflow_run']['id']==47962712952
    manifest=dict(schema='SWAP5_ENERGY16_ORIGINAL_RAW_V1',original_source=SCIENCE,scientific_run=47962712952,
      scientific_workflow_conclusion='success',original_q1_refusals_source_and_bytes_retained=True,
      mass_and_energy_limits_unchanged=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
      exact_recovered_provider_members_retained_once=reused,
      files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())})
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    raw=out.getvalue();assert len(raw)<95*1024**2
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        for n,b in members.items():assert z.read(n)==b
    custody=dict(schema='SWAP5_ENERGY16_RAW_CUSTODY_V1',sha256=H(raw),bytes=len(raw),members=len(members),
      original_source=SCIENCE,scientific_run=47962712952,scientific_workflow_conclusion='success',
      reused_provider_members=len(reused),old_provider_data=old_data,
      original_q1_native_refusal_role_preserved=True,mass_and_energy_limits_unchanged=True,
      whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    spec=importlib.util.spec_from_file_location('energy16_raw_writer',ROOT/'tests/nomacro_energy13/retain_raw.py')
    writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
    prefix='integration/nomacro-energy16/'
    stage=writer.put_files(SCIENCE,{prefix+'RAW/ENERGY16_RAW_V1.zip':raw,prefix+'RAW_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},
      'refs/heads/codex/nomacro-energy16-raw-staging','Stage original actual meteo water and complete bare soil energy observations')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',SCIENCE,
      '-p','7ee8b0a8be6d58f5b2a469cb7325d823eda872b8','-m','Retain actual original meteo water full energy HTTPs native state and original rejected interface mapping').decode().strip()
    actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY16_RAW_V1.zip');assert actual==raw
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        for n,pin in manifest['files'].items():assert H(z.read(n))==pin['sha256']
    git('update-ref','refs/heads/codex/nomacro-energy16-data01',commit,'0'*40)
    evidence.mkdir(parents=True,exist_ok=True);(evidence/'ENERGY16_RAW_V1.zip').write_bytes(raw)
    result=dict(data_commit=commit,**custody);(evidence/'ENERGY16_RAW_CUSTODY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();retain(a.work.resolve(),a.evidence.resolve())
