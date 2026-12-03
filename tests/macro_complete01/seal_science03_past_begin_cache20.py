"""Seal opaque historical-reference memo unit and its actual negative controls."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'past-begin-cache20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_PAST_BEGIN_CACHE_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_PAST_BEGIN_CONTRACT_EVIDENCE.zip')
        profiles={}
        for opt in ('O0','O2'):
            audit=load(RAW/(opt+'-audit.json'));assert audit['wrong_bindings']==34 and audit['aggregate_diagnostic_work']==2870
            r=load(RAW/(opt+'-result.json'));assert r['native']['returncode']==0 and r['native']['seconds']<20
            for key in ('source','object','executable','cache_source','cache_object'):add('unit/'+opt+'/'+key,r[key],r[key+'_sha256'])
            for e in r['reused_objects']:
                add_source('reused/source/'+e['source_sha256']+'/'+e['source'],e['source'],e['source_sha256'])
                add('reused/object/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
                for path,digest in e['modules'].items():add('reused/modules/'+opt+'/'+Path(path).name,path,digest)
            profiles[opt]=audit
        assert profiles['O0']==profiles['O2']
        tree(RAW,'raw')
        result=dict(status='OPAQUE_NODE_LOCAL_PAST_BEGIN_MEMO_IMPLEMENTED_UNIT_QUALIFIED_COUPLED_GUARDS_PENDING',
            source_parent='d8934c27f6',profiles=profiles,
            implementation='New small process module has private context/config/node-prefix fields and no native accepted payload. Context validates original source configuration, ownership and fixed geometry. A single batch checks candidate metadata/config, exact original node frames/indices and permitted appended tail; every binding stage/frame/lookup and original fresh reference on a miss is paid. One actual GP candidate remains intentin throughout validation/lookups. Memo values publish only after the complete successful batch. No current flux/head/stock caching, trial-state reuse or cross-proposal work sharing.',
            qualification='Original exact full8-grownS5owner is read/write/extracted natively. Three existing native-builder controls vary current theta and added water; all24historicalreference/errorwordcomparisons exact.34wrong bindings reject before lookup; nonconstantgeometry andcapacity>=height contexts reject. Constructor/firstmiss/hitbatch budgets one below measured truly refuse; failed firstbatch leaves no new memo values, nextvalidbatch pays8freshmisses. Original source authority unchanged.11contextwork,334firstbatch and22reusedbatch,2870totalunitwork including original direct source and all negatives. O0checked/trapped/plainO2exact and all native calls below20seconds. No coupled admission yet.',
            provenance='The initial unqualified preliminary test binaries were superseded during strengthened-control compilation before output-directory collision stopped the runner; their original source/test bytes were recovered and checked against original recordedSHA256, and native stdout plus original owner packets retained. Those preliminary binaries are not claimed retained or qualified. Final unit uses unique build/output directories and actual final source/object/executablebytes are verified. No original scientific accepted owner/input was overwritten.',
            next='Integrate only this derived optional memo batch into existing owned physical-proposal solverworkspace, for nodes with actual old grown supports. Preserve original full path on unavailable/mismatched context with all paidworkretained; budget exhaustionrefuses. FreshTcurrent/physicalintegrals/sourceerror/same-state/mass/phase/nativeguards remain. Rebuild affected ABI in existing O0/O2caches, then same original32stepand16stepcontexts plus real refusal/rollback/ownnative/directretrycontrols underunchanged20k/64/256/20seconds.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_PAST_BEGIN_CACHE_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_past_begin_cache20.py','science03_past_begin_cache20.f90',
            'audit_science03_past_begin_cache20.py','seal_science03_past_begin_cache20.py'):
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
        (RECORD/'SCIENCE03_PAST_BEGIN_CACHE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
