"""Seal standalone fresh current-reference batch unit and binding guards."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'current-reference-receipt20';PARENT=PREVIOUS.parent/'past-begin-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_CURRENT_REFERENCE_GUARDS_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_CURRENT_REFERENCE_RECEIPT_EVIDENCE.zip')
        profiles={}
        for opt in ('O0','O2'):
            r=load(RAW/(opt+'-result.json'));n=r['native'];assert n['returncode']==0 and n['seconds']<20
            lines=[t.split() for t in n['stdout'].splitlines()]
            cases=[list(map(int,t[1:])) for t in lines if t[0]=='CURRENT_RECEIPT_CASE']
            assert [t[:3] for t in cases]==[[1,112,27],[2,112,27],[3,123,29]]
            final=list(map(int,next(t[1:] for t in lines if t[0]=='CURRENT_RECEIPT_UNIT_PASS')));assert final==[12171,32] and any(t[0]=='CURRENT_RECEIPT_EXTRA_GUARDS_PASS' for t in lines)
            old=load(PREVIOUS.parent/'past-begin-points20'/(opt+'-result.json'))
            physical=lambda text:[t for t in text.splitlines() if t.startswith('PAST_POINT_PHYSICS')]
            assert physical(n['stdout'])==physical(old['native']['stdout'])
            for k in ('owner-roundtrip.bin','prefix-macro.bin','prefix-matrix.bin'):
                assert Path(r['folder'],k).read_bytes()==Path(old['folder'],k).read_bytes()
            profiles[opt]=dict(cases=cases,aggregate_unit_work=12171,wrong_bindings=32,physical=physical(n['stdout']),native_seconds=n['seconds'])
        for k in ('cases','aggregate_unit_work','wrong_bindings','physical'):assert profiles['O0'][k]==profiles['O2'][k]
        # Every completed initial/final unit has unique object/executable paths.
        for record in RAW.glob('O*-native*/result.json'):
            r=load(record);opt=record.parent.name[:2];label=record.parent.name
            build(dict(objects=r['reused_objects']),'reused/'+opt)
            for key in ('object','executable','receipt_object'):add('unit/'+label+'/'+key,r[key],r[key+'_sha256'])
            add_source('unit/'+label+'/source','tests/macro_complete01/science03_current_reference_receipt20.f90',r['source_sha256'])
            add_source('unit/'+label+'/receipt_source','src/process/macropore/mod_macropore_current_reference_receipt.f90',r['receipt_source_sha256'])
            for p in Path(r['receipt_object']).parent.glob('*.mod'):add('unit/'+label+'/modules/'+p.name,p)
        tree(RAW,'raw')
        result=dict(status='OPAQUE_FRESH_CURRENT_REFERENCE_BATCH_IMPLEMENTED_STANDALONE_UNIT_QUALIFIED_COUPLED_INTEGRATION_PENDING',
            source_parent='c029a6f9d4',profiles=profiles,
            implementation='New module is not yet wired to any production or experimental caller. One opaque temporary batch stores one complete expected history snapshot, exact source configuration, per-node indices and actual original raw source results. All active source queries complete before any reference publication or receipt is returned; failed source/budget leaves input history exact. Binding charges all snapshot records and requires exact full history bit comparison, config, query/tolerance/node/indices and paid prefix. Node result consumes once; wrongbinding invalidates batch. Explicit paid between-node advancement gives no work credit. No accepted/native fields, current flux/head/stock caching or source approximation.',
            qualification='Three actual original fifth-full/fine1/fine2 reconstructed source contexts retain exact reference/error bits and all13originalGPphysical fields.32wrong bindings exercise identities, lineage/revision/epoch/M/commonreference, sourceframes,9configarrays, wrongnode/indices/day/tolerance/paidprefix/schema/closedhistory. Consumed receipt refuses replay; constructor/consumer limits one below measured truly refuse; failed constructor publishes no partial reference. Two-active original initial raw history mints bothactualqueries before firstconsume; bothnodevalues/errorbits exact tooriginalfreshqueries, with explicitlypaid3diagnosticstages and1advance between consumers.12171aggregate diagnosticwork, O0checked/trapped/plainO2stdout exact, eachnativecall below20seconds. No coupled saving/admission or full32stepcompletion claim.',
            provenance='Initial probe compile lacked the history type import; compiler failure receipt retained, no model ran from that compile. Initial passing unit binaries plus exact module source before the added absolute-prefix argument guard remain at unique paths, with original hashes verified. Final unit binaries use guarded source and remain separately preserved. No accepted scientific source/owner overwritten.',
            remaining='Additional emptyreceipt,badadvanceprefix,zero-remainingconstructor/consumer/advance,wrongconfigrank2shape,andactualsecondsourcefailureafterfirstsuccess all pass. Full source failures and zero budgets leave history unchanged. Zero remaining explicitly consumes one failing workunit, invalidates receipt and reportsstatus2. No partial values or work credits. Next optional builder and GP hooks must preserve original fresh fallback and all source/contact/head/stock/phase/mass/native gates. Rebuild full affected ABI, qualify sameoriginal32and16stepcontexts plus native/rollback/retry/active/macrofree under unchanged20k/64/256/20seconds. No prediction that this will complete the route.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_CURRENT_REFERENCE_GUARDS_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_current_reference_receipt20.py','science03_current_reference_receipt20.f90','seal_science03_current_reference_guards20.py'):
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
        (RECORD/'SCIENCE03_CURRENT_REFERENCE_GUARDS_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
