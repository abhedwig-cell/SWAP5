"""Preserve actual primitive bytes and the bounded independent source oracle."""
import hashlib,json,zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'two-sided-native20'

def load(p):return json.loads(Path(p).read_text())
def run():
    artifacts={}
    def add(label,path,digest=None):
        p=Path(path)
        if digest:assert sha(p)==digest,str(p)
        artifacts[label]=p
    for opt in ('O0','O2'):
        for path in RAW.glob(opt+'-native*/result.json'):
            r=load(path)
            for e in r['objects']:
                add('sources/'+e['source'],REPO/e['source'],e['source_sha256'])
                add('object/'+e['object_sha256'],e['object'],e['object_sha256'])
            for path,digest in r['modules'].items():add('modules/'+digest+'/'+Path(path).name,path,digest)
            add('executable/'+r['executable_sha256'],r['executable'],r['executable_sha256'])
    for p in RAW.rglob('*'):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for name in ('run_science03_two_sided_native20.py','audit_science03_two_sided_native20.py','seal_science03_two_sided_native20.py'):
        add('runners/'+name,REPO/'tests/macro_complete01'/name)
    add('selection.json',RECORD/'SCIENCE03_TWO_SIDED_NATIVE_SELECTION.json')
    audit=load(RAW/'audit.json')
    parents={name:load(RECORD/name.replace('_EVIDENCE.zip','_PRESERVATION.json'))['sha256'] for name in (
        'SCIENCE03_BOUNDED_LOCATOR_EVIDENCE.zip','SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip')}
    for name,digest in parents.items():assert sha(RECORD/name)==digest
    result=dict(status=audit['status'],source_parent='2cee82f55e24e8f37d48d08c68b7faa43dba9a93',audit=audit,
        frozen_physical_input_archives=parents,original_periods_launched=0,original_day66_root='UNKNOWN',
        whole_scientific_route='C',full_macro_goal_achieved=False)
    q=RECORD/'SCIENCE03_TWO_SIDED_NATIVE_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
    name='SCIENCE03_TWO_SIDED_NATIVE_EVIDENCE.zip';files=[];written=set()
    with zipfile.ZipFile(RECORD/name,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for label,p in sorted(artifacts.items()):
            data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
            if digest not in written:z.writestr(member,data);written.add(digest)
            files.append(dict(path=label,sha256=digest,size=len(data),member=member))
        z.writestr('MANIFEST.json',json.dumps(dict(files=files),indent=2)+'\n')
    with zipfile.ZipFile(RECORD/name) as z:
        for row in files:
            data=z.read(row['member']);assert len(data)==row['size'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=name,sha256=sha(RECORD/name),bytes=(RECORD/name).stat().st_size,logical_files=len(files),new_blobs=len(written),external_files=0,
        verification='All actual native/source/compiler/input/independent-oracle artifacts read and SHA256-checked. Both physical parent archives SHA256-checked; frozen support/rule inputs retained in this archive.',full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_TWO_SIDED_NATIVE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

if __name__=='__main__':run()
