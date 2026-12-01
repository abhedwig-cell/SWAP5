"""Preserve actual native geometry witnesses and constitutive memory controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_geometry import RAW,RES,REFERENCE
from run_science03 import RECORD,sha


def run():
    rows={}
    for opt in ('O0','O2'):
        for tag in ('original','repair'):
            key=opt+'-'+tag+'-capacity'
            rows[key]=json.loads((RAW/(key+'.json')).read_text())
    assert rows['O0-original-capacity']['rows']==rows['O2-original-capacity']['rows']
    assert rows['O0-repair-capacity']['rows']==rows['O2-repair-capacity']['rows']
    report=dict(status='CROSS_DOMAIN_SHARED_GEOMETRY_DEFECT_AND_MINIMAL_REPAIR_QUALIFIED_NATIVE',
                contract='SCIENCE03_GEOMETRY_CONTRACT.json',
                scope='One active cell with inactive fixed-array padding, two identical fully wet domains. Full original MACROSTATE and MPVOLUME(2); original macropore/probe recompiled O0/O2, unchanged O2 donor dependency pool. Repair removes exactly one shared-factor reset; production unchanged.',
                source_sha256=rows['O0-original-capacity']['original_sha256'],
                repaired_source_sha256=rows['O0-repair-capacity']['compiled_source_sha256'],
                original_increment_suppressed=rows['O0-original-capacity']['suppressed_reference_increment'],
                repair_increment_suppressed=rows['O0-repair-capacity']['suppressed_reference_increment'],
                o0_o2_rows_exact=True,water_and_capacity_unchanged_in_event_controls=True,
                pore_closure_control=dict(predicted_capacity=.06,water=.08,old_capacity=.10,held_open_capacity=.08,water_change=0.,dynamic_volume=.03,static_volume=.05),
                max_execution_seconds=max(x['run']['seconds'] for x in rows.values()),route_cap_seconds=20,
                original_periods_launched=0,production_changed=False,canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_GEOMETRY_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    entries=[];blobs={}
    def add(label,path):
        data=path.read_bytes();h=hashlib.sha256(data).hexdigest();member='blobs/'+h
        blobs[member]=data;entries.append(dict(path=label,member=member,sha256=h,bytes=len(data)))
    for path in sorted(RAW.rglob('*')):
        if path.is_file():add('raw/'+path.relative_to(RAW).as_posix(),path)
    for opt in ('O0','O2'):
        for folder in sorted(Path(RES[opt]['path']).glob('worker-science03-geometry-history*')):
            for path in sorted(folder.rglob('*')):
                if path.is_file():add('build/'+opt+'/'+folder.name+'/'+path.relative_to(folder).as_posix(),path)
    add('original/macropore.f90',REFERENCE/'build/swap-selected/macropore.f90')
    for name in ('science03_geometry_probe.f90','run_science03_geometry.py','science03_geometry_memory.py','run_science03_geometry_memory.py','seal_science03_geometry.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for name in ('SCIENCE03_GEOMETRY_CONTRACT.json','SCIENCE03_GEOMETRY_QUALIFICATION.json','SCIENCE03_GEOMETRY_MEMORY_QUALIFICATION.json'):
        add('records/'+name,RECORD/name)
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=entries,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=RECORD).strip(),
                  dependency_pool='Unchanged original-worker-reference O2 donor objects, exact hashes in each route report. Linked probe executables and original/repaired module objects retained here.')
    archive=RECORD/'SCIENCE03_GEOMETRY_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for name,data in blobs.items():z.writestr(name,data)
    with zipfile.ZipFile(archive) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member'])
            assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,
                 logical_files=len(entries),blobs=len(blobs),all_members_read_and_hash_verified=True)
    (RECORD/'SCIENCE03_GEOMETRY_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(report));print(json.dumps(receipt))


if __name__=='__main__':run()
