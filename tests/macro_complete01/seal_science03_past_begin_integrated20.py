"""Seal integrated paid historical-reference memo and exact native controls."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'past-begin-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_PAST_BEGIN_INTEGRATED_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_PAST_BEGIN_CACHE_EVIDENCE.zip')
        audit=load(RAW/'audit.json');assert audit['status'].startswith('PAID_PAST_BEGIN_MEMO_COUPLED_EQUIVALENCE')
        for opt in ('O0','O2'):
            build(load(RAW/(opt+'-build.json')),'uniform20/'+opt)
            build(load(PREVIOUS.parent/'past-begin-integrated19'/(opt+'-build.json')),'uniform19/'+opt)
            for kind in ('static-cold','grown-cold','phase-retry'):
                build(load(RAW/kind/(opt+'-build.json')),kind+'/'+opt)
            cache=PREVIOUS.parent/'fmr-owned-material'/(opt+'-dependency-build.json')
            b=load(cache);assert b['complete'] and len(b['objects'])==193
            build(b,'FMR/'+opt);add('FMR/'+opt+'/build.json',cache)
            add('FMR/'+opt+'/prepare.log',PREVIOUS.parent/'past-begin-cache20'/(opt+'-FMR-prepare.log'))
            active=load(RAW/'active-control'/(opt+'-result.json'))
            add('active/'+opt+'/exe',active['executable'],active['executable_sha256'])
            point=load(PREVIOUS.parent/'past-begin-points20'/(opt+'-result.json'))
            build(dict(objects=point['reused_objects']),'points/'+opt)
            for key in ('source','object','executable'):add('points/'+opt+'/'+key,point[key],point[key+'_sha256'])
        tree(RAW,'raw/integrated20')
        tree(PREVIOUS.parent/'past-begin-integrated19','raw/integrated19')
        tree(PREVIOUS.parent/'past-begin-points20','raw/points')
        result=dict(status='DEFAULT_OFF_PAID_PAST_BEGIN_MEMO_INTEGRATED_AND_SELECTED_NATIVE_PHYSICAL_GUARDS_QUALIFIED_TIME_CONVERGENCE_OPEN',
            source_parent='9f98983a5e',audit=audit,
            implementation='Opaque node-local past-begin memo is solver scratch for one physical proposal, constructed only for nodes with actual old grown supports. Original coarse-old-support refinement optionally uses a paid all-bound batch. A miss evaluates the original source on the actual candidate, a hit supplies only historical reference/error. No current source, flux, trial state, head or stock is cached. Unsupported/binding mismatch uses original fresh path retaining paid work; budget exhaustion refuses. All original current-reference, physical support, derivative/source uncertainty, closure, same-state, mass, phase and owner gates remain. No physical law, default selection, accepted payload or native codec change.',
            dependency='Fresh O0checked/trapped and O2 full ABI closure has193 actual source/object/module entries including the memo module; every byte and compiler identity verified. Compiler preparation is separate from model calls; bounded60seconds for the existing large backend,20seconds for other compilation and every model route. Existing build parents reused outside OneDrive; no full extra checkout.',
            qualification='Same original32nominal2^-20proposals accept5 rather than4, then genuinely refuse sixth full proposal at20001actualwork. Work9215,10369,14334,16664,18905,20001; first attempt pays68extra cache overhead. First4accepted owners unchanged, new fifthowner b6b85b0ef0bc1b4f1d2f30a86f83669387b09e3facc8658c0a9a8788fd63c2ec. Separate-process own reader, all before/aftertrial packets, refusal owner and O0/O2exact. All27completed full/fine intervals pass independent Decimal80 retention+macrostock inventory.16stepnominal2^-19route reaches identical endpoint/finalSHA20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72. Static/grown native baselines, original real phase refusal/rollback/directretry, activephysicalframes and macro-free controls preserved. Legitimate work counter changes recorded.',
            source_equivalence='At the actual new fifth full/fine1/fine2 logged native endpoints, original GP without optional cache versus fresh and warm cache matches all13physical source fields bitforbit and actual nativeJ. Fine2 context is built from logged fine1 with the original native builder, not a separately serialized midcheckpoint. Total10604diagnosticwork. Independent Decimal100 causal past-reference qualification remains in accepted prior contract. No new independent full-flux oracle or formal IEEE/all-quadrature certificate claimed.',
            limitations='No32-stependpoint/contactevent/historyconvergence;16stepclosure still outside continuum benchmark. Fixed two-cell native family is not full process/options/topology/dynamicgeometry/grid or application qualification. Original day66rootUNKNOWN, RouteC, no original field period launched and no migration completion claim.',
            next='Read-only targeted ordinary source/iteration cost diagnosis at the exact new fifthaccepted owner and sixth original proposal. Separate construction, current reference and pastsupport cost before choosing any further derived change. Preserve all physical/uncertainty/budget gates; no capraise, reset, new Jacobian repair or broadcampaign.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_PAST_BEGIN_INTEGRATED_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_past_begin_points20.py','science03_past_begin_points20.f90',
            'audit_science03_past_begin_integrated20.py','seal_science03_past_begin_integrated20.py',
            'run_science03_time_refine.py','run_science03_refine_retry.py'):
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
        (RECORD/'SCIENCE03_PAST_BEGIN_INTEGRATED_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
