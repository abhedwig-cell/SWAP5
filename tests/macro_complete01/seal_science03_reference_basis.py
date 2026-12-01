"""Preserve original basis/calibration identities, repair and invalid harness."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_reference_basis import RAW,RES,REFERENCE
from run_science03 import RECORD,sha


def run():
    entries=[];blobs={}
    def add(label,path):
        data=path.read_bytes();h=hashlib.sha256(data).hexdigest();member='blobs/'+h
        blobs[member]=data;entries.append(dict(path=label,member=member,sha256=h,bytes=len(data)))
    for path in sorted(RAW.rglob('*')):
        if path.is_file():add('raw/'+path.relative_to(RAW).as_posix(),path)
    for opt in ('O0','O2'):
        for folder in sorted(Path(RES[opt]['path']).glob('worker-science03-reference-basis*')):
            for path in sorted(folder.rglob('*')):
                if path.is_file():add('build/'+opt+'/'+folder.name+'/'+path.relative_to(folder).as_posix(),path)
    for name in ('macropore.f90','macrorate.f90','watstor.f90','soilwater.f90','fluxes.f90'):
        add('original/'+name,REFERENCE/'build/swap-selected'/name)
    for name in ('science03_reference_basis_probe.f90','run_science03_reference_basis.py','seal_science03_reference_basis.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for name in ('SCIENCE03_REFERENCE_BASIS_CONTRACT.json','SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json'):
        add('records/'+name,RECORD/name)
    priors=[]
    for stem in ('SCIENCE03_NATIVE_ROOT','SCIENCE03_GEOMETRY'):
        prior=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text())
        assert sha(RECORD/prior['archive'])==prior['sha256'];priors.append(prior)
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=entries,required_prior_archives=priors,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=RECORD,text=True).strip())
    archive=RECORD/'SCIENCE03_REFERENCE_BASIS_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member']);assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(entries),
                 blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[x['archive'] for x in priors])
    (RECORD/'SCIENCE03_REFERENCE_BASIS_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':run()
