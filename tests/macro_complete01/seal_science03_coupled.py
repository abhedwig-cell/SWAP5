"""Seal actual common-path evidence; no trajectory regeneration."""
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
        blobs[member]=data
        entries.append(dict(path=label,member=member,sha256=sha,bytes=len(data)))
    roots=[('raw',RAW)]
    resources=json.loads((OUT/'RESOURCE_PATHS.json').read_text())
    for opt in ('O0','O2'):
        for folder in ('worker-science03-coupled-path','worker-science03-coupled-path-r1','worker-science03-soil-native'):
            roots.append((opt+'/'+folder,Path(resources[opt]['path'])/folder))
    for label,folder in roots:
        assert folder.is_dir(),folder
        for path in sorted(folder.rglob('*')):
            if path.is_file():add(label+'/'+path.relative_to(folder).as_posix(),path.read_bytes())
    sources=('science03_coupled_path.py','run_science03_coupled_path.py',
             'science03_coupled_reference.f90','run_science03_coupled_reference.py',
             'run_science03_receding_wall.py','science03_soil_probe.f90',
             'build_science03_soil.py','science03_original_soil.py','run_science03_soil_path.py',
             'run_science03_peak_cap.py','seal_science03_coupled.py')
    for name in sources:add('source/'+name,(ROOT/'tests/macro_complete01'/name).read_bytes())
    for revision,name in [('be79061b26','science03_coupled_reference.f90'),
                          ('6a5e06d831','science03_coupled_path.py'),
                          ('ad28c91ff4','science03_original_soil.py')]:
        data=subprocess.check_output(['git','show',revision+':tests/macro_complete01/'+name],cwd=ROOT)
        add('negative-source/'+revision+'/'+name,data)
    reference=Path(resources['O2']['path'])/'original-worker-reference'
    add('original/MOD_MvG_functions.f90',(reference/'build/swap-selected/MOD_MvG_functions.f90').read_bytes())
    add('original/swap.swp',(reference/'distribution/SWAP_4.3.1/cases/3.macroporeflow/swap.swp').read_bytes())
    for name in ('SCIENCE03_COUPLED_PATH_CONTRACT.json','SCIENCE03_COUPLED_PATH_QUALIFICATION.json',
                 'SCIENCE03_COUPLED_PATH_O0_O2.json','SCIENCE03_RECEDING_WALL_QUALIFICATION.json',
                 'SCIENCE03_ORIGINAL_SOIL_PATH_QUALIFICATION.json','SCIENCE03_PEAK_CAP_QUALIFICATION.json',
                 'SCIENCE03_COUPLED_BATCH.json'):
        add('records/'+name,(OUT/name).read_bytes())
    manifest=dict(files=entries,format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip())
    archive=OUT/'SCIENCE03_COUPLED_PATH_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for entry in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(entry['member'])
            assert len(data)==entry['bytes'] and hashlib.sha256(data).hexdigest()==entry['sha256']
    receipt=dict(archive=archive.name,bytes=archive.stat().st_size,
                 sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),logical_files=len(entries),blobs=len(blobs),
                 all_members_read_and_hash_verified=True,source_checkpoint=manifest['source_checkpoint'])
    (OUT/'SCIENCE03_COUPLED_PATH_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':run()
