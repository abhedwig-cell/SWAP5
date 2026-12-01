"""Preserve native soil-geometry controls separately from the prior archive."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_geometry import RAW,RES
from run_science03 import RECORD,sha


def run():
    prior=json.loads((RECORD/'SCIENCE03_GEOMETRY_PRESERVATION.json').read_text())
    assert sha(RECORD/prior['archive'])==prior['sha256']
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();h=hashlib.sha256(data).hexdigest();member='blobs/'+h
        blobs[member]=data;files.append(dict(path=label,member=member,sha256=h,bytes=len(data)))
    for opt in ('O0','O2'):
        add('raw/shrink-'+opt+'.json',RAW/('shrink-'+opt+'.json'))
        folder=Path(RES[opt]['path'])/'worker-science03-shrink'
        for path in sorted(folder.rglob('*')):
            if path.is_file():add('build/'+opt+'/'+path.relative_to(folder).as_posix(),path)
    for name in ('science03_shrink_probe.f90','run_science03_shrink.py','seal_science03_shrink.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/SCIENCE03_SHRINK_QUALIFICATION.json',RECORD/'SCIENCE03_SHRINK_QUALIFICATION.json')
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=files,required_prior_archive=prior,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=RECORD,text=True).strip())
    archive=RECORD/'SCIENCE03_SHRINK_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member']);assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,
                 logical_files=len(files),blobs=len(blobs),all_members_read_and_hash_verified=True,
                 required_prior_archive=prior['archive'])
    (RECORD/'SCIENCE03_SHRINK_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':run()
