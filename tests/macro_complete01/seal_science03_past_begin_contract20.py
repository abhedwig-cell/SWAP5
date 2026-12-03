"""Seal actual ordinary cost, exact native owner and immutable past-reference contract."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'past-begin-contract20';PARENT=PREVIOUS.parent/'time-refine20'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_PAST_BEGIN_CONTRACT_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_GLOBAL_REFINE20_EVIDENCE.zip')
        profiles={}
        for opt in ('O0','O2'):
            audit=load(RAW/(opt+'-audit.json'));assert audit['measured']['past_query_work']==3744
            assert audit['measured']['successful_same_state_source_calls']==12
            native=load(RAW/(opt+'-result.json'));assert native['native']['returncode']==0 and native['native']['seconds']<20
            for key in ('source','object','executable'):add('native/'+opt+'/'+key,native[key],native[key+'_sha256'])
            for e in native['reused_objects']:
                add_source('reused/source/'+e['source_sha256']+'/'+e['source'],e['source'],e['source_sha256'])
                add('reused/object/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
                for path,digest in e['modules'].items():add('reused/modules/'+opt+'/'+Path(path).name,path,digest)
            cost=load(PARENT/(opt+'-ordinary-cost.json'));assert cost['public_modules_exact'] and cost['diagnostics_only']
            for e in cost['replacements']:
                for key in ('source','object'):add('diagnostic/'+opt+'/'+Path(e[key]).name,e[key],e[key+'_sha256'])
            add('diagnostic/'+opt+'/exe',cost['executable'],cost['executable_sha256'])
            add('diagnostic/'+opt+'/result.json',PARENT/(opt+'-ordinary-cost.json'));tree(Path(cost['folder']),'raw/'+opt+'/diagnostic')
            profiles[opt]=audit
        for key in ('packets','measured','independent'):assert profiles['O0'][key]==profiles['O2'][key]
        tree(RAW,'raw/prefix-contract')
        result=dict(status='ORDINARY_FIFTH_PROPOSAL_COST_LOCALIZED_IMMUTABLE_PAST_BEGIN_REFERENCE_CONTRACT_NATIVE_AND_INDEPENDENT_QUALIFIED_PLAN_IMPLEMENTATION_PENDING',
            source_parent='3abfbcbdb3',profiles=profiles,
            measurement='Private body-only source/provider logging preserves exact public modules, original native physical stdout, all accepted/before-after/refusal owners and separate own reader. Fifth full uniform20attempt spends4282arrival-preflight work, leaving15718forordinarysolver. Current prefix cachepreparation502andworkspaceconfiguration540.12same-state sourcecalls cost1110or1152each; all succeed. Eight identical past-begin reference/error pairs are recalculated12times:96queries,3744actualwork. Final13thcandidatebuilder genuinely exhausts atprovider15719/global20001beforeanotherGPsource. No failed source law/root or Jacobian-defect claim.',
            native='Exact original8-grown full S5owner b295c0f2... decoded/read-write bitexact before macro/matrix extraction. Existing original candidatebuilder creates3controlled admissible UNSAT tails (not solved hydraulic trials) with different currenttheta. All24past queries retain exactly the accepted-prefix reference/error words. Original accepted querycostsum304versus312extendedquerycost per sourcecall; one extra currentvalidationframe explainsworkdifference.1640aggregate native source/candidate/initialization work, O0/O2exact, all native calls below20seconds. Original acceptedauthority remains unchanged.',
            derivation='For valid fixed-totalgeometry and query_day<=accepted_day, a valid appended frame beginning ataccepted_day adds no source contribution. It still participates in complete validation. Constant-geometry direct-root pieces, contribution order,npiecesandpositive pair sum/errorallowance remain identical. nfonlychanges source_tolerance, which is not read by the constantgeometry contribution branch. Exact original function/source identity plus independent Decimal100 evaluation of all8historicalsourcepoints within their nativeerrorallowances qualify this limited theorem. Variablegeometry, drying, epoch/lineage/config/rule changes, reordered/missingprefixframes or invalidtails are outside it.',
            proposed_minimum='Add an opaque immutable past-begin reference plan to the existing owned solver workspace, derivedfromexactacceptedowner/config/node/frameindices and paid once. Candidatebinding must validate exact oldprefix, sourceconfigurationandidentities, activation,revision,referencevolume,clock/horizon/indicesandlegal fixedgeometrytail before lookup. Payactualbinding/lookupwork. Reuse reference/erroronly; freshTcurrent, physical old/young support integration,trialflux/head/stock and final same-state/source/error/mass/phase/nativeownership guards remain. No accepted/nativecodec field or cross-proposal budget/cache sharing. Unsupported cases stay UNKNOWN/fullpaidfallback orrefuse. Require explicit wrongbinding/budget/rollback/restart/directcontrols before integration.',
            next='Implement and unit-qualify only this derived immutable reference plan in the existing source/solver architecture. Test wrong prefix/config/tail and true work refusal before the same original fifth fullattempt and32steprequestedroute underunchanged20k/64/256/20seconds. Do not repair a new Jacobian, alter physics/quadratures/tolerances or start a broad campaign.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_PAST_BEGIN_CONTRACT_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_ordinary_cost20.py','run_science03_past_begin_contract20.py',
            'science03_past_begin_contract20.f90','audit_science03_past_begin_contract20.py','seal_science03_past_begin_contract20.py'):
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
        (RECORD/'SCIENCE03_PAST_BEGIN_CONTRACT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
