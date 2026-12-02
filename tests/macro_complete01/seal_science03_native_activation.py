"""Focused first release checkpoint; shared ABI/follow-up admission stays pending."""
import hashlib
import json
import struct
import sys
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_release_material import RAW


def load(p):return json.loads(Path(p).read_text())


def run():
    paths={};sources=set();results={};seconds=[];residuals=[]
    def add_path(label,p,digest=None):
        if digest is not None:assert sha(p)==digest,p
        paths[label]=Path(p)
    for opt in ('O0','O2'):
        b=load(RAW/(opt+'-build.json'));assert b['complete'] and len(b['objects'])==36
        assert b['compiler_sha256']==sha(COMPILER)
        for e in b['objects']:
            p=REPO/e['source'];assert sha(p)==e['source_sha256'];sources.add(p)
            add_path('objects/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
        root=Path(b['executable']).parent
        for name,digest in b['modules'].items():add_path('modules/'+opt+'/'+name,root/name,digest)
        add_path('native/'+opt+'.exe',b['executable'],b['executable_sha256'])
        qb=load(RAW/(opt+'-oracle-build.json'));add_path('native/'+opt+'-oracle.exe',qb['executable'],qb['executable_sha256'])
        for label,digest in qb['source_sha256'].items():assert sha(REPO/label)==digest;sources.add(REPO/label)
        for law in (0,1):
            r=load(RAW/(opt+f'-law{law}-result.json'));results[opt,law]=r
            assert r['status']=='REAL_NATIVE_FIRST_RELEASE_AND_INDEPENDENT_SOURCE_CELL_INVENTORY_PASS'
            assert r['native']['returncode']==0;seconds.append(r['native']['seconds'])
            text=r['native']['stdout'];assert 'ACTIVATION_CONTROLS_PASS' in text and 'ACTIVATION_BOUNDARY_PUBLICATION_REFUSAL_PASS' in text
            tokens={l.split()[0]:l.split()[1:] for l in text.splitlines() if l.strip()}
            assert tokens['ACTIVATION_CONTROLS_PASS']==['6','2']
            assert tokens['SAT_BOUNDARY_EQUILIBRIUM'][:3]==['T','F','164']
            assert tokens['RELEASE_STATUS'][:3]==['T','T','4914']
            assert tokens['RELEASE_RETRY_PASS']==['4913','4227']
            assert tokens['RELEASE_FOLLOW'][:2]==['F','132']
            diag=tokens['RELEASE_FOLLOW_DIAG'];assert diag[:2]==['F','38'] and D(diag[2])<0<D(diag[3])
            residuals.extend(map(D,r['independent_cell_residual_cm']+[r['independent_macro_residual_cm'],r['independent_inventory_cm']]))
    for law in (0,1):
        for key in ('state','macro_heads','independent_real128','independent_cell_residual_cm','independent_macro_residual_cm'):
            assert results['O0',law][key]==results['O2',law][key]
        assert results['O0',law]['native']['stdout']==results['O2',law]['native']['stdout']
    assert results['O0',0]['state']==results['O0',1]['state']
    assert max(map(abs,residuals))<D('2e-15') and max(seconds)<20
    negative=RAW/'oracle-initial-resolution-control';nb=load(negative/'build.json')
    add_path('negative/initial-oracle.exe',negative/'oracle.exe',nb['executable_sha256'])
    assert sha(negative/'oracle.f90')==nb['source_sha256']['tests/macro_complete01/science03_inherited_flux_oracle.f90']
    for law in (0,1):
        r=load(negative/f'law{law}-oracle-native.json');assert r['returncode']!=0 and 'young quadrature unresolved' in r['stderr']
    q=dict(status='FOCUSED_NATIVE_FIRST_RELEASE_PASSED_FOLLOW_AND_SHARED_ABI_PENDING',
        source_checkpoint='5260ae8a377a9585813eba143e8bae7d0b47f2ca',contract='SCIENCE03_NATIVE_ACTIVATION_CONTRACT.json',
        implemented='Trial-only absorption opening preserves stocks/physical frames/closed counters and chooses a fresh positive ID at actual h0/theta_s. Bind empty prefix to actual outer theta_s; append first real active frame. Exact Phi0/Darcy boundary extension is provisional and cannot publish a fresh SAT activation. SAT tangents at h0 perturb on the SAT side. Existing native provider tries ordinarySAT then one release branch only after a real saturated-phase-boundary refusal, with one combined work budget.',
        context='Same declared two1cm cells, original layer1 hydraulic tuples, C.05each, W.04/.05, P1. Known prescribed forcing switch from a common h0/theta_s boundary: macro input1, top matrix flux.0384-.95+1e-4, bottom-.95-.156-1e-4. Earlier positive closed absorption history retained. No inferred interior event or original field state.',
        focused_tests='O0/O2 and Youngs/Ernst actual native first step. Opening6work with genuine limit5 atomic refusal; wrong pressure/moisture boundary refuses. Missing/nonzero outer seed refuses; actual zero-seed prefix2work. Stationary h0 SAT equilibrium remains SAT164work. Provisional positive activation at a SAT endpoint cannot publish. Coupled release4914work, real cap4913refusal, unchanged accepted owner/closedT, smaller retry4227work exact to fresh direct retry.',
        independent='Actual original native soil tuple equality. Independentreal128 initial max breakpoint integration and young-age integral with first-frame T(f)=T_end*f^(alpha+1.5). Composite positiveGauss8/16 refines within unchanged256panels/20000work/64root caps until the pre-existing1e-24source agreement criterion. First unrefined oracle refusal is retained. Native source and each matrix/macro/combined inventory independently checked; observed values are not a full IEEE/quadrature/global-root proof.',
        maximum_independent_residual_cm=str(max(map(abs,residuals))),maximum_native_route_seconds=max(seconds),
        follow='Actual own next step refuses after132work. A separately reconstructed same-state first-rate candidate shows old-Darcy margin-3.04181345454481088e-6 while current-young derivative margin+7.34486553581374349e-6. The existing diagnostic name young-derivative-bound masks this old-support proof failure. Previously grown contact requires its own pointwise max integral; no continuation or full cold FMR phase admission is claimed.',
        dependency_status='PENDING: changed shared prefix/candidate/provider interfaces and new core epoch dependency require fresh full FMR ABI/preservation qualification after the old-grown source treatment is stable. Existing historical qualification archives remain bound to their older postimages. No green inheritance or current full-application claim.',
        next='Integrate past-grown cohort Phi/Darcy maxima on their actual birth intervals. For old frame velocityv and ageu=sqrt(now-birth), excess=v*int max(A*(d+Tnow-Tbirth)^alpha-2u*D*(Hp-h-w_end+v*(u^2-age_end)),0)du. Bound Tbirth derivative over each interval before asserting a monotone cut; enforce64iterations/256panels/20000shared actual work. First reactivation frame has exact Tbirth=T_first_end*f^(alpha+1.5). Then retry this actual own follow-up and complete shared native/FMR/rollback/file-restart preservation before mixed phases/full applications.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    out=RECORD/'SCIENCE03_NATIVE_ACTIVATION_PROGRESS.json';out.write_text(json.dumps(q,indent=2)+'\n')
    contract=load(RECORD/q['contract']);contract['status']=q['status'];(RECORD/q['contract']).write_text(json.dumps(contract,indent=2)+'\n')
    files=[];blobs={}
    def add(label,p):
        data=Path(p).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,sha256=digest,bytes=len(data),member=member));blobs[member]=data
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for label,p in paths.items():add(label,p)
    for p in sorted(sources):add('source/'+p.relative_to(REPO).as_posix(),p)
    for name in ('run_science03_release_material.py','run_science03_saturated_material.py',Path(__file__).name):
        add('source/tests/macro_complete01/'+name,REPO/'tests/macro_complete01'/name)
    for name in (out.name,q['contract']):add('records/'+name,RECORD/name)
    archive=RECORD/'SCIENCE03_NATIVE_ACTIVATION_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,scope=q['status']),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in files:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    p=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),blobs=len(blobs),
        all_logical_members_read_and_hash_verified=True,scope=q['status'])
    (RECORD/'SCIENCE03_NATIVE_ACTIVATION_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
    s=load(RECORD/'STATUS.json');s['stage']=q['status'];s['current_hypothesis']=q['implemented']+' '+q['follow']
    s['next_action']=q['next'];s['science03']['native_activation_progress']=out.name
    s['science03']['native_activation_preservation']='SCIENCE03_NATIVE_ACTIVATION_PRESERVATION.json'
    s['interfaces_changed'].append('Trial-only raw-history absorption opening, explicit outer theta seed for empty prefix, first active-frame/boundary-trial construction, SAT-side boundary tangent and single shared-budget release fallback. Fresh SAT activation publication refused; full shared ABI qualification pending.')
    (RECORD/'STATUS.json').write_text(json.dumps(s,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_independent_residual_cm','maximum_native_route_seconds')}));print(json.dumps(p))


def capsule_extension():
    prior=load(RECORD/'SCIENCE03_NATIVE_ACTIVATION_PRESERVATION.json')
    old_archive=RECORD/prior['archive'];assert sha(old_archive)==prior['sha256']
    files=[];blobs={};sources=set();artifacts={};reports={}
    with zipfile.ZipFile(old_archive) as old:
        rows=json.loads(old.read('MANIFEST.json'))['files'];by_path={r['path']:r for r in rows}
        external={r['sha256']:r for r in rows};verified=set()
        def add(label,p):
            data=Path(p).read_bytes();digest=hashlib.sha256(data).hexdigest();r=dict(path=label,sha256=digest,bytes=len(data))
            if digest in external:
                previous=external[digest]
                if digest not in verified:assert old.read(previous['member'])==data;verified.add(digest)
                r.update(archive=old_archive.name,member=previous['member'])
            else:r['member']='blobs/'+digest;blobs[r['member']]=data
            files.append(r)
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));assert b['complete']
            for e in b['objects']:
                source=REPO/e['source'];assert sha(source)==e['source_sha256'];sources.add(source)
                if e['source'].startswith('src/'):
                    assert by_path['source/'+e['source']]['sha256']==e['source_sha256'],'Physical production postimage changed'
                assert sha(e['object'])==e['object_sha256'];artifacts['objects/'+opt+'/'+Path(e['object']).name]=Path(e['object'])
            assert sha(b['executable'])==b['executable_sha256'];artifacts['native/'+opt+'.exe']=Path(b['executable'])
            for name,digest in b['modules'].items():
                p=Path(b['executable']).parent/name;assert sha(p)==digest;artifacts['modules/'+opt+'/'+name]=p
            for law in (0,1):
                r=load(RAW/(opt+f'-law{law}-result.json'));reports[opt,law]=r
                previous=json.loads(old.read(by_path['raw/'+opt+f'-law{law}-result.json']['member']))
                assert r['state']==previous['state'] and r['native']['stdout']==previous['native']['stdout']
                for suffix,row in r['capsules'].items():
                    assert sha(row['path'])==row['sha256'];add('capsules/'+opt+f'/law{law}'+suffix,row['path'])
                data=Path(r['capsules']['.matrix.bin']['path']).read_bytes()
                magic,parameter,*values=struct.unpack('<8sq9d',data)
                assert magic==b'S3REL001' and parameter==5050303+law
                assert [v.hex() for v in values[3:7]]==[float(v).hex() for v in r['state'][:4]]
                for suffix in ('.macro.bin','.initial-macro.bin'):
                    data=Path(r['capsules'][suffix]['path']).read_bytes();assert len(data)%8==0
                    assert struct.unpack_from('<2q',data)==(0x53354D4857303031,2)
        assert len({r['capsules']['.macro.bin']['sha256'] for r in reports.values()})==1
        assert len({r['capsules']['.initial-macro.bin']['sha256'] for r in reports.values()})==1
        for law in (0,1):assert reports['O0',law]['capsules']['.matrix.bin']['sha256']==reports['O2',law]['capsules']['.matrix.bin']['sha256']
        q=dict(status='ACTUAL_FIRST_RELEASE_COMPONENT_AND_OUTER_WATER_CAPSULE_BYTES_PRESERVED',
            prior_evidence=prior,production_postimage_exact_to_focused_archive=True,
            scope='Observer extension only. Complete actual initial inactive macro and accepted release macro component word bytes, plus actual parameterID/dt/boundaries/matrix heads/theta/pond/GWL. Native component decoder roundtrip asserts all macro values exact. Matrix observer headerS3REL001 independently checked. This is a scientific state capture, not a new whole-FMR restart adapter or a successful phase continuation.',
            O0_O2_components_exact=True,Youngs_Ernst_macro_components_exact=True,
            matrix_parameter_identity_retained=True,first_release_numeric_results_exact_to_prior=True,
            follow_and_shared_ABI='PENDING as in SCIENCE03_NATIVE_ACTIVATION_PROGRESS.json',
            capsules={opt+f'-law{law}':r['capsules'] for (opt,law),r in reports.items()},full_macro_goal_achieved=False)
        out=RECORD/'SCIENCE03_NATIVE_ACTIVATION_CAPSULES.json';out.write_text(json.dumps(q,indent=2)+'\n')
        for label,p in artifacts.items():add(label,p)
        for p in sorted(sources):add('source/'+p.relative_to(REPO).as_posix(),p)
        for p in sorted(RAW.glob('*.json')):add('raw/'+p.name,p)
        for name in ('run_science03_release_material.py',Path(__file__).name):add('source/tests/macro_complete01/'+name,REPO/'tests/macro_complete01'/name)
        add('records/'+out.name,out)
        archive=RECORD/'SCIENCE03_NATIVE_ACTIVATION_CAPSULE_EVIDENCE.zip'
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
            for member,data in blobs.items():z.writestr(member,data)
        with zipfile.ZipFile(archive) as z:
            for row in files:
                data=(old if 'archive' in row else z).read(row['member'])
                assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),new_blobs=len(blobs),
        all_logical_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_NATIVE_ACTIVATION_CAPSULE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    s=load(RECORD/'STATUS.json');s['science03']['native_activation_capsules']=out.name
    s['science03']['native_activation_capsule_preservation']='SCIENCE03_NATIVE_ACTIVATION_CAPSULE_PRESERVATION.json'
    (RECORD/'STATUS.json').write_text(json.dumps(s,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','O0_O2_components_exact','first_release_numeric_results_exact_to_prior')}));print(json.dumps(receipt))


if __name__=='__main__':
    capsule_extension() if len(sys.argv)>1 and sys.argv[1]=='capsules' else run()
