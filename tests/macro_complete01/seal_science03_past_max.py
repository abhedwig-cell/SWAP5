"""Seal actual continuous past-cohort flux, native continuation and shared ABI evidence."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_release_material import RAW
from run_science03_release_cold import RAW as RELEASE
from run_science03_fmr_material import RAW as FMR
from run_science03_cold_material import RAW as ACTIVE
from run_science03_saturated_cold import RAW as SAT
from run_science03_growing_exchange import RAW as GROWING


def load(p):return json.loads(Path(p).read_text())


def run():
    archives={};external={};artifacts={};sources=set();seconds=[];residuals=[]
    records={p['archive']:p for f in RECORD.glob('SCIENCE03*_PRESERVATION.json') if 'archive' in (p:=load(f))}
    def open_prior(name):
        if name in archives:return
        assert sha(RECORD/name)==records[name]['sha256']
        z=zipfile.ZipFile(RECORD/name);archives[name]=z
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            owner=row.get('archive',name)
            if owner!=name:open_prior(owner)
            external[row['sha256']]=(owner,row['member'])
    def old(name,label):
        z=archives[name];row=next(r for r in json.loads(z.read('MANIFEST.json'))['files'] if r['path']==label)
        data=archives[row.get('archive',name)].read(row['member'])
        assert hashlib.sha256(data).hexdigest()==row['sha256'];return json.loads(data)
    def artifact(label,path,digest=None):
        if digest is not None:assert sha(path)==digest,path
        artifacts[label]=Path(path)
    def source_map(mapping):
        for label,digest in mapping.items():assert sha(REPO/label)==digest;sources.add(REPO/label)
    def dependencies(opt,b,label):
        for e in b['objects']:
            source_map({e['source']:e['source_sha256']});assert e['compiler_sha256']==sha(COMPILER)
            artifact(f'objects/{label}/{opt}/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e['modules'].items():artifact(f'modules/{label}/{opt}/'+Path(path).name,path,digest)
        if 'executable' in b:artifact(f'native/{label}/{opt}.exe',b['executable'],b['executable_sha256'])
    try:
        prior='SCIENCE03_INHERITED_MAX_EVIDENCE.zip'
        open_prior(prior);open_prior('SCIENCE03_NATIVE_ACTIVATION_CAPSULE_EVIDENCE.zip')
        positives={}
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));assert b['complete'] and len(b['objects'])==36
            # Component receipts store their module map at build level.
            for e in b['objects']:
                source_map({e['source']:e['source_sha256']})
                artifact(f'objects/release/{opt}/'+Path(e['object']).name,e['object'],e['object_sha256'])
            folder=Path(b['executable']).parent
            for name,digest in b['modules'].items():artifact(f'modules/release/{opt}/'+name,folder/name,digest)
            artifact(f'native/release/{opt}.exe',b['executable'],b['executable_sha256'])
            for kind in ('oracle','past-oracle'):
                qb=load(RAW/(opt+f'-{kind}-build.json'));source_map(qb['source_sha256'])
                artifact(f'native/{kind}/{opt}.exe',qb['executable'],qb['executable_sha256'])
            db=load(FMR/(opt+'-dependency-build.json'));assert db['complete'] and len(db['objects'])==186
            dependencies(opt,db,'FMR')
            current=load(FMR/(opt+'-fmr-result.json'))
            previous_stdout=old(prior,f'raw/active-FMR/{opt}-fmr-result.json')['native']['stdout']
            expected='FMR_REFUSAL active larger proposal           2           1        1390'
            assert previous_stdout.count(expected)==1
            assert current['native']['stdout']==previous_stdout.replace(expected,expected.replace('1390','1392'))
            seconds.append(current['native']['seconds'])
            artifact(f'native/FMR/{opt}.exe',current['executable'],current['executable_sha256'])
            for root,label in ((ACTIVE,'active-cold'),(SAT,'SAT-cold'),(RELEASE,'release-cold')):
                dependencies(opt,load(root/(opt+'-build.json')),label)
            active=load(ACTIVE/(opt+'-result.json'));assert active['corruption_controls']==19
            assert active['cold_sha256']==old(prior,f'raw/active-cold/{opt}-result.json')['cold_sha256']
            seconds.extend(r['native']['seconds'] for r in active['records'])
            for p in Path(active['folder']).iterdir():
                if p.is_file():artifact(f'active-cold/{opt}/'+p.name,p)
            gb=load(GROWING/(opt+'-build.json'));source_map(gb['source_sha256']);source_map(gb['oracle_source_sha256'])
            artifact(f'native/retained/{opt}.exe',gb['executable'],gb['executable_sha256'])
            artifact(f'native/retained/{opt}-oracle.exe',gb['oracle'],gb['oracle_sha256'])
            gr=load(GROWING/(opt+'-source32-result.json'));previous=old(prior,f'raw/retained/{opt}-source32-result.json')
            for key in ('work','birth_queries','values','cut_iterations'):assert gr[key]==previous[key]
            for law in (0,1):
                r=load(RAW/(opt+f'-law{law}-result.json'));positives[opt,law]=r
                assert r['own_stage_status']=='INDEPENDENT_OLD_MAX_SOURCE_INVENTORY_ROLLBACK_RETRY_PASS'
                assert [a['work'] for a in r['own_stage_audits']]==[4914,6046,14290,18562]
                assert 'PAST_MAX_RETRY_PASS     6045    4330' in r['native']['stdout']
                seconds.append(r['native']['seconds'])
                for a in r['own_stage_audits']:
                    residuals.extend(map(D,a['matrix_residual_cm']+[a['macro_residual_cm'],a['inventory_cm']]))
                    seconds.extend(o['native']['seconds'] for o in a['oracles'])
                for root,label in ((SAT,'SAT'),(RELEASE,'release')):
                    c=load(root/(opt+f'-law{law}-result.json'))
                    assert c['direct_sha256']==c['restored_sha256'];seconds.extend(e['seconds'] for e in c['runs'])
                    if root==SAT:
                        previous=old(prior,f'raw/SAT-FMR/{opt}-law{law}-result.json')
                        assert c['direct_sha256']==previous['direct_sha256'] and c['checkpoint_sha256']==previous['checkpoint_sha256']
                    else:
                        assert len(c['independent_half_step_audits'])==4
                        for a in c['independent_half_step_audits']:
                            residuals.extend(map(D,a['matrix_residual_cm']+[a['macro_residual_cm'],a['inventory_cm']]))
                            seconds.extend(o['native']['seconds'] for o in a['oracles'])
                    for p in Path(c['folder']).iterdir():
                        if p.is_file():artifact(f'{label}-cold/{opt}/law{law}/'+p.name,p)
        for law in (0,1):
            assert positives['O0',law]['native']['stdout']==positives['O2',law]['native']['stdout']
            for stage in range(1,5):
                assert sha(RAW/f'O0-law{law}-input.txt.stage{stage}.macro.bin')==sha(RAW/f'O2-law{law}-input.txt.stage{stage}.macro.bin')
            c0=load(RELEASE/f'O0-law{law}-result.json');c2=load(RELEASE/f'O2-law{law}-result.json')
            assert c0['direct_sha256']==c2['direct_sha256'] and c0['checkpoint_sha256']==c2['checkpoint_sha256']
        assert max(seconds)<20 and max(map(abs,residuals))<D('2e-15')
        negative=load(RAW/'past-max-midpoint-budget-control'/'O0-law0-result.json')
        assert '3 F       20001 work-limit' in negative['native']['stdout']
        q=dict(status='CONTINUOUS_PAST_COHORT_MAX_NATIVE_AND_FMR_RELEASE_COLD_QUALIFIED',
            source_checkpoint='1d634a4fc64d8c8b1974f3b155b0a57f95e36c32',contract='SCIENCE03_PAST_MAX_CONTRACT.json',
            implementation='Integrate actual continuous past birth intervals under unchanged pointwise max(Phi,Darcy). Independently bounded common-clock derivative proves one age cut. Exact first zero-seed power clock, fresh later birth reference queries, positive age quadrature and shared work. Initial and current-grown support retain their separate laws. Explicit past-excess/derivative diagnostics; no scientific state/schema/codec change.',
            numerical='Actual midpoint-only stage3 refusal at20001 retained with frozen source/executable. Safeguarded bracket-preserving Ridder update reduces repeated native source work without changing64iteration/20000work/20s caps. Four native steps use4914,6046,14290,18562work. Real cap6045 refusal preserves owner; smaller retry4330 agrees bitwise with direct fresh retry.',
            independent='Real128 continuous birth-fraction old integral and separate young-age rule. PositiveGauss8/16,1e-24 agreement,64root,256panel,20000actual-work caps. Quartic variable transformations regularize fractional-power interval endpoints. Initial unresolved oracle observations retained. Independent actual matrix/macro/combined inventories at every native step and every FMR accepted half-step; frozen wet-law inverse heads for FMR rounded theta. Finite controls and frozen source8, not formal IEEE/libm/all-quadrature certification.',
            shared_preservation='Fresh186-source O0/O2 FMR ABI closure. Prior active FMR accepted values/stdout exact except explicit larger-proposal refusal work1390->1392, caused by the two-cell physical-anchor scan introduced with native activation. This remains a real builder refusal and counts both extra operations. Active/SAT full-file continuation hashes exact;19corruption controls per optimization. Retained source32 exact work17442,birth31,nativeflux/cut. Compiler preparation separate, backend60s bound; every model invocation20s.',
            release_cold='Actual FMR known common h0/theta_s forcing-switch release with prior closed absorption history, full/two-half proposals, two accepted intervals. Independent four half-step balances. Fresh OS process reads actual full owner file and continuation is byte-exact to direct full file. O0/O2 exact per seepage option. No interior event-location or temporal convergence claim.',
            maximum_independent_residual_cm=str(max(map(abs,residuals))),maximum_model_invocation_seconds=max(seconds),
            next='Qualify mixed saturated/unsaturated columns and event ownership before grid/temporal/source convergence. Replace quadratic repeated full-column finite-difference queries with a derived structured tangent within the same budgets where justified. Then drying/geometry/MB/options, canonical composition, original day65/66/full481Andelst/final coldstart/independent full application.',
            limitations='Selected fixed one-domain P1 two-cell geometry only. Original day66 root remains UNKNOWN. General mixed phases, drying/receding pools, dynamic geometry/topology, MB/options, grid/time/source-resolution and full application admission remain open.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        out=RECORD/'SCIENCE03_PAST_MAX_QUALIFICATION.json';out.write_text(json.dumps(q,indent=2)+'\n')
        contract=load(RECORD/q['contract']);contract['status']=q['status'];(RECORD/q['contract']).write_text(json.dumps(contract,indent=2)+'\n')
        files=[];blobs={}
        def add(label,path):
            data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,bytes=len(data))
            if digest in external:
                name,member=external[digest];assert archives[name].read(member)==data;row.update(archive=name,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=data
            files.append(row)
        for root,label in ((RAW,'release-native'),(RELEASE,'release-FMR'),(FMR,'active-FMR'),(ACTIVE,'active-cold'),(SAT,'SAT-FMR')):
            candidates=root.rglob('*') if root==RAW else root.glob('*.json')
            for p in sorted(candidates):
                if p.is_file():add('raw/'+label+'/'+p.relative_to(root).as_posix(),p)
        for opt in ('O0','O2'):
            for name in ('build','source32-result','source32-native','source32-oracle'):add(f'raw/retained/{opt}-{name}.json',GROWING/f'{opt}-{name}.json')
            add(f'input/retained/{opt}.txt',GROWING/f'{opt}-source32-input.txt')
        for label,p in artifacts.items():add(label,p)
        for p in sorted(sources):add('source/'+p.relative_to(REPO).as_posix(),p)
        for name in ('run_science03_release_material.py','run_science03_release_cold.py','run_science03_cold_material.py',Path(__file__).name):
            add('source/tests/macro_complete01/'+name,REPO/'tests/macro_complete01'/name)
        for name in (out.name,q['contract']):add('records/'+name,RECORD/name)
        archive=RECORD/'SCIENCE03_PAST_MAX_EVIDENCE.zip'
        priors=[records[name] for name in archives]
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors),indent=2))
            for member,data in blobs.items():z.writestr(member,data)
        with zipfile.ZipFile(archive) as z:
            for row in files:
                data=(archives[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    finally:
        for z in archives.values():z.close()
    p=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),new_blobs=len(blobs),
        external_verified_logical_files=sum('archive' in r for r in files),all_logical_members_read_and_hash_verified=True,
        required_prior_archives=[p['archive'] for p in priors])
    (RECORD/'SCIENCE03_PAST_MAX_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status.update(stage=q['status'],current_hypothesis=q['implementation']+' '+q['limitations'],next_action=q['next'])
    status['science03'].update(past_max_qualification=out.name,past_max_preservation='SCIENCE03_PAST_MAX_PRESERVATION.json')
    status['interfaces_changed'].append('Explicit past-grown max integral/derivative diagnostics; fresh186-source shared ABI and actual known-boundary FMR release/cold continuation qualified. No material state/schema change.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(q));print(json.dumps(p))


if __name__=='__main__':run()
