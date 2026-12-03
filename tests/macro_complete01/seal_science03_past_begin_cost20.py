"""Seal sixth ordinary cost and one declared direct half retry refusal."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'past-begin-retry20';PARENT=PREVIOUS.parent/'past-begin-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_PAST_BEGIN_COST_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_PAST_BEGIN_INTEGRATED_EVIDENCE.zip')
        audit=load(RAW/'audit.json');assert audit['status'].startswith('SIXTH_ORIGINAL_PROPOSAL_COST_LOCALIZED')
        for opt in ('O0','O2'):
            build(load(RAW/(opt+'-build.json')),'retry/'+opt)
            cost=load(PARENT/(opt+'-past-begin-cost.json'));assert cost['public_modules_exact'] and cost['diagnostics_only']
            add('cost/'+opt+'/result.json',PARENT/(opt+'-past-begin-cost.json'))
            for i,e in enumerate(cost['replacements']):
                assert e['public_module_exact']
                for key in ('source','object'):add('cost/'+opt+'/'+str(i)+'/'+key,e[key],e[key+'_sha256'])
            add('cost/'+opt+'/exe',cost['executable'],cost['executable_sha256'])
            tree(Path(cost['folder']),'raw/cost/'+opt)
            b=load(RAW/'preliminary'/(opt+'-build.json'))
            for key,filename,digest in [('probe','science03_past_begin_retry20.f90',b['objects'][-1]['source_sha256']),('obj','probe.o',b['objects'][-1]['object_sha256'])]:
                # Preserve actual preliminary names from the original build record.
                original=Path(b['objects'][-1]['object']).name if key=='obj' else filename
                add('preliminary/'+opt+'/'+key,RAW/'preliminary'/(opt+'-'+original),digest)
            add('preliminary/'+opt+'/exe',RAW/'preliminary'/(opt+'-'+Path(b['executable']).name),b['executable_sha256'])
        tree(RAW,'raw/retry')
        result=dict(status='ACTUAL_SIXTH_WORK_COST_AND_ONE_HALF_RETRY_REFUSAL_WITH_EXACT_ROLLBACK_QUALIFIED',source_parent='1b83cd45e3',audit=audit,
            scope='Private-body writes only in current GP and pooledprovider; actual public module bytes, native stdout, every owner packet and original statuses remain exact. O0checked/trapped andO2cost/iteration/physical data exact. One explicit smaller retry only; true20001budgetrefusal in both modes, no acceptedcandidate. No modelphysics,source/tolerances/defaults/budgetcodechanged.',
            preservation='Preliminary retry probe collided on its second status-new refusal-owner.bin filename. Its actual original source/object/executablebytes, recorded build recipes, stdout and nativeownerfiles are retained, not counted as qualificationpass. Corrected probe has separate refusedstep paths, records both workrefusals and exact ownerpersistence. Legacy smallerretryPASS label does not mean acceptedhalfstep; explicit half_retry_accepted=false.',
            next=audit['derived_next'],original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_PAST_BEGIN_COST_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_past_begin_cost20.py','run_science03_past_begin_retry20.py','science03_past_begin_retry20.f90','audit_science03_past_begin_cost20.py','seal_science03_past_begin_cost20.py'):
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
        (RECORD/'SCIENCE03_PAST_BEGIN_COST_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
