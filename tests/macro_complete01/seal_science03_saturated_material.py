"""Preserve selected signed SAT execution, cold FMR and unchanged active evidence."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO, RECORD, COMPILER, sha
from run_science03_saturated_material import RAW, HERE
from run_science03_saturated_cold import RAW as SATCOLD, PROBE, generated_probe
from run_science03_fmr_material import RAW as FMR
from run_science03_cold_material import RAW as ACTIVECOLD


def load(p):return json.loads(Path(p).read_text())


def run():
    assert PROBE.read_text()==generated_probe()
    artifacts={};source=set();seconds=[];residuals=[];component={};cold={};compiler_seconds=[]
    def add_artifact(label,path,digest=None):
        path=Path(path)
        if digest is not None:assert sha(path)==digest,path
        artifacts[label]=path
    def entries(opt,b,context):
        for e in b['objects']:
            path=REPO/e['source'];assert sha(path)==e['source_sha256'];source.add(path)
            add_artifact('objects/'+context+'/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            if e['source'].endswith('mod_fmr_serialized_reference_backend.f90'):
                compiler_seconds.append(e['recipe']['seconds']);assert compiler_seconds[-1]<60
            for path,digest in e.get('modules',{}).items():
                add_artifact('modules/'+context+'/'+opt+'/'+Path(path).name,path,digest)
    prior_names=('SCIENCE03_PHASE_STATE_PRESERVATION.json','SCIENCE03_FMR_MATERIAL_PRESERVATION.json',
        'SCIENCE03_MATERIAL_CODEC_PRESERVATION.json','SCIENCE03_COLD_MATERIAL_PRESERVATION.json')
    priors=[load(RECORD/name) for name in prior_names];archives={};external={}
    try:
        for prior in priors:
            assert sha(RECORD/prior['archive'])==prior['sha256']
            z=zipfile.ZipFile(RECORD/prior['archive']);archives[prior['archive']]=z
        for name,z in archives.items():
            for row in json.loads(z.read('MANIFEST.json'))['files']:
                external[row['sha256']]=(row.get('archive',name),row['member'])
        previous=archives[priors[0]['archive']]
        previous_rows=json.loads(previous.read('MANIFEST.json'))['files']
        def old(label):
            row=next(e for e in previous_rows if e['path']==label)
            data=archives[row['archive']].read(row['member']) if 'archive' in row else previous.read(row['member'])
            assert hashlib.sha256(data).hexdigest()==row['sha256']
            return json.loads(data)
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));assert b['complete'];entries(opt,b,'component')
            add_artifact('native/'+opt+'-component.exe',b['executable'],b['executable_sha256'])
            folder=Path(b['executable']).parent
            for name,digest in b['modules'].items():add_artifact('component-modules/'+opt+'/'+name,folder/name,digest)
            for law in (0,1):
                r=load(RAW/(opt+f'-mode{law}-result.json'));component[opt,law]=r
                assert r['native']['returncode']==0 and 'CONTROLS' in r['native']['stdout'];seconds.append(r['native']['seconds'])
                for a in r['audits']:
                    residuals.extend(map(D,a['cell_residual_cm']+[a['pool_residual_cm'],a['inventory_cm']]))
                r=load(SATCOLD/(opt+f'-law{law}-result.json'));cold[opt,law]=r
                assert r['direct_sha256']==r['restored_sha256']
                for p in Path(r['folder']).iterdir():
                    if p.is_file():add_artifact('SAT-cold/'+opt+f'/law{law}/'+p.name,p)
                seconds.extend(e['seconds'] for e in r['runs'])
                for a in r['independent_spd_audits']:residuals.extend(map(D,a['cell_residual_cm']+[a['inventory_cm']]))
            neg=load(RAW/(opt+'-singular-base-control.json'))
            assert all(e['returncode']!=0 and 'native-solve-refused' in e['stdout'] for e in neg['runs'])
            for name in ('source','object','executable'):
                add_artifact('negative/'+opt+'/'+Path(neg[name]).name,neg[name],neg[name+'_sha256'])
            db=load(FMR/(opt+'-dependency-build.json'));assert db['complete'] and len(db['objects'])==185
            entries(opt,db,'FMR')
            for root,label in ((SATCOLD,'SAT-FMR'),(ACTIVECOLD,'active-FMR')):
                cb=load(root/(opt+'-build.json'));entries(opt,cb,label)
                add_artifact('native/'+opt+'-'+label+'.exe',cb['executable'],cb['executable_sha256'])
            current=load(FMR/(opt+'-fmr-result.json'))
            assert current['native']['stdout']==old('raw/'+opt+'-FMR-result.json')['native']['stdout']
            add_artifact('native/'+opt+'-active.exe',current['executable'],current['executable_sha256'])
            c=load(ACTIVECOLD/(opt+'-result.json'));assert c['corruption_controls']==19
            assert c['cold_sha256']==old('raw/'+opt+'-cold-result.json')['cold_sha256']
            seconds.extend(e['native']['seconds'] for e in c['records'])
            for p in Path(c['folder']).iterdir():
                if p.is_file():add_artifact('active-cold/'+opt+'/'+p.name,p)
        for law in (0,1):
            assert component['O0',law]['audits']==component['O2',law]['audits']
            assert cold['O0',law]['direct_sha256']==cold['O2',law]['direct_sha256']
            assert cold['O0',law]['checkpoint_sha256']==cold['O2',law]['checkpoint_sha256']
        assert max(seconds)<20 and max(map(abs,residuals))<D('2e-15')
        q=dict(status='SELECTED_NATIVE_SIGNED_SATURATED_CONTINUATION_AND_FMR_COLD_RESTART_QUALIFIED',
            compiler_sha256=sha(COMPILER),contract='SCIENCE03_NATIVE_SATURATED_CONTRACT.json',
            scope='One fixed standard pooled domain with nominal wall P1. Two1cm original-soil cells, actual macro stocks.04/.05cm, saturated matrix, closed top/bottom matrix flux, macro input1cm/day. Old-stock independent SPD pressure initial state; ordinary nonzero dt2^-12 must solve a different endpoint. Youngs and Ernst selected explicitly with separate parameter IDs.',
            implementation='Existing material provider and existing native Richards/FMR owner. Signed analytically integrated wet Darcy and dry Youngs/Ernst, actual candidate contact, explicitly configured Kh/cdarcy, no Phi or fictitious absorption clock. Append epoch0 physical frames; preserve closed references/source IDs. No capacity, source or mass tolerance relaxation.',
            linear_algebra='Actual local source derivative is placed in the tridiagonal base only on the inactive SAT branch; remaining full FD tangent uses the existing low-rank ABI. Algebraically identical full Jacobian, no pressure regularizer/compressibility. The actual deliberately unsplit negative has identical public ABI and refuses both laws because the source-free incompressible closed base is singular.',
            independent='75decimal frozen-binary input pressure coefficients and SPD2x2 solution. Native endpoint heads, signed wall flux, each matrix cell residual, macro balance and total water independently checked. This is a declared discretization/control, not a proof of arbitrary grids or all floating point/library inputs.',
            maximum_independent_residual_cm=str(max(map(abs,residuals))),
            component_work=[component['O0',law]['audits'][i]['counters'][1] for law in (0,1) for i in (0,1)],
            controls='Real late aggregate work refusal with limit work-1; accepted owner unchanged; shared-work smaller retry exactly equals fresh direct retry. Real capacity-excess rejection and retry, unset wet coefficient, undefined P mapping and invalid SAT starting pressure refuse. Wet/dry and zero-pressure signs/limits pass. Exact component decoding and same-state follow-up. Actual unsplit-base negative sources/objects/binaries/output retained.',
            actual_cold='Existing FMR/kernel transaction and same-platform full-owner file adapter: writer commits real native full/two-half steps, exports checkpoint and direct follow-up, exits. A new OS process with a fresh backend/owner reads, continues, writes. Whole final files and all identities/history/CRC are exact to direct and acrossO0/O2 for both laws. Independent endpoint SPD/cell/inventory audit passes.',
            active_preservation='Affected185-source FMR closure freshly reconciled/rebuilt, objects/modules/compiler/source identities checked. All prior active trial/refusal/budget/direct-retry/nomacro stdout is exact to the sealed phase evidence. Full active cold continued files remain exact to prior sealed bytes;19corrupt-file and existing identity/unsupported-store controls pass per optimization. Nonselected legacy/runtime branches remain unchanged.',
            budget='Each physical proposal retains20000actual work, native model calls20s. Compiler preparation is separate, individually20s except the existing bounded60s FMR orchestration unit. No cold-build-under20s claim.',
            maximum_native_route_seconds=max(seconds),maximum_backend_compilation_preparation_seconds=max(compiler_seconds),
            limitations='No located hydraulic saturation/release event, mixed active/inactive column, receding pool/drying, inherited old-Phi integration, evolving geometry, MB/multidomain/options, full history temporal metric, complete temporal/source/grid qualification, canonical admission or original/full application claim.',
            next='Qualify physical SAT spatial/steady limits and define/implement first phase events with shared root+source+closure work. Desaturation needs a real reactivation builder and inherited old-Phi max integration before mixed-phase/full applications; never seed an end root, average branch states, nudge theta or silently reset work.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        output=RECORD/'SCIENCE03_NATIVE_SATURATED_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
        contract=load(RECORD/q['contract']);contract['status']=q['status']
        contract['interface']='Existing configure/execute pooled provider receives optional explicit signed_saturated_config_t (SWSEP, per-nodeKh and wetcdarcy). Runtime derives it only from immutable matrix_sat template for an all-epoch0 column. No schema/codec change. Mixed phases and missing/inconsistent coefficients refuse atomically.'
        (RECORD/q['contract']).write_text(json.dumps(contract,indent=2)+'\n')
        files=[];blobs={};verified=set()
        def add(label,path):
            data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,bytes=len(data))
            if digest in external:
                name,member=external[digest]
                if digest not in verified:assert archives[name].read(member)==data;verified.add(digest)
                row.update(archive=name,member=member)
            else:
                row['member']='blobs/'+digest;blobs[row['member']]=data
            files.append(row)
        for root,label in ((RAW,'component'),(SATCOLD,'SAT-FMR'),(FMR,'active-FMR'),(ACTIVECOLD,'active-cold')):
            for p in sorted(root.glob('*.json')):add('raw/'+label+'/'+p.name,p)
            if root in (RAW,SATCOLD):
                for p in sorted(root.glob('*input.txt')):add('input/'+label+'/'+p.name,p)
        for label,p in artifacts.items():add(label,p)
        for p in sorted(source):add('source/'+p.relative_to(REPO).as_posix(),p)
        for name in ('run_science03_saturated_material.py','run_science03_saturated_cold.py',
            'run_science03_cold_material.py',Path(__file__).name):add('source/tests/macro_complete01/'+name,HERE/name)
        for name in (output.name,q['contract']):add('records/'+name,RECORD/name)
        archive=RECORD/'SCIENCE03_NATIVE_SATURATED_EVIDENCE.zip'
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors,
                external_blob_contract='Read archive-qualified rows from exact SHA256-checked accepted prior archive. All logical bytes actually read and verified.'),indent=2))
            for member,data in blobs.items():z.writestr(member,data)
        with zipfile.ZipFile(archive) as z:
            for row in files:
                data=(archives[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    finally:
        for z in archives.values():z.close()
    p=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),new_blobs=len(blobs),
        external_verified_logical_files=sum('archive' in f for f in files),all_logical_members_read_and_hash_verified=True,
        required_prior_archives=[p['archive'] for p in priors])
    (RECORD/'SCIENCE03_NATIVE_SATURATED_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['stage']=q['status'];status['current_hypothesis']=q['implementation']+' '+q['limitations']
    status['next_action']=q['next'];status['science03']['native_saturated_qualification']=output.name
    status['science03']['native_saturated_preservation']='SCIENCE03_NATIVE_SATURATED_PRESERVATION.json'
    status['interfaces_changed'].append(contract['interface']);(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','maximum_independent_residual_cm','component_work','maximum_native_route_seconds')}))
    print(json.dumps(p))


if __name__=='__main__':run()
