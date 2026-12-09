"""Preserve actual RC evidence once by content hash, with bounded Git-sized parts.

No scientific run, cleanup, source mutation or regeneration is performed.
"""
import argparse,hashlib,json,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--task-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    selected=['consolidation-O0','consolidation-O2','consolidation-work/ci-first','consolidation-work/ci-current','consolidation-work/ci-example','consolidation-work/ci-suffix','consolidation-work/excluded-Andelst-water-view','consolidation-work/independent-tillage']
    paths=[]
    for label in selected:
        root=a.task_root/label;assert root.is_dir(),root
        paths.extend(p for p in root.rglob('*')if p.is_file())
    paths.extend(p for p in (a.task_root/'consolidation-work').iterdir()if p.is_file())
    members={};objects={};parts=[];part=None;size=0;number=0
    def close():
        if part is not None:
            part.close();path=a.output/f'raw-{number:03d}.zip'
            with zipfile.ZipFile(path) as z:
                assert z.testzip()is None
                for name in z.namelist():assert H(z.read(name))==name.split('/')[-1]
            parts.append(dict(path=path.name,sha256=H(path.read_bytes()),bytes=path.stat().st_size))
    try:
        for path in sorted(paths):
            assert not path.is_symlink();body=path.read_bytes();digest=H(body);name=path.relative_to(a.task_root).as_posix();members[name]=dict(sha256=digest,bytes=len(body))
            if digest in objects:continue
            if part is None or size+len(body)>48*2**20:
                close();number+=1;size=0;part=zipfile.ZipFile(a.output/f'raw-{number:03d}.zip','x',compression=zipfile.ZIP_DEFLATED)
            object_name='sha256/'+digest;part.writestr(object_name,body);size+=len(body);objects[digest]=dict(part=f'raw-{number:03d}.zip',member=object_name,bytes=len(body))
        close();part=None
    finally:
        if part is not None:part.close()
    manifest=dict(format='SWAP5_RC1_CONTENT_ADDRESSED_RAW_V1',source_task_root=str(a.task_root),selected_roots=selected,members=members,objects=objects,parts=parts,raw_files=len(members),unique_objects=len(objects),all_original_bytes_read_back=True,original_HTTP_ZIPs_preserved_without_recompression=True,excluded_reproducible_copies={'source-v1':'CI_SOURCE.zip, each manifest hash verified by independent artifact reader','source-v2':'FIXED_EXAMPLE_SOURCE.zip, each manifest hash verified by independent artifact reader','docs-site':'generated strict MkDocs output; original stdout/stderr retained'},recovery='For each members[path], read objects[sha256] from the named part/member, verify SHA256, then write exactly those bytes. Original absolute BUILD/source/actor records remain unchanged; relocating files does not authenticate a new executable context.')
    (a.output/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({k:manifest[k]for k in ('raw_files','unique_objects','all_original_bytes_read_back')}));print('parts',len(parts),'bytes',sum(p['bytes']for p in parts))

if __name__=='__main__':main()
