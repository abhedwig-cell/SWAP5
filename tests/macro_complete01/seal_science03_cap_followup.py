"""Preserve only new cap-composition evidence, referring to the prior soil DLL archive."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_coupled_path import ROOT, OUT, RAW


def run():
    entries=[];blobs={}
    def add(label,data):
        sha=hashlib.sha256(data).hexdigest();member='blobs/'+sha
        blobs[member]=data;entries.append(dict(path=label,member=member,sha256=sha,bytes=len(data)))
    for path in sorted(RAW.iterdir()):
        if path.is_file() and (path.name.startswith(('cap-partition-','soil-cap1000.0-','soil-path-cap1000.0-'))):
            add('raw/'+path.name,path.read_bytes())
    resources=json.loads((OUT/'RESOURCE_PATHS.json').read_text())
    for opt in ('O0','O2'):
        folder=Path(resources[opt]['path'])/'worker-science03-cap-partition'
        for path in sorted(folder.rglob('*')):
            if path.is_file():add(opt+'/'+path.relative_to(folder).as_posix(),path.read_bytes())
    for name in ('science03_cap_partition.f90','run_science03_cap_partition.py',
                 'run_science03_soil_path.py','science03_absorption_fixture.f90',
                 'science03_coupled_path.py','science03_original_soil.py','seal_science03_cap_followup.py'):
        add('source/'+name,(ROOT/'tests/macro_complete01'/name).read_bytes())
    for name in ('SCIENCE03_CAP_PARTITION_QUALIFICATION.json','SCIENCE03_CAPPED_SOIL_PATH_QUALIFICATION.json',
                 'SCIENCE03_CAP_FOLLOWUP.json','SCIENCE03_COUPLED_PATH_CONTRACT.json'):
        add('records/'+name,(OUT/name).read_bytes())
    prior=json.loads((OUT/'SCIENCE03_COUPLED_PATH_PRESERVATION.json').read_text())
    assert hashlib.sha256((OUT/prior['archive']).read_bytes()).hexdigest()==prior['sha256']
    manifest=dict(files=entries,format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',
                  required_prior_archive=prior,source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip())
    target=OUT/'SCIENCE03_CAP_FOLLOWUP_EVIDENCE.zip'
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(target) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member']);assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=target.name,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),bytes=target.stat().st_size,
                 logical_files=len(entries),blobs=len(blobs),all_members_read_and_hash_verified=True,
                 source_checkpoint=manifest['source_checkpoint'],required_prior_archive=prior['archive'])
    (OUT/'SCIENCE03_CAP_FOLLOWUP_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':run()
