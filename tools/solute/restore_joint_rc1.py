"""Recover an explicitly selected original RC evidence subtree, with SHA checks."""
import argparse,hashlib,json,zipfile
from pathlib import Path,PurePosixPath
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive-root',type=Path,required=True);p.add_argument('--prefix',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    root=a.archive_root.resolve();out=a.output.resolve()
    if out.exists()or out==root or root in out.parents or out in root.parents:raise ValueError('New external recovery directory required')
    m=json.loads((root/'MANIFEST.json').read_text());prefix=a.prefix.strip('/')+'/'
    selected={k[len(prefix):]:v for k,v in m['members'].items()if k.startswith(prefix)}
    if not selected:raise ValueError('No original members under selected prefix')
    for name in selected:
        parts=PurePosixPath(name).parts
        if not parts or any(x in ('.','..')for x in parts)or ':'in name or '\\'in name or name.startswith('/'):raise ValueError('Invalid member path')
    parts={m['objects'][row['sha256']]['part']for row in selected.values()}
    for row in m['parts']:
        if row['path']in parts:assert H((root/row['path']).read_bytes())==row['sha256']
    out.mkdir(parents=True,exist_ok=False);archives={}
    try:
        for name,row in selected.items():
            obj=m['objects'][row['sha256']];part=obj['part']
            if part not in archives:archives[part]=zipfile.ZipFile(root/part)
            body=archives[part].read(obj['member']);assert len(body)==row['bytes']and H(body)==row['sha256']
            target=out.joinpath(*PurePosixPath(name).parts);assert target.resolve().is_relative_to(out)
            target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
    finally:
        for z in archives.values():z.close()
    print('Recovered',len(selected),'original files; source/build/actor identities unchanged')

if __name__=='__main__':main()
