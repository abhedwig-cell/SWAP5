"""Seal exact current-reference query binding and scoped receipt contract."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'birth-kernel-study20';PARENT=PREVIOUS.parent/'past-begin-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_BIRTH_KERNEL_STUDY_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_ARRIVAL_EIGHT_VALUES_EVIDENCE.zip')
        audit=load(RAW/'audit.json');sensitivity=load(RAW/'sensitivity.json');cut=load(RAW/'cut-bound.json')
        assert audit['status'].startswith('ACTUAL_POSITIVE_ROOT_KERNEL_FIXTURES_VALUE_AND_DERIVATIVE')
        for opt in ('O0','O2'):
            for record in RAW.glob(opt+'-native*/result.json'):
                unit=load(record);label=record.parent.name
                for row in unit['objects']:
                    source=REPO/row['source']
                    if sha(source)!=row['source_sha256']:source=RAW/'before-budget-controls.f90'
                    add('source/'+label+'/'+Path(row['source']).name,source,row['source_sha256'])
                    add('object/'+label+'/'+Path(row['object']).name,row['object'],row['object_sha256'])
                for path,digest in unit['modules'].items():add('modules/'+label+'/'+Path(path).name,path,digest)
                add('executable/'+label,unit['executable'],unit['executable_sha256'])
        tree(RAW,'raw')
        selection=RECORD/'SCIENCE03_BIRTH_KERNEL_STUDY_SELECTION.json';add('selection.json',selection)
        result=dict(status=audit['status'],source_parent='292a934db63b274a35184f13b349d078120554ca',audit=audit,
            conditional_crossing=sensitivity,conditional_cut_rule=cut,
            scope='Unchanged production positive agekernel, actual small2sourceO0O2 closure,3highprecision-derived binaryprefixfixtures,159frame/daypairs and157birthdays. Nativepoint/mean/error/work and guards exactO0O2. Kernelbuild+valuework5061;1431diagnosticderivativework;9153wholeunitwithnegativebudgetcontrols. No nativepartialsource or fullcoupledperformanceclaim. Conditional real-function cut/node-map sensitivity derived with explicit unresolved native arithmetic gates and exactpolynomialnegativecontrol. Existing fullscientific/application boundaries unchanged.',
            validator_note='Initial reader expected157frame/daypairs; actual159pairs occur on157distinctdays because two boundaries belong to neighboring frames. Reader count corrected; no native/input/result/tolerance change.',
            next=cut['next'],original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_BIRTH_KERNEL_STUDY_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_birth_kernel_study20.py','science03_birth_kernel_study20.f90','audit_science03_birth_kernel_study20.py','audit_science03_birth_kernel_sensitivity20.py','audit_science03_birth_cut_bound20.py','seal_science03_birth_kernel_study20.py'):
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
        (RECORD/'SCIENCE03_BIRTH_KERNEL_STUDY_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
