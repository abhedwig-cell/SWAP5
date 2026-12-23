"""Stream exact original E17 evidence into verified Git ZIP byte parts.

Logical path/hash/role manifest restores aliases byte for byte. Original HTTPs
remain original archives. Download helpers with temporary credentials excluded.
No source/index checkout, deletion, model execution or qualification promotion.
"""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PREFIX='integration/nomacro-energy17/'
DATA='1d0fbd051c98edc3dcac118ddc3655b250039b7a'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,input=input)
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024**2),b''):h.update(b)
    return h.hexdigest()

def retain(work):
    source=git('rev-parse','HEAD').decode().strip();prior={};previous=[]
    for data,path,sha in [
      (DATA,PREFIX+'RAW/ENERGY17_LOCAL_CHECKPOINT01.zip','3b4770ee420cfc91dc64433b447b5a5813db2a8b3304cd84190d2b71ca4e0f09'),
      (DATA,PREFIX+'RAW/ENERGY17_PORTABILITY_RECOVERY01.zip','765244ec0e450c10bb20f48f56549ce805b105c01137ad9555bb9dfa7c8a5083'),
      ('d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048','integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip','23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90')]:
        raw=git('cat-file','blob',data+':'+path);assert H(raw)==sha
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            for name in z.namelist():
                if not name.endswith('/'):
                    b=z.read(name);prior.setdefault((len(b),H(b)),dict(data=data,archive=path,archive_sha256=sha,member=name))
        previous.append(dict(data=data,archive=path,sha256=sha))
    logical={};unique={};excluded=[]
    for dirname,prefix in [('energy17-O0-v1','local/O0'),('energy17-O2-v1','local/O2'),('energy17-pond-contract-v1','audit')]:
        root=work/dirname
        for path in sorted(root.rglob('*')):
            if not path.is_file():continue
            relative=path.relative_to(root).as_posix();name=prefix+'/'+relative
            if path.name.startswith('download-'):
                excluded.append(name);continue
            assert '__pycache__' not in path.parts
            size=path.stat().st_size;sha=digest(path);key=(size,sha);pin=dict(bytes=size,sha256=sha)
            if key in prior:pin['retained_original']=prior[key]
            else:
                pin['member']='payload/'+sha;unique.setdefault(sha,path)
            logical[name]=pin
    for path in sorted((ROOT/'tests/nomacro_energy17').iterdir()):
        if path.is_file():
            sha=digest(path);logical['method/'+path.name]=dict(bytes=path.stat().st_size,sha256=sha,member='payload/'+sha);unique.setdefault(sha,path)
    for aid in (16130449468,16131701520,16130878613,16132180977,16132808361,16133791361):
        q=json.loads((work/'energy17-pond-contract-v1'/f'READ_HTTP_{aid}.json').read_bytes());assert q['status']=='INDEPENDENT_ORIGINAL_HTTP_READBACK_PASS'
    manifest=dict(schema='SWAP5_ENERGY17_EXACT_RAW_V1',actual_retention_source=source,files=logical,prior_archives_fully_read=previous,excluded_temporary_credential_helpers=excluded,
      roles='All original local positive, negative, compiler failures, CRC timeouts, numerical water counterexample, original failed Ubuntu HTTPs and successful Windows/Ubuntu HTTPs retain original actors and roles. Logical path aliases restore exact original bytes, never regeneration.',
      compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    out=work/'evidence/ENERGY17_RAW_V1.zip';out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for sha,path in sorted(unique.items()):
            assert digest(path)==sha
            z.write(path,'payload/'+sha,compress_type=zipfile.ZIP_STORED if path.suffix=='.zip' else zipfile.ZIP_DEFLATED)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for sha in unique:
            with z.open('payload/'+sha) as f:
                h=hashlib.sha256()
                for b in iter(lambda:f.read(1024**2),b''):h.update(b)
                assert h.hexdigest()==sha
    spec=importlib.util.spec_from_file_location('pond17_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
    files={};parts=[]
    with out.open('rb') as f:
        for i,b in enumerate(iter(lambda:f.read(60*1024**2),b''),1):
            name=PREFIX+f'RAW/ENERGY17_RAW_V1.zip.part{i:02d}';files[name]=b;parts.append(dict(path=name,bytes=len(b),sha256=H(b)))
    custody=dict(schema='SWAP5_ENERGY17_BYTE_PART_CUSTODY_V1',sha256=digest(out),bytes=out.stat().st_size,parts=parts,logical_paths=len(logical),unique_payload_members=len(unique),prior_archive_aliases=sum('retained_original' in p for p in logical.values()),retention_source=source,original_scientific_sources=['d4ec67033fae4d890c4c84071e82d4e01208dd44','bac40f67f1f72abd9d478e37a68204c80b774694'],manifest_sha256=H((json.dumps(manifest,indent=2)+'\n').encode()),whole_SWAP_energy_qualified=False,canonical_admitted=False)
    files[PREFIX+'RAW_CUSTODY.json']=(json.dumps(custody,indent=2)+'\n').encode()
    stage=writer.put_files(DATA,files,'refs/heads/codex/nomacro-energy17-raw-staging','Retain exact finite pond raw evidence and failed roles in Git byte parts')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',DATA,'-p',source,'-m','Preserve original pond energy observations with exact recoverable identity aliases').decode().strip()
    # put_files already read every Git blob back. Independently hash actual
    # retained bytes in byte order again rather than trusting source paths.
    h=hashlib.sha256()
    for pin in parts:
        b=git('cat-file','blob',commit+':'+pin['path']);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];h.update(b)
    assert h.hexdigest()==custody['sha256']
    git('update-ref','refs/heads/codex/nomacro-energy17-data01',commit,DATA)
    result=dict(data_commit=commit,**custody);(work/'energy17-pond-contract-v1/RAW_RETENTION_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
