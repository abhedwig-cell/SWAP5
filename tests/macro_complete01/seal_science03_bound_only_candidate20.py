"""Seal exact current-reference query binding and scoped receipt contract."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'bound-integrated20';PARENT=PREVIOUS.parent/'past-begin-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_BOUND_ONLY_CANDIDATE_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
    def add_source(label,relative,digest):
        p=REPO/relative
        if sha(p)!=digest:
            assert digest in external
            owner,member=external[digest];data=opened[owner].read(member)
            assert hashlib.sha256(data).hexdigest()==digest
            folder=RAW/'archived-source';folder.mkdir(exist_ok=True);p=folder/(digest+'.f90')
            if p.exists():assert p.read_bytes()==data
            else:p.write_bytes(data)
        add(label,p,digest)
    def tree(root,label):
        for p in root.rglob('*'):
            if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p)
    def build(b,label):
        for e in b['objects']:
            add_source('source/'+e['source_sha256']+'/'+e['source'],e['source'],e['source_sha256'])
            add('objects/'+label+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e.get('modules',{}).items():add('modules/'+label+'/'+Path(path).name,path,digest)
        if 'executable' in b:
            add('executables/'+label+'.exe',b['executable'],b['executable_sha256'])
            for mod,digest in b.get('modules',{}).items():add('modules/'+label+'/'+mod,Path(b['executable']).parent/mod,digest)
    try:
        prior('SCIENCE03_PREFIX_PREFLIGHT_EVIDENCE.zip')
        audit=load(RAW/'audit.json');assert audit['status'].startswith('BOUND_ONLY_CONTEXT_UNIT_PASS_AUTOMATIC_COUPLING_NOT_QUALIFIED')
        for opt in ('O0','O2'):
            for root,label in [(RAW,'uniform32'),(PREVIOUS.parent/'bound-integrated19','uniform16'),(RAW/'phase-retry','phase'),(RAW/'static-cold','static'),(RAW/'grown-cold','grown')]:
                build(load(root/(opt+'-build.json')),label+'/'+opt)
            roots=PREVIOUS.parent/'bound-roots20'
            for record in roots.glob(opt+'-native*/result.json'):
                unit=load(record);label='roots/'+record.parent.name
                build(dict(objects=unit['objects']),label)
                for path,digest in unit['modules'].items():add('modules/'+label+'/'+Path(path).name,path,digest)
                add('executable/'+label,unit['executable'],unit['executable_sha256'])
            contexts=PREVIOUS.parent/'bound-context20'
            for record in contexts.glob(opt+'-native*/result.json'):
                unit=load(record);u=unit['build'];label='contexts/'+record.parent.name
                build(dict(objects=u['objects'][:-1]),label)
                last=u['objects'][-1];source=REPO/last['source']
                if sha(source)!=last['source_sha256']:source=contexts/'first-unit-shape2.f90'
                add('source/'+label,source,last['source_sha256'])
                add('object/'+label,last['object'],last['object_sha256'])
                add('executable/'+label,u['executable'],u['executable_sha256'])
            cache=PREVIOUS.parent/'fmr-owned-material'/(opt+'-dependency-build.json')
            cachebuild=load(cache);assert cachebuild['complete'] and len(cachebuild['objects'])==194
            build(cachebuild,'FMR/'+opt);add('FMR/'+opt+'/build.json',cache)
            active=load(RAW/'active-control'/(opt+'-result.json'));add('executable/active/'+opt,active['executable'],active['executable_sha256'])
            add('FMR/'+opt+'/prepare.log',roots/(opt+'-FMR-prepare.log'))
        tree(RAW,'raw/automatic32')
        tree(PREVIOUS.parent/'bound-integrated19','raw/automatic16')
        tree(PREVIOUS.parent/'bound-roots20','raw/roots')
        tree(PREVIOUS.parent/'bound-context20','raw/contexts')
        result=dict(status=audit['status'],source_parent='676948a2e0',audit=audit,
            scope='Explicit positive-root source cache and bound-only opaque context small/direct units pass. Automatic locator staging is a negative candidate: original16step route now work-refuses at required event/vertical composition. Finer one-extra-step progress is not sufficient. All actual source/object/exe/native/failedmodel/rawinput evidence retained. Restore automatic locator before ongoing qualification; do not admit this coupled candidate.',
            next=audit['next'],original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_BOUND_ONLY_CANDIDATE_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_bound_roots20.py','science03_bound_roots20.f90','run_science03_bound_context20.py','science03_bound_context20.f90','seal_science03_bound_only_candidate20.py'):
            add('runners/'+label,REPO/'tests/macro_complete01'/label)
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
        receipt=dict(archive=name,sha256=sha(RECORD/name),bytes=(RECORD/name).stat().st_size,logical_files=len(files),
            new_blobs=len(written),external_files=sum('archive' in r for r in files),
            verification='All actual new/external members read and SHA256-checked; all owner archives SHA256-checked.',full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_BOUND_ONLY_CANDIDATE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
