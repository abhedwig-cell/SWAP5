"""Seal exact current-reference query binding and scoped receipt contract."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'current-reference-integrated20';PARENT=PREVIOUS.parent/'past-begin-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_CURRENT_SOURCE_COST_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_CURRENT_REFERENCE_INTEGRATED_EVIDENCE.zip')
        audit=load(RAW/'current-cost-audit.json');assert audit['status'].startswith('CURRENT_REFERENCE_HANDOFF_ACTIVE_SIXTH_FAILURE_INSIDE_NATIVE_SOLVE')
        for opt in ('O0','O2'):
            build(load(RAW/(opt+'-build.json')),'original/'+opt)
            for kind in ('current-source-cost','current-final-cost'):
                cost=load(RAW/(opt+'-'+kind+'.json'));assert cost['public_modules_exact'] and cost['diagnostics_only']
                add('cost/'+opt+'/'+kind+'/record.json',RAW/(opt+'-'+kind+'.json'))
                for i,e in enumerate(cost['replacements']):
                    assert e['public_module_exact']
                    for key in ('source','object'):add('cost/'+opt+'/'+kind+'/'+str(i)+'/'+key,e[key],e[key+'_sha256'])
                add('cost/'+opt+'/'+kind+'/exe',cost['executable'],cost['executable_sha256'])
                tree(Path(cost['folder']),'raw/'+opt+'/'+kind)
        add('raw/audit.json',RAW/'current-cost-audit.json')
        result=dict(status='SIXTH_SOURCE_HANDOFF_ACTIVE_AND_PRE_EXTERNAL_FINAL_GATE_WORK_REFUSAL_LOCALIZED_NATIVE_SOLVE_CLASSIFICATION_NEXT',source_parent='0a66fc618f',audit=audit,
            scope='Two private-body logging variants, no new sourcequery/state/workchange. Publicmodulebytes/native stdout/allnativeownerfiles and original statuses exact to accepted integration. Actual O0/O2body/object/executablebytes, verified shared194source/nativecolddependencies and all original packets retained. Externalpostsolvefinalgate positivecontrols15completedintervals; no marker in6thfull nativefailure. No root/convergence/stagnation diagnosis is claimed yet.',
            next=audit['next'],original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_CURRENT_SOURCE_COST_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_current_source_cost20.py','run_science03_current_final_cost20.py','audit_science03_current_source_cost20.py','seal_science03_current_source_cost20.py'):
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
        (RECORD/'SCIENCE03_CURRENT_SOURCE_COST_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
