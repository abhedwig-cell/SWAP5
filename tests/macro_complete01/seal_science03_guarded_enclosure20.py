"""Preserve explicit guarded arithmetic helper and actual native source seam."""
import hashlib,json,zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent
NAMES=('excess-enclosure-guards20','guarded-past-enclosure20')

def load(p):return json.loads(Path(p).read_text())
def run():
    archive='SCIENCE03_GUARDED_ENCLOSURE_EVIDENCE.zip';opened={};external={};artifacts={}
    def prior(name):
        if name in opened:return
        assert sha(RECORD/name)==load(RECORD/name.replace('_EVIDENCE.zip','_PRESERVATION.json'))['sha256']
        z=zipfile.ZipFile(RECORD/name);opened[name]=z
        for r in json.loads(z.read('MANIFEST.json'))['files']:
            owner=r.get('archive',name)
            if owner!=name:prior(owner)
            external[r['sha256']]=(owner,r['member'])
    def add(label,path,digest=None):
        p=Path(path)
        if digest:assert sha(p)==digest,str(p)
        artifacts[label]=p
    def tree(folder,label):
        for p in folder.rglob('*'):
            if p.is_file():add(label+'/'+p.relative_to(folder).as_posix(),p)
    snapshots={}
    try:
        prior('SCIENCE03_BIRTH_FOLLOWUP_EVIDENCE.zip')
        for name in NAMES:
            raw=ROOT/name
            for record in raw.rglob('*.json'):
                obj=load(record)
                if not isinstance(obj,dict):continue
                for e in obj.get('objects',[]):
                    source=e['source'];p=Path(source)
                    if not p.is_absolute():p=REPO/source
                    digest=e['source_sha256']
                    if sha(p)!=digest:
                        assert digest in snapshots,(p,digest)
                        p=snapshots[digest]
                    add('source/'+digest+'/'+p.name,p,digest)
                    if e.get('object_sha256'):
                        add('object/'+sha(e['object']),e['object'],e['object_sha256'])
                    # Preserve actual worker bytes, including build attempts
                    # whose post-native receipt serialization failed.
                    worker=Path(e['object']).parent
                    for child in worker.iterdir():
                        if child.is_file():add('worker/'+worker.name+'/'+child.name,child)
            tree(raw,'raw/'+name)
        audit=load(ROOT/'guarded-past-enclosure20'/'audit.json')
        result=dict(status=audit['status'],source_parent='19c1a8156c',audit=audit,
            reference_error_qualification='SCIENCE03_RATIO_REFERENCE_ERROR_QUALIFICATION.json',
            existing_runtime_source_changed=False,experimental_unused_helper_added=True,
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_GUARDED_ENCLOSURE_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for pattern in ('*guarded_past_enclosure20*','*excess_enclosure_guards20*','seal_science03_guarded_enclosure20.py','run_science03_past_enclosure20.py'):
            for p in (REPO/'tests/macro_complete01').glob(pattern):add('runners/'+p.name,p)
        files=[];written=set()
        with zipfile.ZipFile(RECORD/archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for label,p in sorted(artifacts.items()):
                data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,size=len(data))
                if digest in external:row['archive'],row['member']=external[digest]
                else:
                    row['member']='blobs/'+digest
                    if digest not in written:z.writestr(row['member'],data);written.add(digest)
                files.append(row)
            z.writestr('MANIFEST.json',json.dumps(dict(files=files),indent=2)+'\n')
        with zipfile.ZipFile(RECORD/archive) as z:
            for row in files:
                data=(opened[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(data)==row['size'] and hashlib.sha256(data).hexdigest()==row['sha256']
        receipt=dict(archive=archive,sha256=sha(RECORD/archive),bytes=(RECORD/archive).stat().st_size,logical_files=len(files),new_blobs=len(written),external_files=sum('archive' in r for r in files),
            verification='All actual new/external members read and SHA256-checked; all owner archives SHA256-checked.',full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_GUARDED_ENCLOSURE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()

if __name__=='__main__':run()
