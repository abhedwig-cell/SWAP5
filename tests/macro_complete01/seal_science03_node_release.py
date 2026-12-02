"""Preserve actual selected-cell release, combined work and shared native/FMR custody."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_node_release import RAW
from run_science03_node_release_cold import RAW as NODE
from run_science03_fmr_material import RAW as FMR
from run_science03_cold_material import RAW as ACTIVE
from run_science03_saturated_cold import RAW as SAT
from run_science03_release_cold import RAW as RELEASE
from run_science03_mixed_cold import RAW as MIXED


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
    def capture_folder(folder,label):
        for p in Path(folder).iterdir():
            if p.is_file():artifact(label+'/'+p.name,p)
    try:
        prior='SCIENCE03_MIXED_PHASE_EVIDENCE.zip';open_prior(prior)
        native={};cold={}
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));assert b['complete'] and len(b['objects'])==36
            assert b['compiler_sha256']==sha(COMPILER)
            for e in b['objects']:
                source_map({e['source']:e['source_sha256']})
                artifact(f'objects/node/{opt}/'+Path(e['object']).name,e['object'],e['object_sha256'])
            folder=Path(b['executable']).parent
            for name,digest in b['modules'].items():artifact(f'modules/node/{opt}/'+name,folder/name,digest)
            artifact(f'native/node/{opt}.exe',b['executable'],b['executable_sha256'])
            qb=load(RAW/(opt+'-oracle-build.json'));source_map(qb['source_sha256'])
            artifact(f'native/node/{opt}-oracle.exe',qb['executable'],qb['executable_sha256'])
            r=load(RAW/(opt+'-result.json'));native[opt]=r
            assert r['status']=='NATIVE_SINGLE_NODE_RELEASE_SOURCE_INVENTORY_ROLLBACK_RETRY_PASS'
            assert [a['work'] for a in r['independent_audits']]==[3890,5972]
            assert 'NODE_RELEASE_SHARED_WORK       94       5    3791    3890' in r['native']['stdout']
            assert 'NODE_RELEASE_RETRY_PASS     3889    3870' in r['native']['stdout']
            assert 'NODE_RELEASE_POSITIVE_HEAD_NOT_OPENED' in r['native']['stdout']
            assert '8 pooled-capacity' in r['native']['stdout'];seconds.append(r['native']['seconds'])
            for a in r['independent_audits']:
                residuals.extend(map(D,a['matrix_residual_cm']+[a['macro_residual_cm'],a['inventory_cm']]))
                seconds.append(a['oracle']['seconds'])
            db=load(FMR/(opt+'-dependency-build.json'));assert db['complete'] and len(db['objects'])==186
            dependencies(opt,db,'FMR')
            fr=load(FMR/(opt+'-fmr-result.json'))
            assert fr['native']['stdout']==old(prior,f'raw/active-FMR/{opt}-fmr-result.json')['native']['stdout']
            seconds.append(fr['native']['seconds']);artifact(f'native/FMR/{opt}.exe',fr['executable'],fr['executable_sha256'])
            for root,label in ((ACTIVE,'active-cold'),(SAT,'SAT-cold'),(RELEASE,'release-cold'),(MIXED,'mixed-cold'),(NODE,'node-cold')):
                dependencies(opt,load(root/(opt+'-build.json')),label)
            a=load(ACTIVE/(opt+'-result.json'));assert a['corruption_controls']==19
            assert a['cold_sha256']==old(prior,f'raw/active-cold/{opt}-result.json')['cold_sha256']
            seconds.extend(r['native']['seconds'] for r in a['records']);capture_folder(a['folder'],f'active-cold/{opt}')
            for root,label in ((SAT,'SAT'),(RELEASE,'release')):
                for law in (0,1):
                    c=load(root/(opt+f'-law{law}-result.json'))
                    previous=old(prior,f'raw/{"SAT-FMR" if root==SAT else "release-FMR"}/{opt}-law{law}-result.json')
                    assert c['direct_sha256']==c['restored_sha256']==previous['direct_sha256']
                    assert c['checkpoint_sha256']==previous['checkpoint_sha256'];seconds.extend(e['seconds'] for e in c['runs'])
                    capture_folder(c['folder'],f'{label}-cold/{opt}/law{law}')
            for tag in ('','-dry'):
                c=load(MIXED/(opt+tag+'-result.json'));previous=old(prior,f'raw/mixed-FMR/{opt}{tag}-result.json')
                assert c['direct_sha256']==c['restored_sha256']==previous['direct_sha256']
                assert c['checkpoint_sha256']==previous['checkpoint_sha256'];seconds.extend(e['seconds'] for e in c['runs'])
                capture_folder(c['folder'],f'mixed{tag}-cold/{opt}')
            c=load(NODE/(opt+'-result.json'));cold[opt]=c
            assert c['direct_sha256']==c['restored_sha256'] and len(c['independent_actual_endpoint_audits'])==2
            seconds.extend(e['seconds'] for e in c['runs'])
            for a in c['independent_actual_endpoint_audits']:
                residuals.extend(map(D,a['final_half_step_cell_residual_cm']+[a['final_half_macro_residual_cm'],
                    a['final_half_inventory_cm'],a['interval_inventory_cm']]))
                seconds.append(a['oracle']['seconds'])
            capture_folder(c['folder'],f'node-cold/{opt}')
        assert native['O0']['native']['stdout']==native['O2']['native']['stdout']
        assert cold['O0']['direct_sha256']==cold['O2']['direct_sha256']
        assert cold['O0']['checkpoint_sha256']==cold['O2']['checkpoint_sha256']
        assert max(seconds)<20 and max(map(abs,residuals))<D('2e-15')
        q=dict(status='KNOWN_SINGLE_NODE_RELEASE_NATIVE_AND_FMR_COLD_QUALIFIED',source_checkpoint='8cbfa46b974a1bd9400be94c887eda60a59bcb1c',
            contract='SCIENCE03_NODE_RELEASE_CONTRACT.json',
            implementation='After an actual SAT or mixed-SAT boundary refusal, select only accepted epoch0 cells at actual h0/theta_s. Existing per-node opener preserves all unselected cells, physical stocks/births and closed counters. Forward the same immutable SAT configuration to the opened branch. Final negative head/deficit applies only to the opened cells; all other phase guards remain. No scientific state/schema/codec or point-law change.',
            selected_context='Original native layer1 two1cm cells, C.05each/W.04/.05/P1/source8, initial h[0,+1], theta_s in both and positive previously closed absorption references. Explicit matrix forcing-switch top.0384+1e-4,bottom-.036,macro input1,dt2^-20. Actual ordinary SAT trial refuses after94work. Only upper epoch2 opens; lower stays epoch0 with positive pressure. Both cells use the same end-state pooled stock.',
            budget='Actual combined material work is94ordinary+5opening+3791opened=3890. Independently replay the explicit opener and opened branch and require identical native candidate heads/macro values and exact counter equality. This independent validation is outside the admitted proposal, not extra allowance. Whole-proposal cap3889 genuinely refuses; smaller retry3870 is exact to fresh direct retry. Own next step5972. Matrix solve diagnostics describe the final branch; aggregate material/source counters include both branches.',
            controls='Closed reference bits and unselected epoch/time remain exact. Missing SAT configuration, wrong SAT tuples, unmapped mixed Ernst/perched patterns refuse. Positive accepted SAT head is not silently projected to h0: its real SAT refusal cannot open absorption under this narrow contract. Real dt.1 capacity refusal8work preserves owner, followed by exact recovery. General positive-head forcing jumps require their own algebraic boundary ownership.',
            independent='Real128 continuous material initial/past/current pointwise max source and separate signed fully-wet SAT Darcy integral from actual heads/stocks. Decimal75 per-cell, macro and combined inventories at first release and own continuation. Actual original soil tuple equality. In FMR audit both accepted endpoints/final physical half-steps using actual printed heads; earlier SAT pressure is not inferred from theta_s. No full IEEE/libm/quadrature/temporal certificate.',
            cold='Fresh186-source O0/O2 FMR dependency/ABI closure, actual single-cell release in full/two-half proposals, two accepted intervals and full-owner separate-process file continuation. Direct/restarted final files and O0/O2 checkpoint/final hashes exact. Legacy active FMR stdout and active/SAT/common-release/fixed-mixed/wet-and-dry cold hashes exact to the prior sealed record;19file-corruption controls per optimization preserved.',
            maximum_independent_residual_cm=str(max(map(abs,residuals))),maximum_model_invocation_seconds=max(seconds),
            limits='Known accepted h0 forcing boundary only. No time-localized interior event, positive-head forcing-jump release, mixed Ernst physical-zone mapping, dynamic geometry/topology, MB/options, receding pool/drying or full time/source/grid/application admission. Original day66 root remains UNKNOWN; whole routeC.',
            next='Derive the native first saturation-arrival event using the true unsaturated one-sided material source at theta_s, preserving finite left-limit sorption and closed-epoch ownership instead of smoothing or clipping. Separately derive instantaneous SAT pressure adjustment for positive-head forcing jumps. Then qualify interior event transactions and mixed physical seepage topology before complete spatial/temporal/source and canonical application admission.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        out=RECORD/'SCIENCE03_NODE_RELEASE_QUALIFICATION.json';out.write_text(json.dumps(q,indent=2)+'\n')
        contract=load(RECORD/q['contract']);contract.update(status=q['status'],implemented=True);(RECORD/q['contract']).write_text(json.dumps(contract,indent=2)+'\n')
        files=[];blobs={}
        def add(label,path):
            data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,bytes=len(data))
            if digest in external:
                name,member=external[digest];assert archives[name].read(member)==data;row.update(archive=name,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=data
            files.append(row)
        for root,label in ((RAW,'node-native'),(NODE,'node-FMR'),(FMR,'active-FMR'),(ACTIVE,'active-cold'),(SAT,'SAT-FMR'),(RELEASE,'release-FMR'),(MIXED,'mixed-FMR')):
            for p in sorted(root.glob('*.json')):add('raw/'+label+'/'+p.name,p)
        for p in sorted(RAW.glob('*input.txt*')):add('input/node/'+p.name,p)
        for label,p in artifacts.items():add(label,p)
        for p in sorted(sources):add('source/'+p.relative_to(REPO).as_posix(),p)
        for name in ('run_science03_node_release.py','run_science03_node_release_cold.py',Path(__file__).name):
            add('source/tests/macro_complete01/'+name,REPO/'tests/macro_complete01'/name)
        for name in (out.name,q['contract']):add('records/'+name,RECORD/name)
        archive=RECORD/'SCIENCE03_NODE_RELEASE_EVIDENCE.zip';priors=[records[name] for name in archives]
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
    (RECORD/'SCIENCE03_NODE_RELEASE_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status.update(stage=q['status'],current_hypothesis=q['implementation']+' '+q['limits'],next_action=q['next'])
    status['science03'].update(node_release_qualification=out.name,node_release_preservation='SCIENCE03_NODE_RELEASE_PRESERVATION.json')
    status['interfaces_changed'].append('Known-boundary release selects accepted epoch0/h0/theta_s cells, forwards SAT config and gates only opened final phases. Aggregate material budget preserved; no new state/schema/codec.')
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(q));print(json.dumps(p))


if __name__=='__main__':run()
