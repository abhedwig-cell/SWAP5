"""Retain exact original CI archives and current Windows scientific byte custody."""
from pathlib import Path
import argparse,hashlib,json,shutil,zipfile
SHA=lambda b:hashlib.sha256(b).hexdigest()


def archive(target,items,role):
    assert not target.exists();members={}
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,path in sorted(items):
            assert name not in members
            data=path.read_bytes();members[name]=dict(bytes=len(data),sha256=SHA(data));z.writestr(name,data)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None and sorted(z.namelist())==sorted(members)
        for name,item in members.items():
            b=z.read(name);assert SHA(b)==item['sha256'] and len(b)==item['bytes']
    result=dict(archive=target.name,bytes=target.stat().st_size,sha256=SHA(target.read_bytes()),members=members,
        member_count=len(members),role=role,all_actual_bytes_reread=True,old_producer_source_and_BUILD_never_rebound=True)
    target.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(exist_ok=True);summary={}
    ci=a.evidence/'root-concentration28-ci-v1'
    for opt in ['O0','O2']:
        source=ci/f'ROOT28_UBUNTU_{opt}_ORIGINAL.zip';metadata=json.loads((ci/f'ROOT28_UBUNTU_{opt}_ORIGINAL.index.json').read_text())
        target=a.output/f'ROOT_CONCENTRATION28_UBUNTU_{opt}_ORIGINAL_RAW_V1.zip';assert not target.exists()
        data=source.read_bytes();assert SHA(data)==metadata['sha256'];target.write_bytes(data);assert target.read_bytes()==data
        record=dict(archive=target.name,bytes=len(data),sha256=SHA(data),members=metadata['all_members'],
            member_count=len(metadata['all_members']),actual_run=metadata['actual_run'],actual_source=metadata['actual_source'],
            artifact_id=metadata['artifact_id'],role='ACTUAL_ORIGINAL_UBUNTU_SUCCESS_ARTIFACT_NOT_REPACKED',source_path=str(source),all_actual_bytes_reread=True)
        target.with_suffix('.json').write_text(json.dumps(record,indent=2)+'\n');summary[opt]=dict(archive=target.name,sha256=record['sha256'],bytes=len(data))
    local=a.evidence/'root-concentration28-local-v1';source=a.evidence/'root-concentration28-source-v1'
    items=[('Windows/local/'+p.relative_to(local).as_posix(),p) for p in local.rglob('*') if p.is_file()]
    items += [('Windows/source/'+p.relative_to(source).as_posix(),p) for p in source.rglob('*') if p.is_file()]
    for opt in ['O0','O2']:
        build=Path(json.loads((local/(opt+'-allocation.json')).read_text())['path'])
        items += [('Windows/compiled/'+opt+'/'+p.relative_to(build).as_posix(),p) for p in build.rglob('*') if p.is_file()]
    windows=archive(a.output/'ROOT_CONCENTRATION28_WINDOWS_CURRENT_AND_SOURCE_RAW_V1.zip',items,
        'ACTUAL_WINDOWS_SOURCE_COMPILERS_32DAY_COLD_PUBLIC_NATIVE_AND_UNCHANGED_FULL_REFERENCE_PROGRAM_CLOSURE')
    excluded={f'ROOT28_UBUNTU_{o}_ORIGINAL.zip' for o in ['O0','O2']}
    excluded|={f'ROOT28_UBUNTU_{o}_ORIGINAL.index.json' for o in ['O0','O2']}
    items=[('CI/'+p.relative_to(ci).as_posix(),p) for p in ci.rglob('*') if p.is_file() and p.name not in excluded]
    recon=a.evidence/'continuous-closure05-reconcile-v1'
    items += [('Reconciliation/'+p.relative_to(recon).as_posix(),p) for p in recon.rglob('*') if p.is_file()]
    custody=archive(a.output/'ROOT_CONCENTRATION28_ORIGINAL_CI_CUSTODY_AND_FAILURES_RAW_V1.zip',items,
        'ORIGINAL_API_JOB_LOGS_FAILED_PREFLIGHT_ARTIFACTS_INITIAL_FAILED_READER_AND_CURRENT_INDEPENDENT_SCIENCE')
    for key,value in [('Windows',windows),('custody',custody)]:summary[key]={k:value[k] for k in ['archive','bytes','sha256','member_count']}
    (a.output/'ROOT_CONCENTRATION28_RAW_CUSTODY_V1.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
