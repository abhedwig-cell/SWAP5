"""Preserve coupled native-soil transition proofs without duplicating soil DLLs."""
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
    for name in ('science03_saturation_event.py','science03_native_head_step.py','science03_native_interval.py',
                 'science03_rising_cohorts.py','science03_contact_memory.py','science03_coupled_path.py',
                 'science03_original_soil.py','run_science03_native_hybrid.py','run_science03_native_hybrid_reference.py',
                 'run_science03_native_root.py','seal_science03_native_hybrid.py'):
        add('source/'+name,(ROOT/'tests/macro_complete01'/name).read_bytes())
    for path in sorted(OUT.glob('SCIENCE03_NATIVE_HYBRID_*.json')):
        if path.name.endswith('PRESERVATION.json'):continue
        add('records/'+path.name,path.read_bytes())
    for name in ('SCIENCE03_NATIVE_ROOT_QUALIFICATION.json','SCIENCE03_NATIVE_SORPTION_ROOT_QUALIFICATION.json',
                 'SCIENCE03_SATURATION_EVENT_QUALIFICATION.json','SCIENCE03_NATIVE_ROOT_CONTRACT.json',
                 'SCIENCE03_SATURATION_EVENT_CONTRACT.json'):
        add('records/'+name,(OUT/name).read_bytes())
    # Current old-limit owner payloads after adding explicit native-head state ownership.
    affected=RAW.parent/'science03-saturation-transition'
    for path in sorted(affected.glob('*.bin')):add('affected-limit/'+path.name,path.read_bytes())
    for revision,name in [('4f02973eb9','science03_native_interval.py'),
                          ('6783a4b568','run_science03_native_hybrid.py')]:
        add('negative-source/'+revision+'/'+name,subprocess.check_output(['git','show',revision+':tests/macro_complete01/'+name],cwd=ROOT))
    prior=json.loads((OUT/'SCIENCE03_NATIVE_ROOT_PRESERVATION.json').read_text())
    assert hashlib.sha256((OUT/prior['archive']).read_bytes()).hexdigest()==prior['sha256']
    manifest=dict(files=entries,format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',required_prior_archive=prior,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip())
    archive=OUT/'SCIENCE03_NATIVE_HYBRID_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member']);assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=archive.name,bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                 logical_files=len(entries),blobs=len(blobs),all_members_read_and_hash_verified=True,
                 source_checkpoint=manifest['source_checkpoint'],required_prior_archive=prior['archive'])
    (OUT/'SCIENCE03_NATIVE_HYBRID_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':run()
