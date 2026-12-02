"""Preserve fixed mixed-phase native ownership, independent balances and real cold continuation."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_mixed_material import RAW
from run_science03_mixed_cold import RAW as MIXED
from run_science03_fmr_material import RAW as FMR
from run_science03_cold_material import RAW as ACTIVE
from run_science03_saturated_cold import RAW as SAT
from run_science03_release_cold import RAW as RELEASE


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
        prior='SCIENCE03_PAST_MAX_EVIDENCE.zip';open_prior(prior)
        native={};cold={}
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));assert b['complete'] and len(b['objects'])==36
            assert b['compiler_sha256']==sha(COMPILER)
            for e in b['objects']:
                source_map({e['source']:e['source_sha256']})
                artifact(f'objects/mixed/{opt}/'+Path(e['object']).name,e['object'],e['object_sha256'])
            folder=Path(b['executable']).parent
            for name,digest in b['modules'].items():artifact(f'modules/mixed/{opt}/'+name,folder/name,digest)
            artifact(f'native/mixed/{opt}.exe',b['executable'],b['executable_sha256'])
            qb=load(RAW/(opt+'-oracle-build.json'));source_map(qb['source_sha256'])
            artifact(f'native/mixed/{opt}-oracle.exe',qb['executable'],qb['executable_sha256'])
            r=load(RAW/(opt+'-result.json'));native[opt]=r
            assert r['status']=='NATIVE_FIXED_MIXED_PHASE_SOURCE_INVENTORY_ROLLBACK_RETRY_PASS'
            assert [a['work'] for a in r['independent_audits']]==[3524,5778]
            assert 'MIXED_RETRY_PASS     3523    3524' in r['native']['stdout']
            assert 'MIXED_VALID_PERCHED_OWNER_REFUSED' in r['native']['stdout']
            assert '34 pooled-capacity' in r['native']['stdout']
            seconds.append(r['native']['seconds'])
            for a in r['independent_audits']:
                residuals.extend(map(D,a['matrix_residual_cm']+[a['macro_residual_cm'],a['inventory_cm']]))
                seconds.append(a['oracle']['seconds'])
            db=load(FMR/(opt+'-dependency-build.json'));assert db['complete'] and len(db['objects'])==186
            dependencies(opt,db,'FMR')
            fr=load(FMR/(opt+'-fmr-result.json'))
            assert fr['native']['stdout']==old(prior,f'raw/active-FMR/{opt}-fmr-result.json')['native']['stdout']
            seconds.append(fr['native']['seconds']);artifact(f'native/FMR/{opt}.exe',fr['executable'],fr['executable_sha256'])
            for root,label in ((ACTIVE,'active-cold'),(SAT,'SAT-cold'),(RELEASE,'release-cold'),(MIXED,'mixed-cold')):
                dependencies(opt,load(root/(opt+'-build.json')),label)
            a=load(ACTIVE/(opt+'-result.json'));assert a['corruption_controls']==19
            assert a['cold_sha256']==old(prior,f'raw/active-cold/{opt}-result.json')['cold_sha256']
            seconds.extend(r['native']['seconds'] for r in a['records'])
            for p in Path(a['folder']).iterdir():
                if p.is_file():artifact(f'active-cold/{opt}/'+p.name,p)
            for root,label in ((SAT,'SAT'),(RELEASE,'release')):
                for law in (0,1):
                    c=load(root/(opt+f'-law{law}-result.json'))
                    previous=old(prior,f'raw/{"SAT-FMR" if root==SAT else "release-FMR"}/{opt}-law{law}-result.json')
                    assert c['direct_sha256']==c['restored_sha256']==previous['direct_sha256']
                    assert c['checkpoint_sha256']==previous['checkpoint_sha256'];seconds.extend(e['seconds'] for e in c['runs'])
                    for p in Path(c['folder']).iterdir():
                        if p.is_file():artifact(f'{label}-cold/{opt}/law{law}/'+p.name,p)
            c=load(MIXED/(opt+'-result.json'));cold[opt]=c
            assert c['direct_sha256']==c['restored_sha256'] and len(c['independent_actual_endpoint_audits'])==2
            seconds.extend(e['seconds'] for e in c['runs'])
            for a in c['independent_actual_endpoint_audits']:
                residuals.extend(map(D,a['final_half_step_cell_residual_cm']+[a['final_half_macro_residual_cm'],
                    a['final_half_inventory_cm'],a['interval_inventory_cm']]))
                seconds.append(a['oracle']['seconds'])
            for p in Path(c['folder']).iterdir():
                if p.is_file():artifact(f'mixed-cold/{opt}/'+p.name,p)
            dry=load(RAW/(opt+'-dry-result.json'));native[opt,'dry']=dry
            assert dry['status']=='NATIVE_FIXED_MIXED_PHASE_SOURCE_INVENTORY_ROLLBACK_RETRY_PASS'
            assert [a['work'] for a in dry['independent_audits']]==[250,310]
            assert 'MIXED_RETRY_PASS      249     250' in dry['native']['stdout']
            assert '17 pooled-capacity' in dry['native']['stdout'];seconds.append(dry['native']['seconds'])
            for a in dry['independent_audits']:
                assert D(a['rates'][0])==0 and D(a['rates'][1])<0
                residuals.extend(map(D,a['matrix_residual_cm']+[a['macro_residual_cm'],a['inventory_cm']]))
                seconds.append(a['oracle']['seconds'])
            dc=load(MIXED/(opt+'-dry-result.json'));cold[opt,'dry']=dc
            assert dc['direct_sha256']==dc['restored_sha256'] and len(dc['independent_actual_endpoint_audits'])==2
            seconds.extend(e['seconds'] for e in dc['runs'])
            for a in dc['independent_actual_endpoint_audits']:
                assert D(a['rates'][0])==0 and D(a['rates'][1])<0
                residuals.extend(map(D,a['final_half_step_cell_residual_cm']+[a['final_half_macro_residual_cm'],
                    a['final_half_inventory_cm'],a['interval_inventory_cm']]))
                seconds.append(a['oracle']['seconds'])
            for p in Path(dc['folder']).iterdir():
                if p.is_file():artifact(f'mixed-dry-cold/{opt}/'+p.name,p)
            for name,reason in (('perched-threshold-control','critical undersaturation'),('perched-history-resolution-control','perched fixture reference')):
                negative=load(RAW/name/(opt+'-result.json'))
                assert negative['native']['returncode']!=0 and reason in negative['native']['stderr']
                assert sha(RAW/name/(opt+'-native.exe'))==negative['executable_sha256']
        assert native['O0']['native']['stdout']==native['O2']['native']['stdout']
        assert cold['O0']['direct_sha256']==cold['O2']['direct_sha256']
        assert cold['O0']['checkpoint_sha256']==cold['O2']['checkpoint_sha256']
        assert native['O0','dry']['native']['stdout']==native['O2','dry']['native']['stdout']
        assert cold['O0','dry']['direct_sha256']==cold['O2','dry']['direct_sha256']
        assert cold['O0','dry']['checkpoint_sha256']==cold['O2','dry']['checkpoint_sha256']
        assert max(seconds)<20 and max(map(abs,residuals))<D('2e-15')
        canonical=load(RAW/'canonical-delta.json');assert canonical['source_delta']=='' and not canonical['merged']
        q=dict(status='FIXED_MIXED_PHASE_NATIVE_AND_FMR_COLD_QUALIFIED',source_checkpoint='4d38771dbaf30077a630173d1f65733e9b9e3ebe',
            contract='SCIENCE03_MIXED_PHASE_CONTRACT.json',
            implementation='One accepted per-node epoch mask selects each source at a single coupled candidate. Explicit opt-in mixed candidate builder appends real physical-only SAT frames and positive active frames; inactive prefixes/indices remain empty and T/begin stay0. Active theoretical history and every closed counter/birth are retained. The same pooled storage closure, original intrinsic soil, native matrix interfaces, measured final source and cell/inventory gates remain. SAT tangent stays on its side and its actual diagonal sensitivity enters the existing base/low-rank split. Incumbent opt-in runtime passes immutable SAT coefficients whenever any cell needs them.',
            topology='Current mixed source mapping is a bottom-attached SAT block with Youngs local seepage. Actual mask scan is charged. Nonmonotone SAT/UNSAT masks and mixed Ernst zones explicitly refuse pending their physical mapping. This is not a classification of all attached/perched options from a mask alone.',
            selected_context='Original native layer1, two1cm cells, C.05each, P1, initial h[-.5,+.5], actual native theta/K/capacity, source8. Upper positive absorption epoch1; lower freshly closed epoch with nonzero retained history. Primary W.04/.05 and matrix top.0864,bottom-.096. Second targeted source-sign control W0/.04, top0,bottom+.0336 activates the partially dry SAT Youngs seepage face; upper no-contact source is0 and lower exchange is negative. Macro input1, dt2^-20, two own steps in both declared process fixtures. These are not original field checkpoints.',
            native='O0/O2 bit-exact stdout and actual states. First3524work, own second5778. Real cap3523 refusal, accepted state exact and smaller retry3524 bit-exact to direct fresh retry. Real dt.1 capacity refusal34work followed by exact recovery. Implicit mixed-builder reinterpretation refuses; explicit mixed owner equals the actual native candidate. Missing SAT config, wrong SAT pressure/theta and mixed Ernst refuse. Separate ready original-soil perched fixture has lower deficit>.1cm at h=-16000 and a freshly closed upper cell; topology refuses before a source evaluation.',
            independent='Real128 continuous actual active birth-history max source; separately integrated signed SAT wet Darcy and dry Youngs seepage source from actual final heads/stocks. Decimal75 per-cell, macro and combined inventories at both native steps in both contexts. Dry control work250/310, actual cap249refusal and direct smaller250; real capacity refusal17work. In FMR, both contexts audit both actual accepted interval endpoints and each final physical half-step from actual printed heads; the earlier half-step SAT head is not inferred from theta_s. No full IEEE/libm/quadrature/temporal certificate is asserted.',
            cold='Fresh186-source O0/O2 shared FMR dependency/ABI qualification. Actual mixed FMR full/two-half proposals and two accepted intervals; real full-owner file written and read in separate OS processes. Restart/direct files exact, and O0/O2 checkpoint/final hashes exact. Legacy active FMR stdout and prior active/SAT/release cold-file hashes remain exact;19corruption controls per optimization preserved.',
            negative_fixture_history='The initially proposed h=-1000 fixture does not exceed original0.1cm critical undersaturation (actual theta.3154639208792989). A one-day h=-16000 fixture could not pass the unchanged2e-15 reference construction gate. Both failed fixture builds/source/executables/output are retained. A fresh2^-20-day history with theta.2566706985826063 supplies a valid critical-deficit topology refusal; this does not qualify long dry-history accuracy or relax any guard.',
            maximum_independent_residual_cm=str(max(map(abs,residuals))),maximum_model_invocation_seconds=max(seconds),
            canonical_fetched=canonical['new'],canonical_source_delta_since=canonical['old'],canonical_source_delta='',canonical_merged=False,
            budgets='20000actual work per physical proposal,20s per native/model invocation,64cut iterations and256interval/subdivision boxes unchanged. Compiler preparation separately recorded, existing backend compiler bound60s. No model periods launched.',
            limitations='Fixed interior mixed regime only, Youngs selected. No inferred interior phase event, single-node h0 release, nonmonotone/attached/perched mapping, mixed Ernst physical zone, receding pool/drying, dynamic geometry/MB/options or full temporal/source/grid/application admission. Original day66 root remains UNKNOWN; whole routeC.',
            next='Extend the known-boundary release owner to an explicitly selected zero-head SAT cell while other cells retain their actual SAT/active phases. Preserve one combined work budget and require final negative h/deficit only for opened cells. Then locate actual interior events and derive mixed Ernst physical-zone/interface mapping before full grid/time/source and canonical application admission.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        out=RECORD/'SCIENCE03_MIXED_PHASE_QUALIFICATION.json';out.write_text(json.dumps(q,indent=2)+'\n')
        contract=load(RECORD/q['contract']);contract.update(status=q['status'],implemented=True);(RECORD/q['contract']).write_text(json.dumps(contract,indent=2)+'\n')
        files=[];blobs={}
        def add(label,path):
            data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,bytes=len(data))
            if digest in external:
                name,member=external[digest];assert archives[name].read(member)==data;row.update(archive=name,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=data
            files.append(row)
        for root,label in ((RAW,'mixed-native'),(MIXED,'mixed-FMR'),(FMR,'active-FMR'),(ACTIVE,'active-cold'),(SAT,'SAT-FMR'),(RELEASE,'release-FMR')):
            candidates=root.rglob('*') if root==RAW else root.glob('*.json')
            for p in sorted(candidates):
                if p.is_file():add('raw/'+label+'/'+p.relative_to(root).as_posix(),p)
        for label,p in artifacts.items():add(label,p)
        for p in sorted(sources):add('source/'+p.relative_to(REPO).as_posix(),p)
        for name in ('run_science03_mixed_material.py','run_science03_mixed_cold.py',Path(__file__).name):
            add('source/tests/macro_complete01/'+name,REPO/'tests/macro_complete01'/name)
        for name in (out.name,q['contract']):add('records/'+name,RECORD/name)
        archive=RECORD/'SCIENCE03_MIXED_PHASE_EVIDENCE.zip';priors=[records[name] for name in archives]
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
    (RECORD/'SCIENCE03_MIXED_PHASE_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status.update(stage=q['status'],current_hypothesis=q['implementation']+' '+q['limitations'],next_action=q['next'])
    status['science03'].update(mixed_phase_qualification=out.name,mixed_phase_preservation='SCIENCE03_MIXED_PHASE_PRESERVATION.json')
    status['interfaces_changed'].append('Explicit per-node phase mask and mixed candidate ownership in opt-in native/runtime routes. Bottom-attached Youngs mapped; mixed Ernst/nonmonotone masks refuse. No scientific state/schema/codec change.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(q));print(json.dumps(p))


if __name__=='__main__':run()
