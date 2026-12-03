"""Seal native two-sided source policy, event preparation, independent inventory and retry."""
import hashlib,json,zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'two-sided-location20'

def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_TWO_SIDED_LOCATION_EVIDENCE.zip';opened={};external={};artifacts={};seen=set()
    def prior(archive):
        if archive in opened:return
        assert sha(RECORD/archive)==load(RECORD/archive.replace('_EVIDENCE.zip','_PRESERVATION.json'))['sha256']
        z=zipfile.ZipFile(RECORD/archive);opened[archive]=z
        for r in json.loads(z.read('MANIFEST.json'))['files']:
            owner=r.get('archive',archive)
            if owner!=archive:prior(owner)
            external[r['sha256']]=(owner,r['member'])
    def add(label,path,digest=None):
        p=Path(path)
        if digest:assert sha(p)==digest,str(p)
        artifacts[label]=p
    def source(path,digest):
        p=Path(path)
        if not p.is_absolute():p=REPO/p
        if sha(p)!=digest:
            assert digest in external,(p,digest)
            owner,member=external[digest];data=opened[owner].read(member)
            assert hashlib.sha256(data).hexdigest()==digest
            folder=RAW/'archived-source';folder.mkdir(exist_ok=True);p=folder/(digest+'.f90')
            if p.exists():assert p.read_bytes()==data
            else:p.write_bytes(data)
        add('source/'+digest+'/'+p.name,p,digest)
    def walk(v):
        if isinstance(v,list):
            for x in v:walk(x)
        if not isinstance(v,dict):return
        if v.get('source_sha256') and v.get('source'):source(v['source'],v['source_sha256'])
        if v.get('object_sha256') and v.get('object'):add('object/'+v['object_sha256'],v['object'],v['object_sha256'])
        if v.get('executable_sha256') and v.get('executable'):add('executable/'+v['executable_sha256'],v['executable'],v['executable_sha256'])
        if isinstance(v.get('modules'),dict):
            for path,digest in v['modules'].items():
                p=Path(path)
                if not p.is_absolute():p=Path(v['executable']).parent/p
                add('modules/'+digest+'/'+p.name,p,digest)
        for x in v.values():
            if isinstance(x,(list,dict)):
                # Large repeated build dictionaries are content-invariant;
                # hash them to avoid re-reading the same194source closure.
                key=hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
                if key not in seen:seen.add(key);walk(x)
    def tree(folder,label):
        for p in folder.rglob('*'):
            if p.is_file():add(label+'/'+p.relative_to(folder).as_posix(),p)
    try:
        prior('SCIENCE03_BOUNDED_LOCATOR_EVIDENCE.zip')
        prior('SCIENCE03_TWO_SIDED_NATIVE_EVIDENCE.zip')
        for folder in ('two-sided-location20','two-sided-inventory20','two-sided-retry20','two-sided-receipt20'):
            raw=ROOT/folder
            for p in raw.rglob('*.json'):walk(load(p))
            tree(raw,'raw/'+folder)
        audit=load(RAW/'audit.json')
        result=dict(status=audit['status'],source_parent='2cee82f55e24e8f37d48d08c68b7faa43dba9a93',audit=audit,
            source_identity='Actual recorded43source component ABI, source/object/module/compiler/executable/native inputs and complete unique source bytes retained. Fresh current ABI; fresh inventory/retry/receipt programs only reuse verified43source modules/objects. No stale full FMR cache.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_TWO_SIDED_LOCATION_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for pattern in ('*two_sided_location20*','*two_sided_inventory20*','*two_sided_retry20*','*two_sided_receipt20*'):
            for p in (REPO/'tests/macro_complete01').glob(pattern):add('runners/'+p.name,p)
        add('selection.json',RECORD/'SCIENCE03_TWO_SIDED_SOURCE_SELECTION.json')
        for lib in ('libquadmath-0.dll','libgfortran-5.dll','libgcc_s_seh-1.dll'):
            p=Path('C:/msys64/ucrt64/bin')/lib
            add('runtime/'+lib,p)
        files=[];written=set()
        with zipfile.ZipFile(RECORD/name,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for label,p in sorted(artifacts.items()):
                data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,size=len(data))
                if digest in external:row['archive'],row['member']=external[digest]
                else:
                    row['member']='blobs/'+digest
                    if digest not in written:z.writestr(row['member'],data);written.add(digest)
                files.append(row)
            z.writestr('MANIFEST.json',json.dumps(dict(files=files),indent=2)+'\n')
        with zipfile.ZipFile(RECORD/name) as z:
            for row in files:
                data=(opened[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(data)==row['size'] and hashlib.sha256(data).hexdigest()==row['sha256']
        receipt=dict(archive=name,sha256=sha(RECORD/name),bytes=(RECORD/name).stat().st_size,logical_files=len(files),new_blobs=len(written),external_files=sum('archive' in r for r in files),
            verification='All actual new/external members read and SHA256-checked; all owner archives SHA256-checked.',full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_TWO_SIDED_LOCATION_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()

if __name__=='__main__':run()
