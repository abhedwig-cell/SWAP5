"""Preserve one predeclared finer uniform native refusal and exact owned prefix."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'time-refine20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_GLOBAL_REFINE20_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_LOCATOR_INTEGRATED_EVIDENCE.zip')
        audit=load(RAW/'audit.json');assert audit['status'].startswith('PREDECLARED_UNIFORM20')
        for opt in ('O0','O2'):
            build(load(RAW/(opt+'-build.json')),'uniform/'+opt)
            r=load(RAW/(opt+'-result.json'));assert r['steps']==32 and all(x['returncode']!=0 and x['seconds']<20 for x in r['runs'])
            assert audit['profiles'][opt]['work']==[9147,10771,15766,19686,20001]
            assert len(audit['profiles'][opt]['inventory'])==21
        assert audit['profiles']['O0']['files']==audit['profiles']['O2']['files']
        tree(RAW,'raw')
        result=dict(status='UNIFORM20_FIXED_ENDPOINT_QUALIFICATION_GENUINELY_WORK_REFUSED_FOUR_ACCEPTS_AND_OWN_ROLLBACK_EXACT',
            source_parent='f6f3860b45',audit=audit,
            experiment='One predeclared halving of the successfully qualified original16step nominal2^-19trajectory: request32uniform2^-20proposals to the same fixed1+2^-15endpoint, with identical frozen physical input and currentexperimental operator. Eachchecked/trappedO0/plainO2has own separate-process reader from its own first accepted checkpoint. Both accept4and genuinely refuse fifth full proposal at20001ordinary material work before any contact event is reached. Refusal ownerb295c0f2ba79de5ab62e02fa9f7c12ae2170d93863e5f73fbec1de67bb22a48cexactO0/O2andreader. No smaller/larger retry campaign, solverchange, capreset or relaxed gate.',
            independent='All21completed physical proposal intervals pass separate Decimal80matrix retention increment plus actual macro stocks minus exact external inventory. Everybefore/aftertrialowner exact and no refused candidate exposed. The8fine-half-grown-frame prefix has a different exact physical state/history from earlier meshes at the same clock; it must not be interchanged with the globally finer19or earliermixedcontext. No completed32stependpoint,eventclosuretime,historyconvergence,rootnonexistenceorJacobiandefectclaim.',
            next='Read-only targeted ordinary source/iteration cost diagnosis on the fifth original proposal and its exact8-grownowner. Distinguish construction, repeated immutable past birth-reference evaluations, physical support integration and trial-state work before any minimal immutable-prefix plan. Keep source/uncertainty/owner/phase/mass/budget semantics unchanged. Do not repair a new Jacobian, raise20k/64/256/20seconds or start a broad campaign.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_GLOBAL_REFINE20_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_time_refine.py','science03_time_refine20_probe.f90','audit_science03_global_refine20.py','seal_science03_global_refine20.py'):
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
        (RECORD/'SCIENCE03_GLOBAL_REFINE20_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
