"""Preserve actual saturation transition proofs and affected fast controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_saturation_event import ROOT,OUT,RAW


def run():
    entries=[];blobs={}
    def add(label,data):
        value=hashlib.sha256(data).hexdigest();member='blobs/'+value
        blobs[member]=data;entries.append(dict(path=label,member=member,sha256=value,bytes=len(data)))
    for path in sorted(RAW.rglob('*')):
        if path.is_file():add('raw/'+path.relative_to(RAW).as_posix(),path.read_bytes())
    resources=json.loads((OUT/'RESOURCE_PATHS.json').read_text())
    for opt in ('O0','O2'):
        folder=Path(resources[opt]['path'])/'worker-science03-saturation-reference'
        assert folder.is_dir()
        for path in sorted(folder.rglob('*')):
            if path.is_file():add(opt+'/'+path.relative_to(folder).as_posix(),path.read_bytes())
    for name in ('science03_saturation_event.py','run_science03_saturation_event.py',
                 'science03_saturation_reference.f90','run_science03_saturation_reference.py',
                 'science03_contact_memory.py','science03_rising_cohorts.py','science03_coupled_path.py',
                 'seal_science03_saturation.py'):
        add('source/'+name,(ROOT/'tests/macro_complete01'/name).read_bytes())
    for name in ('SCIENCE03_SATURATION_EVENT_CONTRACT.json','SCIENCE03_SATURATION_EVENT_QUALIFICATION.json',
                 'SCIENCE03_SATURATION_EVENT_O0_O2.json','SCIENCE03_SATURATION_FOLLOWUP.json',
                 'SCIENCE03_MOVING_CONTACT_QUALIFICATION.json','SCIENCE03_COHORT_DARCY_QUALIFICATION.json',
                 'SCIENCE03_RISING_COHORT_ALPHA0.5.json','SCIENCE03_TURNING_WALL_QUALIFICATION.json'):
        add('records/'+name,(OUT/name).read_bytes())
    for revision,name in [('fa257df2b1','science03_saturation_event.py'),
                          ('064984ec96','run_science03_saturation_event.py')]:
        add('negative-source/'+revision+'/'+name,subprocess.check_output(['git','show',revision+':tests/macro_complete01/'+name],cwd=ROOT))
    # Bind actual current regression payloads without copying their old campaigns.
    prior=RAW.parent/'science03-coupled-path'
    for pattern in ('cohort-darcy-*.bin','turning-wall-*.bin','cohort-alpha0.5-*.bin'):
        for path in sorted(prior.glob(pattern)):add('affected-controls/'+path.name,path.read_bytes())
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=entries,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip())
    archive=OUT/'SCIENCE03_SATURATION_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for entry in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(entry['member'])
            assert len(data)==entry['bytes'] and hashlib.sha256(data).hexdigest()==entry['sha256']
    receipt=dict(archive=archive.name,bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                 logical_files=len(entries),blobs=len(blobs),all_members_read_and_hash_verified=True,
                 source_checkpoint=manifest['source_checkpoint'])
    (OUT/'SCIENCE03_SATURATION_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':run()
