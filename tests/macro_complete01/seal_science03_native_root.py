"""Preserve coefficient/root audits and actual native step bytes once."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_native_root import ROOT,OUT,RAW


def run():
    entries=[];blobs={}
    def add(label,data):
        value=hashlib.sha256(data).hexdigest();member='blobs/'+value
        blobs[member]=data;entries.append(dict(path=label,member=member,sha256=value,bytes=len(data)))
    for path in sorted(RAW.rglob('*')):
        if path.is_file():add('raw/'+path.relative_to(RAW).as_posix(),path.read_bytes())
    resources=json.loads((OUT/'RESOURCE_PATHS.json').read_text())
    for opt in ('O0','O2'):
        folder=Path(resources[opt]['path'])/'worker-science03-soil-certificate'
        for path in sorted(folder.rglob('*')):
            if path.is_file():add(opt+'/'+path.relative_to(folder).as_posix(),path.read_bytes())
    for name in ('science03_soil_probe.f90','build_science03_soil.py','science03_original_soil.py',
                 'science03_native_interval.py','science03_native_head_step.py','run_science03_native_root.py',
                 'science03_rising_cohorts.py','science03_contact_memory.py','science03_coupled_path.py',
                 'seal_science03_native_root.py'):
        add('source/'+name,(ROOT/'tests/macro_complete01'/name).read_bytes())
    for name in ('SCIENCE03_NATIVE_ROOT_CONTRACT.json','SCIENCE03_NATIVE_ROOT_QUALIFICATION.json',
                 'SCIENCE03_NATIVE_SORPTION_ROOT_QUALIFICATION.json','SCIENCE03_NATIVE_ROOT_FOLLOWUP.json'):
        add('records/'+name,(OUT/name).read_bytes())
    add('negative-source/04f8fe0380/science03_native_interval.py',subprocess.check_output([
        'git','show','04f8fe0380:tests/macro_complete01/science03_native_interval.py'],cwd=ROOT))
    manifest=dict(files=entries,format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip())
    archive=OUT/'SCIENCE03_NATIVE_ROOT_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member']);assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=archive.name,bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                 logical_files=len(entries),blobs=len(blobs),all_members_read_and_hash_verified=True,source_checkpoint=manifest['source_checkpoint'])
    (OUT/'SCIENCE03_NATIVE_ROOT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':run()
