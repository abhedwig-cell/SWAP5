"""Preserve actual old-source refusals, exact inherited max and dependent ABI gates."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO, RECORD, COMPILER, sha
from run_science03_inherited_flux import RAW,HERE
from run_science03_fmr_material import RAW as FMR
from run_science03_cold_material import RAW as ACTIVE
from run_science03_saturated_cold import RAW as SATCOLD
from run_science03_growing_exchange import RAW as GROWING


def load(p):return json.loads(Path(p).read_text())


def run():
    prior_names=('SCIENCE03_SEEPAGE_ZONE_PRESERVATION.json','SCIENCE03_NATIVE_SATURATED_PRESERVATION.json',
        'SCIENCE03_PHASE_STATE_PRESERVATION.json','SCIENCE03_FMR_MATERIAL_PRESERVATION.json',
        'SCIENCE03_MATERIAL_CODEC_PRESERVATION.json','SCIENCE03_COLD_MATERIAL_PRESERVATION.json',
        'SCIENCE03_STABLE_RETENTION_FIT_PRESERVATION.json')
    priors=[load(RECORD/name) for name in prior_names];archives={};external={};artifacts={};sources=set();seconds=[]
    def artifact(label,path,digest=None):
        if digest is not None:assert sha(path)==digest,path
        artifacts[label]=Path(path)
    def source_map(mapping):
        for label,digest in mapping.items():
            path=REPO/label;assert sha(path)==digest; sources.add(path)
    def dependencies(opt,b,label):
        for e in b['objects']:
            source_map({e['source']:e['source_sha256']})
            assert e['compiler_sha256']==sha(COMPILER)
            artifact('objects/'+label+'/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e['modules'].items():artifact('modules/'+label+'/'+opt+'/'+Path(path).name,path,digest)
        if 'executable' in b:artifact('native/'+label+'/'+opt+'.exe',b['executable'],b['executable_sha256'])
    try:
        for p in priors:
            assert sha(RECORD/p['archive'])==p['sha256'];archives[p['archive']]=zipfile.ZipFile(RECORD/p['archive'])
        for name,z in archives.items():
            for row in json.loads(z.read('MANIFEST.json'))['files']:external[row['sha256']]=(row.get('archive',name),row['member'])
        def old(archive,label):
            z=archives[archive];row=next(row for row in json.loads(z.read('MANIFEST.json'))['files'] if row['path']==label)
            data=(archives[row['archive']] if 'archive' in row else z).read(row['member'])
            assert hashlib.sha256(data).hexdigest()==row['sha256'];return json.loads(data)
        positive={};preimage={};errors=[]
        for opt in ('O0','O2'):
            for stage in ('diagnose','qualified'):
                b=load(RAW/(opt+'-'+stage+'-build.json'));r=load(RAW/(opt+'-'+stage+'-result.json'))
                assert r['native']['returncode']==0;seconds.append(r['native']['seconds'])
                artifact('native/'+stage+'/'+opt+'.exe',b['executable'],b['executable_sha256'])
                for path,digest in b['frozen_sources'].items():artifact('frozen/'+stage+'/'+opt+'/'+Path(path).name,path,digest)
                if stage=='qualified':source_map(b['source_sha256']);positive[opt]=r
                else:
                    preimage[opt]=r
                    assert r['rows'][0][2]==r['rows'][4][2]=='T'
                    assert all(row[2]=='F' for row in r['rows'][1:4]) and r['rows'][5][2]=='F'
            qb=load(RAW/(opt+'-oracle-build.json'));source_map(qb['source_sha256'])
            artifact('native/oracle/'+opt+'.exe',qb['executable'],qb['executable_sha256'])
            r=positive[opt];assert len(r['audits'])==6
            assert [a['work'] for a in r['audits']]==[4,5,5,5,406,311]
            errors.extend(abs(D(a['actual_rate_error'])) for a in r['audits'])
            assert all(D(a['explicit_floating_point_plus_source_allowance'])>=abs(D(a['actual_rate_error'])) for a in r['audits'])
            for a,index in ((r['audits'][0],0),(r['audits'][4],4)):
                assert [float(v).hex() for v in a['values'][:5]]==[float(v).hex() for v in preimage[opt]['rows'][index][6:11]]
            provenance=load(RAW/(opt+'-input-provenance.json'))
            artifact('native/original-soil/'+opt+'.dll',provenance['soil']['library'],provenance['soil']['library_sha256'])
            db=load(FMR/(opt+'-dependency-build.json'));assert db['complete'] and len(db['objects'])==185;dependencies(opt,db,'FMR')
            for root,label in ((SATCOLD,'SAT-cold'),(ACTIVE,'active-cold')):dependencies(opt,load(root/(opt+'-build.json')),label)
            current=load(FMR/(opt+'-fmr-result.json'))
            previous=old(priors[0]['archive'],'raw/active-FMR/'+opt+'-fmr-result.json')
            assert current['native']['stdout']==previous['native']['stdout']
            artifact('native/active/'+opt+'.exe',current['executable'],current['executable_sha256'])
            c=load(ACTIVE/(opt+'-result.json'));previous=old(priors[0]['archive'],'raw/active-cold/'+opt+'-result.json')
            assert c['cold_sha256']==previous['cold_sha256'] and c['corruption_controls']==19
            seconds.extend(e['native']['seconds'] for e in c['records'])
            for p in Path(c['folder']).iterdir():
                if p.is_file():artifact('active-cold/'+opt+'/'+p.name,p)
            for law in (0,1):
                c=load(SATCOLD/(opt+f'-law{law}-result.json'));previous=old(priors[0]['archive'],'raw/SAT-FMR/'+opt+f'-law{law}-result.json')
                assert c['direct_sha256']==c['restored_sha256']==previous['direct_sha256']
                assert c['checkpoint_sha256']==previous['checkpoint_sha256'];seconds.extend(e['seconds'] for e in c['runs'])
                for p in Path(c['folder']).iterdir():
                    if p.is_file():artifact('SAT-cold/'+opt+f'/law{law}/'+p.name,p)
            b=load(GROWING/(opt+'-build.json'));source_map(b['source_sha256']);source_map(b['oracle_source_sha256'])
            artifact('native/retained/'+opt+'.exe',b['executable'],b['executable_sha256'])
            artifact('native/retained/'+opt+'-oracle.exe',b['oracle'],b['oracle_sha256'])
            r=load(GROWING/(opt+'-source32-result.json'))
            previous=old('SCIENCE03_PHASE_STATE_EVIDENCE.zip','raw/active-regression/'+opt+'-source32-result.json')
            for key in ('values','work','birth_queries','cut_iterations','independent_real128'):assert r[key]==previous[key]
            assert r['work']==17442 and r['birth_queries']==31
            for key in ('old_native','current_native'):artifact('origin/'+opt+'/'+Path(r[key]).name,r[key],r[key+'_sha256'])
        assert positive['O0']['audits']==positive['O2']['audits']
        assert preimage['O0']['native']['stdout']==preimage['O2']['native']['stdout']
        assert max(seconds)<20
        canonical=load(RAW/'canonical-delta.json');assert canonical['source_delta']=='' and not canonical['merged']
        q=dict(status='UNIFORM_INHERITED_REACTIVATION_MAX_FLUX_QUALIFIED_NATIVE_PHASE_INITIALISATION_OPEN',
            contract='SCIENCE03_INHERITED_MAX_CONTRACT.json',compiler_sha256=sha(COMPILER),source_checkpoint='01249c4a18ac6df4127c36cabd57fde0a8abcfb9',
            diagnosis='Actual frozen preimage source/binary passes the Darcy/no-growth and shielded-old/growing controls, refuses three uniform inherited-Phi cases at old-support-bound, and refuses the fourth growing case with a negative old margin. O0/O2 exact. These are prescribed first reactivation frames with earlier physical-only wet history and actual native original-soil tuples, not hydraulic event/root evidence.',
            implementation='Only when inherited initial S0_activation0 and old support exactly equals the first active support, integrate the uniform old Phi versus affine Darcy pointwise max in closed form. Preserve the actual negative old-Darcy margin and publish explicit uniform_initial_max_integrated/initial_excess diagnostics. Other past-grown old-support and current-young derivative/cut conditions remain. Stable front-distance ordering avoids subtracting two large Darcy values near a narrow Phi strip. Clock uncertainty and rounding allowance add to existing young cache allowance.',
            cases='Original native layer1 h=-dt. Fixed contactdt2^-16Darcy control; dt2^-20and2^-24partial Phi winners; dt2^-24wetwidth1e-8whole Phi support; growing support20dtatdt2^-20unchanged shielded control and2^-24simultaneous initial/young Phi. Physical wet age and new absorption age differ by one full day in the actual carrier.',
            work=[a['work'] for a in positive['O0']['audits']],birth_queries=[a['birth_queries'] for a in positive['O0']['audits']],
            independent='Real128 spatial breakpoint integration of initial Darcy/Phi segments plus a second independent positive two-point integral of excess. Young-age bisection64and positiveGauss8/16. First-frame T(f)=T_end*f^(alpha+1.5) from the exact declared finite source8moment. Independent work20000. Full rates agree within explicit32epsilon*rate+source allowance; old excess within1e-23cm/day and young excess within2e-20cm/day. Finite controls and frozen quadrature, not a global IEEE/libm/quadrature proof.',
            maximum_absolute_rate_error_cm_per_day=str(max(errors)),
            controls='Each positive actual source proposal genuinely refuses with work_limit=work_used-1, no published rate or input-state change, then exact direct retry. Earlier physical-only raw frames are preserved. No water root or accepted kernel commit is manufactured for these source-only controls.',
            dependent_preservation='Fresh185-source FMR closure after public result ABI change. Retained source32 exact17442work/31queries/flux/cut/independentreal128. Active FMR trial/refusal/late-budget/direct-smaller/fresh-backend/nomacro stdout stays exact. Complete active and both selectedSAT full file cold continuations are exact to accepted prior hashes;19file-corruption cases per optimization pass. This qualifies preservation, not live use of the new activation branch through a native phase event.',
            maximum_native_route_seconds=max(seconds),canonical_fetched=canonical['new'],canonical_source_delta_since=canonical['old'],
            canonical_reconciliation='No src delta between the two fetched canonical refs. No merge or canonical admission; full application composition remains required.',
            budgets='20000actual work per source/physical proposal,20s per native/model invocation,64root iterations unchanged. Compiler preparation separately recorded, existing FMR orchestration bound60s. No model periods or broad campaign.',
            limitations='No native activation publication, initial accepted cache/frame seed, one-sided h0 trial extension or genuine hydraulic release/fill event. Mixed columns, arbitrary older grown Phi, receding pool/drying, geometry/MB/options, complete time/source/grid and original/full applications remain open.',
            next='Implement first native reactivation ownership at a verified common theta_s/h0 boundary without fake positive-duration frames: bind the initial zero sorptivity seed to actual outer matrix theta, construct an exact empty accepted prefix, append the first real active frame, and qualify the one-sided boundary extension only for nonlinear trials. Then solve the actual first release step and shared-budget events before mixed-column applications.',
            original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        output=RECORD/'SCIENCE03_INHERITED_MAX_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
        contract=load(RECORD/q['contract']);contract['status']=q['status'];(RECORD/q['contract']).write_text(json.dumps(contract,indent=2)+'\n')
        files=[];blobs={};verified=set()
        def add(label,path):
            data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,bytes=len(data))
            if digest in external:
                name,member=external[digest]
                if digest not in verified:assert archives[name].read(member)==data;verified.add(digest)
                row.update(archive=name,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=data
            files.append(row)
        for root,label in ((RAW,'inherited'),(FMR,'active-FMR'),(ACTIVE,'active-cold'),(SATCOLD,'SAT-FMR')):
            for p in sorted(root.glob('*.json')):add('raw/'+label+'/'+p.name,p)
        for p in sorted(RAW.glob('*input.txt')):add('input/'+p.name,p)
        for opt in ('O0','O2'):
            for label in ('build','source32-result','source32-native','source32-oracle'):
                add('raw/retained/'+opt+'-'+label+'.json',GROWING/(opt+'-'+label+'.json'))
            add('input/retained/'+opt+'-source32-input.txt',GROWING/(opt+'-source32-input.txt'))
        for label,p in artifacts.items():add(label,p)
        for p in sorted(sources):add('source/'+p.relative_to(REPO).as_posix(),p)
        for name in ('run_science03_inherited_flux.py',Path(__file__).name):add('source/tests/macro_complete01/'+name,HERE/name)
        for name in (output.name,q['contract']):add('records/'+name,RECORD/name)
        archive=RECORD/'SCIENCE03_INHERITED_MAX_EVIDENCE.zip'
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors,
                external_blob_contract='Read archive-qualified rows from exact SHA256-checked accepted prior archives. Every logical byte actually read and verified.'),indent=2))
            for member,data in blobs.items():z.writestr(member,data)
        with zipfile.ZipFile(archive) as z:
            for row in files:
                data=(archives[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    finally:
        for z in archives.values():z.close()
    p=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),new_blobs=len(blobs),
        external_verified_logical_files=sum('archive' in row for row in files),all_logical_members_read_and_hash_verified=True,
        required_prior_archives=[p['archive'] for p in priors])
    (RECORD/'SCIENCE03_INHERITED_MAX_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['stage']=q['status'];status['current_hypothesis']=q['implementation']+' '+q['limitations']
    status['next_action']=q['next'];status['science03']['inherited_max_qualification']=output.name
    status['science03']['inherited_max_preservation']='SCIENCE03_INHERITED_MAX_PRESERVATION.json'
    status['interfaces_changed'].append('Explicit uniform-initial max-law diagnostics and analytic inherited excess in growing-history flux; no state schema/codec change. Generic old-grown and young derivative proofs retained.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','work','maximum_absolute_rate_error_cm_per_day','maximum_native_route_seconds')}));print(json.dumps(p))


if __name__=='__main__':run()
