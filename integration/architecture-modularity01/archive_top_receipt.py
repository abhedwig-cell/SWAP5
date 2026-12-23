"""Retain actual top-tangent followups without copying the retained solver closure."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

R=Path(__file__).resolve().parents[2]
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,required=True)
    p.add_argument('--base-receipt',type=Path,required=True)
    p.add_argument('--name',required=True)
    a=p.parse_args();build=a.build.resolve()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
    receipt=a.base_receipt.resolve();rel=receipt.relative_to(R).as_posix()
    retained=subprocess.check_output(['git','show',head+':'+rel],cwd=R)
    assert retained==receipt.read_bytes() or retained==receipt.read_bytes().replace(b'\r\n',b'\n')
    base=json.loads(retained);assert base['all_member_CRC_and_SHA256_readbacks']
    base_zip=receipt.with_suffix('.zip');assert H(base_zip.read_bytes())==base['sha256']
    assert subprocess.check_output(['git','show',head+':'+base_zip.relative_to(R).as_posix()],cwd=R)==base_zip.read_bytes()
    out=P/(a.name+'.zip');assert not out.exists()
    members={};roles={};sources=[]
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
        def add(name,body):
            if name in members:
                assert members[name]==H(body);return
            members[name]=H(body);z.writestr(name,body)
        for folder in sorted(build.glob('fixture-receipt_top*')):
            for path in sorted(folder.rglob('*')):
                if path.is_file():add('raw/'+path.relative_to(build).as_posix(),path.read_bytes())
        for report in sorted(build.glob('ADDITIONAL_receipt_top*.json')):
            q=json.loads(report.read_text());add('raw/'+report.name,report.read_bytes())
            roles[report.name]=dict(link_returncode=q['link']['returncode'],native_returncode=q['run']['returncode'],
                source_head=q['source_head'],new_fresh_model_run=True)
            label=report.stem.removeprefix('ADDITIONAL_')
            for suffix in ('.rsp','.exe',''):
                file=build/(label+suffix)
                if file.is_file():add('raw/'+file.name,file.read_bytes())
            for path in (q['driver'],'integration/architecture-modularity01/run_linked_probe.py'):
                body=subprocess.check_output(['git','show',q['source_head']+':'+path],cwd=R)
                if path==q['driver']:assert H(body)==q['driver_source_sha256']
                name='exact-source/'+q['source_head']+'/'+path;add(name,body)
                sources.append(dict(member=name,ref=q['source_head'],path=path,sha256=H(body)))
        assert any(row['native_returncode']==0 for row in roles.values())
        manifest=dict(members=members,roles=roles,source_views=sources,
            retained_complete_solver_context=dict(ref=head,receipt=rel,receipt_sha256=H(retained),archive=base_zip.name,archive_sha256=base['sha256']),
            baseline_failures_relabelled=False)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        assert all(H(z.read(n))==v for n,v in members.items())
    result=dict(archive=out.name,bytes=out.stat().st_size,sha256=H(out.read_bytes()),
        all_member_CRC_and_SHA256_readbacks=True,roles=roles,complete_solver_context=manifest['retained_complete_solver_context'],
        old_closure_bytes_duplicated=0,new_field_equivalence_claim=False)
    out.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(out.name,result['bytes'],result['sha256'])


if __name__=='__main__':
    main()
