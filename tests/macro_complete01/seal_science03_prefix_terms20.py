"""Seal exact current-reference query binding and scoped receipt contract."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'current-reference-integrated20';PARENT=PREVIOUS.parent/'past-begin-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_PREFIX_TERMS_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_NATIVE_PROGRESS_EVIDENCE.zip')
        audit=load(RAW/'prefix-terms-audit.json');assert audit['status'].startswith('IMMUTABLE_81_END_ATOMS_AND_81_UNIT_OLD_SLOPE')
        for opt in ('O0','O2'):
            build(load(RAW/(opt+'-build.json')),'original/'+opt)
            cost=load(RAW/(opt+'-prefix-terms.json'));assert cost['public_modules_exact'] and cost['diagnostics_only']
            add('cost/'+opt+'/record.json',RAW/(opt+'-prefix-terms.json'))
            for i,e in enumerate(cost['replacements']):
                assert e['public_module_exact']
                for key in ('source','object'):add('cost/'+opt+'/'+str(i)+'/'+key,e[key],e[key+'_sha256'])
            add('cost/'+opt+'/exe',cost['executable'],cost['executable_sha256'])
            tree(Path(cost['folder']),'raw/'+opt)
        add('raw/audit.json',RAW/'prefix-terms-audit.json')
        add('raw/storage-preview.json',RAW/'prefix-terms-storage-preview.json')
        result=dict(status='EXACT_SOURCE_IMMUTABLE_END_ATOM_REDUCTION_AND_OLD_SLOPE_CONTEXT_CONTRACT_DERIVED_NATIVE_WORDS_QUALIFIED_PLAN_NOT_IMPLEMENTED',source_parent='99b47badce',audit=audit,
            scope='Private-body writes only in source-history reference and GP; prior qualified diagnostic provider reused with exactactualbytes.14actualcandidatecallsfromsameoriginalsixthfullproposal;81old endpointamount/errorleafpairs andoldslope/80partialaccumulations constant,89piecerecipeunchanged. Exact originaltreeprototype reconstructed from literal nativeleafwords;10naivesplit-sum negativecontrols differ. Decimal100independentoldsourceleafcheck withinoriginalpieceallowances. Actualpublicmodulebytes/stdout/owners/statuses O0/O2exact, allnativecallsbelow20seconds. No production/source/tolerance/budget/codec/default/runtimecachechange and no32stepcompletionclaim.',
            next=audit['next'],original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_PREFIX_TERMS_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_prefix_terms20.py','audit_science03_prefix_terms20.py','seal_science03_prefix_terms20.py'):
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
        (RECORD/'SCIENCE03_PREFIX_TERMS_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
