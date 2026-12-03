"""Seal integrated paid historical-reference memo and exact native controls."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'current-reference-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_CURRENT_REFERENCE_INTEGRATED_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_CURRENT_REFERENCE_GUARDS_EVIDENCE.zip')
        audit=load(RAW/'audit.json');assert audit['status'].startswith('CURRENT_REFERENCE_RECEIPT_COUPLED_PHYSICAL_NATIVE_GUARDS')
        for opt in ('O0','O2'):
            build(load(RAW/(opt+'-build.json')),'uniform20/'+opt)
            build(load(PREVIOUS.parent/'current-reference-integrated19'/(opt+'-build.json')),'uniform19/'+opt)
            for kind in ('static-cold','grown-cold','phase-retry','sixth-retry'):
                build(load(RAW/kind/(opt+'-build.json')),kind+'/'+opt)
            cache=PREVIOUS.parent/'fmr-owned-material'/(opt+'-dependency-build.json')
            b=load(cache);assert b['complete'] and len(b['objects'])==194
            build(b,'FMR/'+opt);add('FMR/'+opt+'/build.json',cache)
            add('FMR/'+opt+'/prepare.log',RAW/(opt+'-FMR-prepare.log'))
            add('FMR/'+opt+'/unused-initial-prepare.log',PREVIOUS.parent/'current-reference-receipt20'/(opt+'-FMR-prepare.log'))
            active=load(RAW/'active-control'/(opt+'-result.json'));add('active/'+opt+'/exe',active['executable'],active['executable_sha256'])
            point=load(PREVIOUS.parent/'current-reference-points20'/(opt+'-result.json'))
            build(dict(objects=point['reused_objects']),'points/'+opt)
            for key in ('source','object','executable'):add('points/'+opt+'/'+key,point[key],point[key+'_sha256'])
            old=load(PREVIOUS.parent/'current-reference-points20/before-glue-controls'/(opt+'-result.json'))
            for key in ('object','executable'):add('points/first/'+opt+'/'+key,old[key],old[key+'_sha256'])
            add('points/first/source',PREVIOUS.parent/'current-reference-points20/before-glue-controls/science03_current_reference_points20.f90',old['source_sha256'])
            unit=load(PREVIOUS.parent/'current-reference-receipt20'/(opt+'-result.json'))
            build(dict(objects=unit['reused_objects']),'unit/'+opt)
            for key in ('source','object','executable','receipt_source','receipt_object'):add('unit/'+opt+'/'+key,unit[key],unit[key+'_sha256'])
        tree(RAW,'raw/integrated20')
        for root,label in [('current-reference-integrated19','integrated19'),('current-reference-points20','points'),('current-reference-receipt20','unit')]:
            tree(PREVIOUS.parent/root,'raw/'+label)
        result=dict(status='DEFAULT_OFF_OPAQUE_CURRENT_REFERENCE_BATCH_INTEGRATED_PHYSICAL_NATIVE_ROLLBACK_AND_DIRECT_ACCEPTED_RETRY_QUALIFIED',source_parent='4ef12aebf3',audit=audit,
            implementation='Optional builder path calls original fresh history-reference queries for every active node, atomically publishes all values plus one opaque exact batch snapshot and retains actualmaximumreferenceerror. Original absent/unsupported path remains, with alreadypaid work retained. GP optionally consumes its node once after fullhistory/config/query/tolerance/indices/prefixbinding; on mismatch it retains bindingwork and originalfreshfallback, onbudgetexhaustionrefuses. Provider keeps batch local to one actual evaluate_candidate call and advances charged prefix only between nodes. Current flux/head/water and physical integrals are never cached. All remaining source/contact/derivative/closure/mass/phase/nativeguards unchanged; defaultOFF and no codec/payloadchange.',
            preparation='Final full194-source checked/trappedO0/plainO2ABI verified against actual source/object/module/compilerbytes. Initial completed preparation preceded review finding that the new branch needed to propagate existing maximum_reference_error diagnostic; no model ran from that intermediate build. Final corrected ABI rebuilt before all model qualification. Compilerprepseparately bounded60seconds forlargeexistingbackend and20seconds otherwise; everymodelroute20seconds. An initial unit compile used FMR-only closure and lacked nativecodec adapter modules; corrected unit imports the fully verified native-cold closure. Failed compiler receipts retained, no physical result from those failures.',
            outcomes=audit['proof'],improvement=audit['improvement'],limitations=audit['limitations'],
            next='Read-only targeted ordinary source/iteration cost at the same actual sixthfullproposal/fifthaccepted owner, now with working fresh-reference handoff. Distinguish remaining immutable-prefix construction/reference/slope cost from current contact quadrature and actual coupled progress. Choose further derived structural reuse only from measured evidence; no capraise/reset, Jacobianrepair, alternatephysics or broadcampaign. Preserve original uniform32 endpoint qualification as open; a successful smaller retry is not time/historyconvergence.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_CURRENT_REFERENCE_INTEGRATED_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_current_reference_points20.py','science03_current_reference_points20.f90',
            'run_science03_current_reference_receipt20.py','science03_current_reference_receipt20.f90',
            'audit_science03_current_reference_integrated20.py','seal_science03_current_reference_integrated20.py'):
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
        (RECORD/'SCIENCE03_CURRENT_REFERENCE_INTEGRATED_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
