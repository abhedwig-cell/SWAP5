"""Preserve source, negative controls and actual small benchmark/native bytes."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

REPO=Path(__file__).resolve().parents[2]
RECORD=REPO/'integration/macro-complete01'
resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
WORK=Path(resources['O0']['path']).parent
manifest={};blobs={}
def add(name,data):
    digest=hashlib.sha256(data).hexdigest();blobs[digest]=data
    manifest[name]={'member':'blobs/'+digest,'sha256':digest,'bytes':len(data)}

raw=WORK/'science03-independent-benchmarks'
for path in sorted(raw.rglob('*')):
    relative=path.relative_to(raw).as_posix()
    if path.is_file() and (relative.startswith(('absorption-','multiroot-','clock-','conservative-reference/')) or path.name in ('MULTIROOT_HEADS.txt','NEGATIVE_CONTROLS.json')):
        add('raw/'+relative,path.read_bytes())
workers=['worker-science03-absorption-component','worker-science03-absorption-component-r1','worker-science03-multiroot','worker-science03-clock']
for opt in ('O0','O2'):
    for name in workers:
        folder=Path(resources[opt]['path'])/name
        for path in sorted(folder.rglob('*')):
            if path.is_file():add('component/'+opt+'/'+name+'/'+path.relative_to(folder).as_posix(),path.read_bytes())
records=['SCIENCE03_CONSERVATIVE_REFERENCE.json','SCIENCE03_POINT_CONTACT.json','SCIENCE03_MULTIROOT.json','SCIENCE03_MULTIROOT_NATIVE.json','SCIENCE03_CLOCK_CONTRACT.json','SCIENCE03_FORMULATION.json','SCIENCE03_DECISION.json']
for name in records:add('records/'+name,(RECORD/name).read_bytes())
for path in sorted((REPO/'tests/macro_complete01').glob('*science03*')):
    if path.is_file():add('source/'+path.name,path.read_bytes())
for name in ['run_science03_absorption.py','science03_absorption_fixture.f90','science03_absorption_probe.f90']:
    add('initial_nominal_boundary_source/'+name,subprocess.check_output(['git','-C',str(REPO),'show','9342053f87:tests/macro_complete01/'+name]))
archive=RECORD/'SCIENCE03_FOLLOWUP_EVIDENCE.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as output:
    for digest,data in blobs.items():output.writestr('blobs/'+digest,data)
    output.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(archive) as check:
    for digest,expected in blobs.items():
        data=check.read('blobs/'+digest)
        assert len(data)==len(expected) and hashlib.sha256(data).hexdigest()==digest
descriptor={'archive':archive.name,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'logical_paths':len(manifest),'unique_blobs':len(blobs),'all_blob_bytes_read_and_sha256_verified':True,'source_checkpoint':subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip(),'models_launched':0,'scope':'Isolated conservative prototype, exact exchange point limits, reduced root certificates and source-clock controls. Initial nominal-gate probe retained. No actual Andelst period, default physical change or full S5MAC006 qualification.'}
(RECORD/'SCIENCE03_FOLLOWUP_EVIDENCE.json').write_text(json.dumps(descriptor,indent=2)+'\n')
print(json.dumps(descriptor))
