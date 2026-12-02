"""Immutable, fully read-back evidence for fixed-endpoint refinement and refusal."""
import hashlib
import json
import zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS


def load(p):return json.loads(Path(p).read_text())


def run():
    name='SCIENCE03_TIME_REFINEMENT_EVIDENCE.zip';opened={};external={};artifacts={}
    def prior(archive):
        if archive in opened:return
        assert sha(RECORD/archive)==load(RECORD/archive.replace('_EVIDENCE.zip','_PRESERVATION.json'))['sha256']
        z=zipfile.ZipFile(RECORD/archive);opened[archive]=z
        for r in json.loads(z.read('MANIFEST.json'))['files']:
            owner=r.get('archive',archive)
            if owner!=archive:prior(owner)
            external[r['sha256']]=(owner,r['member'])
    def add(label,path,digest=None):
        if digest:assert sha(path)==digest,str(path)
        artifacts[label]=Path(path)
    def tree(root,label):
        for p in root.rglob('*'):
            if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p)
    def build(b,label):
        for e in b['objects']:
            add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
            add('objects/'+label+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e.get('modules',{}).items():add('modules/'+label+'/'+Path(path).name,path,digest)
        add('executables/'+label+'.exe',b['executable'],b['executable_sha256'])
    try:
        prior('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip')
        for level in ('time-refine','time-refine18'):
            root=PREVIOUS.parent/level;tree(root,'raw/'+level)
            for opt in ('O0','O2'):build(load(root/(opt+'-build.json')),level+'/'+opt)
        root=PREVIOUS.parent/'time-refine18'
        for p in root.rglob('*.json'):
            if p.name not in ('diagnostic.json','adjacent-candidate.json'):continue
            b=load(p)
            if 'replacements' not in b:continue
            label=p.parent.name
            for e in b['replacements']:
                # The same diagnostic source may have multiple successive
                # private-body compile receipts; final private file is retained.
                source=Path(e['source'])
                add('private/'+label+'/'+source.name,source)
                add('private/'+label+'/'+Path(e['object']).name,e['object'])
            add('private/'+label+'/diagnostic.exe',b['executable'],b['executable_sha256'])
        for label in ('run_science03_time_refine.py','science03_time_refine_probe.f90',
            'science03_time_refine18_probe.f90','run_science03_refine_diagnostic.py',
            'audit_science03_time_refine.py','seal_science03_time_refine.py'):
            add('runners/'+label,REPO/'tests/macro_complete01'/label)
        add('qualification.json',RECORD/'SCIENCE03_TIME_REFINEMENT_QUALIFICATION.json')
        files=[];written=set()
        with zipfile.ZipFile(RECORD/name,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for label,p in sorted(artifacts.items()):
                data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();r=dict(path=label,sha256=digest,size=len(data))
                if digest in external:r['archive'],r['member']=external[digest]
                else:
                    r['member']='blobs/'+digest
                    if digest not in written:z.writestr(r['member'],data);written.add(digest)
                files.append(r)
            z.writestr('MANIFEST.json',json.dumps(dict(files=files),indent=2)+'\n')
        with zipfile.ZipFile(RECORD/name) as z:
            for r in files:
                owner=opened[r['archive']] if 'archive' in r else z
                data=owner.read(r['member']);assert len(data)==r['size'] and hashlib.sha256(data).hexdigest()==r['sha256']
        receipt=dict(archive=name,sha256=sha(RECORD/name),bytes=(RECORD/name).stat().st_size,
            logical_files=len(files),new_blobs=len(written),external_files=sum('archive' in r for r in files),
            verification='All actual new/external members read and SHA256-checked; all owner archives SHA256-checked.',
            full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_TIME_REFINEMENT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
