"""Preserve actual local source/negative/ABI evidence before portable admission."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
    witness=json.loads((work/'energy18-original-phase-contract-v1/LOCAL_WITNESS.json').read_bytes());assert witness['status']=='CURRENT_FULL_RESULT_DRIVER_AND_UNCHANGED_ACTUAL_ORIGINAL_ABI_PROOF_LOCAL_O0_O2_PASS'
    members={}
    for dirname,prefix in [('energy18-O0-v2','local/O0'),('energy18-O2-v1','local/O2'),('energy18-original-phase-contract-v1','audit')]:
        for path in (work/dirname).rglob('*'):
            if path.is_file() and not path.name.startswith('download-'):
                assert '__pycache__' not in path.parts
                members[prefix+'/'+path.relative_to(work/dirname).as_posix()]=path.read_bytes()
    for p in (ROOT/'tests/nomacro_energy18').iterdir():
        if p.is_file():members['method/'+p.name]=p.read_bytes()
    source=git('rev-parse','HEAD').decode().strip()
    manifest=dict(schema='SWAP5_ENERGY18_ORIGINAL_LOCAL_CHECKPOINT01',retention_source=source,actual_production='788e06493fe0acc8c19edfa510d8ee6ab3dfdb52',actual_full_result_driver='0ba728a3a40c1964bc2814fb4b3d2d819ef6e802',actual_original_ABI_reader='14a19f5cc7c3d9c1767751f616f75f652086ed88',role='Actual local component/original/ABI evidence only, including initial fatal-dependency link failure and corrected registry identity; portable and admission pending, no whole application/equilibrium promotion',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},scientific_qualified=False,canonical_admitted=False,whole_snow_application_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,b in sorted(members.items()):z.writestr(name,b)
    body=out.getvalue();assert len(body)<20*1024**2
    custody=dict(schema='SWAP5_ENERGY18_LOCAL_CHECKPOINT_CUSTODY01',sha256=H(body),bytes=len(body),members=len(members),retention_source=source,actual_production=manifest['actual_production'],portable_qualification_pending=True,whole_SWAP_energy_qualified=False)
    spec=importlib.util.spec_from_file_location('snow18_data_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
    prefix='integration/nomacro-energy18/';parent='78a2373978a2a0a7232ba965d77626a2aaf5aded'
    stage=writer.put_files(source,{prefix+'RAW/ENERGY18_LOCAL_CHECKPOINT01.zip':body,prefix+'LOCAL_CHECKPOINT_CUSTODY01.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy18-local-staging','Stage actual original local snow phase and ABI observations')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',source,'-p',parent,'-m','Retain actual local snow phase caloric original ABI evidence and negative roles').decode().strip()
    actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY18_LOCAL_CHECKPOINT01.zip');assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in manifest['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
    git('update-ref','refs/heads/codex/nomacro-energy18-data01',commit,'0'*40)
    result=dict(data_commit=commit,**custody);(work/'energy18-original-phase-contract-v1/LOCAL_CHECKPOINT_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
