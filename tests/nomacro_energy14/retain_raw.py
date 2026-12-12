"""Exact local/HTTP thermal evidence; reuse old object bodies once centrally."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,input=input)
def retain(work,evidence):
    # Reuse the already admitted index-free tree writer, unchanged.
    spec=importlib.util.spec_from_file_location('energy14_git_retainer',ROOT/'tests/nomacro_energy13/retain_raw.py')
    writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
    old_data='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048'
    old_path='integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip'
    old=git('cat-file','blob',old_data+':'+old_path)
    assert H(old)=='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90'
    oldzip=zipfile.ZipFile(io.BytesIO(old));assert oldzip.testzip() is None
    members={};reused={}
    for opt in ('O0','O2'):
        root=work/('energy14-'+opt+'-v1')
        report=json.loads((root/'RESULT.json').read_text());assert len(report['successful_parent_boundaries'])==10
        assert len(report['actual_refusals'])==7 and len(report['disabled_original_B1_boundaries'])==8
        build=json.loads((root/'BUILD.json').read_text())
        for path in root.rglob('*'):
            if not path.is_file():continue
            relative=path.relative_to(root).as_posix();name='local/'+opt+'/'+relative;b=path.read_bytes()
            if relative.startswith('provider/'):
                original='local/'+opt+'/process/provider/build/'+relative.removeprefix('provider/')
                assert b==oldzip.read(original)
                assert H(b)==build['recovered_objects_modules_libraries'][relative.removeprefix('provider/')]
                reused[name]=dict(data=old_data,archive=old_path,member=original,bytes=len(b),sha256=H(b))
            else:members[name]=b
    audit=work/'energy14-thermal-rollback-v1'
    for path in audit.iterdir():
        if path.is_file() and not path.name.startswith('download-'):members['audit/'+path.name]=path.read_bytes()
    for path in (ROOT/'tests/nomacro_energy14').iterdir():
        if path.suffix in ('.py','.f90'):members['method/'+path.name]=path.read_bytes()
    manifest=dict(schema='SWAP5_ENERGY14_ORIGINAL_RAW_V1',original_source='bef16c44d492e815bb5de30e93453f67d72b543f',
      scientific_run=47937492454,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},
      exact_recovered_dependencies_retained_once=reused,old_periods_repeated=0)
    members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,b in sorted(members.items()):z.writestr(name,b)
    raw=buffer.getvalue();assert len(raw)<95*1024**2
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        for name,b in members.items():assert z.read(name)==b
    custody=dict(schema='SWAP5_ENERGY14_RAW_CUSTODY_V1',sha256=H(raw),bytes=len(raw),members=len(members),
      original_source=manifest['original_source'],scientific_run=47937492454,
      exact_old_dependency_members_reused=len(reused),old_dependency_data=old_data,
      old_remote_provider_data='f8fbe82c8df0cee9f5de513f69e6e169a108428a',whole_SWAP_energy_qualified=False,
      universal_private_inner_rollback_qualified=False,whole_scientific_equivalence='NOT_QUALIFIED')
    prefix='integration/nomacro-energy14/'
    parent=git('rev-parse','HEAD').decode().strip()
    stage=writer.put_files(parent,{prefix+'RAW/ENERGY14_RAW_V1.zip':raw,prefix+'RAW_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},
      'refs/heads/codex/nomacro-energy14-raw-staging','Stage actual original thermal internal rollback raw evidence')
    commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',old_data,
      '-p','f8fbe82c8df0cee9f5de513f69e6e169a108428a','-m','Retain exact thermal rollback original local failures HTTPs and retained provider dependencies').decode().strip()
    actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY14_RAW_V1.zip');assert actual==raw
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for name,pin in manifest['files'].items():
            b=z.read(name);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
    git('update-ref','refs/heads/codex/nomacro-energy14-data01',commit,'0'*40)
    evidence.mkdir(parents=True,exist_ok=True);(evidence/'ENERGY14_RAW_V1.zip').write_bytes(raw)
    result=dict(data_commit=commit,**custody);(evidence/'ENERGY14_RAW_CUSTODY.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True)
    a=p.parse_args();retain(a.work,a.evidence)
