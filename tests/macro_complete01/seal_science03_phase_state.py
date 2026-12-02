"""Preserve schema2 closure, inactive transport and actual rebuilt ABI regressions."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_phase_state import RAW,PREVIOUS,HERE
from run_science03_cold_material import RAW as COLD

def load(p):return json.loads(Path(p).read_text())

def run():
    artifacts={};sources=set();unit={};cold={};phase={};model_seconds=[];compilation=[]
    def source_map(mapping):
        for label,digest in mapping.items():
            path=Path(label) if Path(label).is_absolute() else REPO/label
            assert sha(path)==digest; sources.add(path)
    def artifact(label,path,digest):
        assert sha(path)==digest;artifacts[label]=Path(path)
    for opt in ('O0','O2'):
        b=load(RAW/(opt+'-build.json'));r=load(RAW/(opt+'-result.json'));unit[opt]=r
        assert b['recipe']['returncode']==0 and r['native']['returncode']==0
        assert r['native']['stdout'].split()[:4]==['NATIVE_PHASE_STATE_PASS','14','13','14']
        source_map(b['source_sha256']);artifact('native/'+opt+'-phase.exe',b['executable'],b['executable_sha256'])
        for name,row in r['capsules'].items():artifact('capsules/'+opt+'/'+name,row['path'],row['sha256'])
        for kind in ('legacy-reader','legacy-full-reader'):
            old=load(RAW/(opt+'-'+kind+'.json'));artifact('native/'+opt+'-'+kind+'.exe',old['executable'],old['executable_sha256'])
            if kind=='legacy-reader':
                assert len(old['runs'])==4 and all(v['native']['returncode']==0 for v in old['runs'])
                source_map(old['source_sha256'])
            else:assert old['native']['returncode']==0
        summary=load(RAW/'active-regression'/(opt+'-summary.json'));assert summary['seconds']<20
        cb=load(RAW/'active-regression'/(opt+'-codec-build.json'));source_map(cb['source_sha256'])
        cr=load(RAW/'active-regression'/(opt+'-codec-result.json'))
        artifact('native/'+opt+'-v1-codec.exe',cr['executable'],cr['executable_sha256'])
        for name,row in cr['fixtures'].items():artifact('v1/'+opt+'/'+name,row['path'],row['sha256'])
        gr=load(RAW/'active-regression'/(opt+'-source32-result.json'));assert gr['work']==17442 and gr['birth_queries']==31
        gb=load(RAW/'active-regression'/(opt+'-build.json'));source_map(gb['source_sha256']);source_map(gb['oracle_source_sha256'])
        artifact('native/'+opt+'-retained.exe',gb['executable'],gb['executable_sha256'])
        artifact('native/'+opt+'-retained-oracle.exe',gb['oracle'],gb['oracle_sha256'])
        fmr=load(RAW/(opt+'-FMR-result.json'));assert fmr['native']['returncode']==0
        artifact('native/'+opt+'-FMR.exe',fmr['executable'],fmr['executable_sha256'])
        old_archive=load(RECORD/'SCIENCE03_FMR_MATERIAL_PRESERVATION.json')
        with zipfile.ZipFile(RECORD/old_archive['archive']) as z:
            row=next(row for row in json.loads(z.read('MANIFEST.json'))['files'] if row['path']=='raw/'+opt+'-fmr-result.json')
            old=json.loads(z.read(row['member']));assert fmr['native']['stdout']==old['native']['stdout']
        db=load(RAW/(opt+'-FMR-dependency-build.json'));assert db['complete'] and len(db['objects'])==184
        cold_b=load(RAW/(opt+'-cold-build.json'))
        for entry in db['objects']+cold_b['objects']:
            source_map({entry['source']:entry['source_sha256']})
            artifact('objects/'+opt+'/'+Path(entry['object']).name,entry['object'],entry['object_sha256'])
            for path,digest in entry['modules'].items():artifact('modules/'+opt+'/'+Path(path).name,path,digest)
            if entry['source'].endswith('mod_fmr_serialized_reference_backend.f90'):
                compilation.append(entry['recipe']['seconds']);assert compilation[-1]<60
        c=load(RAW/(opt+'-cold-result.json'));cold[opt]=c
        assert c['direct_sha256']==c['cold_sha256'] and c['corruption_controls']==19
        previous=load(RECORD/'SCIENCE03_COLD_MATERIAL_PRESERVATION.json')
        with zipfile.ZipFile(RECORD/previous['archive']) as z:
            row=next(row for row in json.loads(z.read('MANIFEST.json'))['files'] if row['path']=='raw/'+opt+'-result.json')
            old=json.loads(z.read(row['member']));assert c['cold_sha256']==old['cold_sha256']
        artifact('native/'+opt+'-cold.exe',cold_b['executable'],cold_b['executable_sha256'])
        for p in Path(c['folder']).iterdir():
            if p.is_file():artifacts['cold-cases/'+opt+'/'+p.name]=p
        p=load(RAW/(opt+'-phase-carrier.json'));phase[opt]=p
        assert p['capsule_sha256']==p['restored_sha256'] and all(v['returncode']==0 for v in p['runs'])
        for file in Path(p['folder']).iterdir():
            if file.is_file():artifacts['phase-file/'+opt+'/'+file.name]=file
        model_seconds.extend(v['native']['seconds'] for v in c['records']);model_seconds.extend(v['seconds'] for v in p['runs'])
    assert unit['O0']['native']['stdout']==unit['O2']['native']['stdout']
    assert {k:v['sha256'] for k,v in unit['O0']['capsules'].items()}=={k:v['sha256'] for k,v in unit['O2']['capsules'].items()}
    assert cold['O0']['cold_sha256']==cold['O2']['cold_sha256']
    assert phase['O0']['capsule_sha256']==phase['O2']['capsule_sha256']
    progress=load(RECORD/'SCIENCE03_PHASE_STATE_PROGRESS.json')
    q=dict(status='NATIVE_PHASE_SCHEMA2_CLOSURE_INACTIVE_FILE_TRANSPORT_AND_REBUILT_ACTIVE_ABI_QUALIFIED',
        compiler_sha256=sha(COMPILER),phase_contract='SCIENCE03_NATIVE_PHASE_STATE_CONTRACT.json',
        representation='Explicit no-active-absorption epoch0 with zero active reference/begin. Physical-only wet frames/patches use epoch0; positive closed absorption intervals retain their original source-rule identities. Sorted positive closed intervals cannot overlap physical-only frames. Re-activation keeps physical birth/support bits and uses a separate positive absorption epoch. No fictitious active saturation episode.',
        closure='Native history-only closure requires declared h>=0, theta exactlytheta_s and the matching final raw frame. It independently reconstructs the accepted active counter, freezes its actual bits/rule into a closed episode, changes no water/geometry/birth fields and clears active epoch/reference. One shared component work cap includes reference and metadata visits. A full event/root plus closure still needs one combined outer budget before phase execution admission.',
        context='Actual two-domain/two-cell S3WG0001 geometry with prescribed fixed wet supports and affine theta histories to theta_s; original selected Parlange parameters. This is a closure/carrier control, not a solved filling trajectory or original field state.',
        independent_decimal_counter_errors=progress['independent_decimal_counter_errors'],
        closure_work=14,late_refusal_limit=13,malformed_phase_carrier_controls=14,
        controls='Stale reference, negative saturation head, real late work refusal, input immutability and direct retry. Four schema2 capsule types: saturated, never-activated physical-only, reactivated with unchanged wet birth and mixed-rule carrier metadata. All truncated prefixes and format downgrade attempts refuse atomically. Mixed-rule case qualifies ID transport, not a numerical policy switch or replay.',
        codec='Version1 bytes remain exact for schema1; schema2 adds one original source-rule word per closed record, and outer/inner versions must match. Actual archived schema1 codec sources rebuilt O0/O2 refuse all four new components. Actual archived pre-schema2 FMR file-reader binaries refuse the new full inactive capsule.',
        cold_transport='A prescribed theta_s/head0 carrier is closed, initialized as a FMR record and written. A separate OS process restores it exactly. An attempted active-only FMR step refuses and leaves the owner unchanged; rewriting gives identical full file bytes. This does not qualify a hydraulic phase event or saturated continuation.',
        ABI_regression='Affected184-source FMR closure freshly rebuilt after the public type change; all object/module/source/toolchain identities recorded. Active trial/refusal/late-budget/direct-smaller/fresh-backend/nomacro reports remain exactly equal to the prior qualified reports. Full active cold continued files remain byte-exact to prior O0/O2 files. Retained source32 stays17442work/31queries with exact prior flux/counter/real128 values.',
        maximum_native_route_seconds=max(model_seconds),maximum_FMR_backend_compilation_preparation_seconds=max(compilation),
        allocation_bounds='Unchanged20000record arrays,32MiB material word limit, explicit signed count/length checks; no truncation. Positive closed interval indexing keeps inactive-overlap validation logarithmic per frame.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False,
        limitation='Phase state/closure/file semantics qualified. Full signed saturated source, first-event root and stock commit, desaturation operation, drying, geometry/MB/options, complete temporal/source/grid contracts and original/full applications remain open.',
        next='Implement the signed continuous wet-wall and dry-wall saturated source in the existing native provider, with physical-only epoch0 frame continuation and unchanged closed reference. Start with the declared two-cell single-domain fully saturated branch and independent algebraic pressure/cell balances; then qualify real saturation/release events. Do not treat carrier transport or an intentionally refused active step as a solved phase.')
    output=RECORD/'SCIENCE03_PHASE_STATE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    contract=load(RECORD/q['phase_contract']);contract['status']='SCHEMA2_AND_HISTORY_ONLY_CLOSURE_IMPLEMENTED_AND_QUALIFIED_HYDRAULIC_PHASE_EXECUTION_OPEN'
    (RECORD/q['phase_contract']).write_text(json.dumps(contract,indent=2)+'\n')
    priors=[load(RECORD/name) for name in ('SCIENCE03_FMR_MATERIAL_PRESERVATION.json','SCIENCE03_MATERIAL_CODEC_PRESERVATION.json','SCIENCE03_COLD_MATERIAL_PRESERVATION.json')]
    archives={};external={};checked=set();files=[];blobs={}
    try:
        for p in priors:
            assert sha(RECORD/p['archive'])==p['sha256'];archives[p['archive']]=zipfile.ZipFile(RECORD/p['archive'])
        for name,z in archives.items():
            for row in json.loads(z.read('MANIFEST.json'))['files']:external[row['sha256']]=(row.get('archive',name),row['member'])
        def add(label,path):
            data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,bytes=len(data))
            if digest in external:
                name,member=external[digest]
                if digest not in checked:assert archives[name].read(member)==data;checked.add(digest)
                row.update(archive=name,member=member)
            else:
                member='blobs/'+digest;blobs[member]=data;row['member']=member
            files.append(row)
        for p in sorted(RAW.rglob('*')):
            if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
        for label,p in artifacts.items():add(label,p)
        for p in sorted(sources):add('source/'+(p.relative_to(REPO).as_posix() if p.is_relative_to(REPO) else p.name),p)
        for name in ('run_science03_phase_state.py','run_science03_cold_material.py',Path(__file__).name):add('source/'+name,HERE/name)
        for name in (output.name,q['phase_contract'],'SCIENCE03_PHASE_STATE_PROGRESS.json'):add('records/'+name,RECORD/name)
        archive=RECORD/'SCIENCE03_PHASE_STATE_EVIDENCE.zip'
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors,
                external_blob_contract='Read archive-qualified rows from the exact recorded prior archive after its SHA256 check; all logical bytes were actually read and verified.'),indent=2))
            for member,data in blobs.items():z.writestr(member,data)
        with zipfile.ZipFile(archive) as z:
            for row in files:
                data=(archives[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    finally:
        for z in archives.values():z.close()
    preservation=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),new_blobs=len(blobs),
        external_verified_logical_files=sum('archive' in f for f in files),all_logical_members_read_and_hash_verified=True,
        required_prior_archives=[p['archive'] for p in priors])
    (RECORD/'SCIENCE03_PHASE_STATE_PRESERVATION.json').write_text(json.dumps(preservation,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_phase_state_qualification']=output.name
    status['science03']['native_phase_state_preservation']='SCIENCE03_PHASE_STATE_PRESERVATION.json'
    status['stage']='NATIVE_INACTIVE_ABSORPTION_STATE_CLOSURE_AND_COLD_CARRIER_QUALIFIED_SIGNED_PHASE_SOLVER_OPEN'
    status['current_hypothesis']='Schema2 now represents actual absent absorption activation, physical-only wet history and closed original source identities. Fresh-gated history-only closure, budget refusal/retry and inactive cold transport pass O0/O2. Current rebuilt active FMR/cold v1 and retained source32 are exact to prior evidence; actual older readers reject v2. No live saturated/event solve is admitted yet. Phase fluxes/events, complete time/source/grid/topology/application gates remain open, day66 UNKNOWN, whole RouteC.'
    status['next_action']=q['next'];status['interfaces_changed'].append('Explicit schema2 inactive absorption/physical-only history and per-closed-epoch source identity; versioned exact codec and fresh-gated history-only closure. Schema1 encoded bytes and active behavior requalified unchanged.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','closure_work','maximum_native_route_seconds')}));print(json.dumps(preservation))

if __name__=='__main__':run()
