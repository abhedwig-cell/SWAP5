"""Freeze physical seepage-zone correction, original negative and native preservation."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO, RECORD, COMPILER, sha
from run_science03_saturated_partition import RAW, HERE
from run_science03_saturated_material import RAW as COMPONENT
from run_science03_saturated_cold import RAW as SATCOLD
from run_science03_fmr_material import RAW as FMR
from run_science03_cold_material import RAW as ACTIVE


def load(p):return json.loads(Path(p).read_text())


def run():
    prior_names=('SCIENCE03_NATIVE_SATURATED_PRESERVATION.json','SCIENCE03_PHASE_STATE_PRESERVATION.json',
        'SCIENCE03_FMR_MATERIAL_PRESERVATION.json','SCIENCE03_MATERIAL_CODEC_PRESERVATION.json',
        'SCIENCE03_COLD_MATERIAL_PRESERVATION.json')
    priors=[load(RECORD/name) for name in prior_names];archives={};external={};artifacts={};sources=set();seconds=[]
    def artifact(label,path,digest=None):
        if digest is not None:assert sha(path)==digest,path
        artifacts[label]=Path(path)
    def dependencies(opt,b,label):
        for e in b['objects']:
            path=REPO/e['source'];assert sha(path)==e['source_sha256'];sources.add(path)
            artifact('objects/'+label+'/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e.get('modules',{}).items():artifact('modules/'+label+'/'+opt+'/'+Path(path).name,path,digest)
        artifact('native/'+label+'/'+opt+'.exe',b['executable'],b['executable_sha256'])
        for name,digest in b.get('modules',{}).items():
            path=Path(b['executable']).parent/name;artifact('modules/'+label+'/'+opt+'/'+name,path,digest)
    try:
        for prior in priors:
            assert sha(RECORD/prior['archive'])==prior['sha256']
            archives[prior['archive']]=zipfile.ZipFile(RECORD/prior['archive'])
        for name,z in archives.items():
            for row in json.loads(z.read('MANIFEST.json'))['files']:
                external[row['sha256']]=(row.get('archive',name),row['member'])
        old_z=archives[priors[0]['archive']];old_rows=json.loads(old_z.read('MANIFEST.json'))['files']
        def old(label):
            row=next(row for row in old_rows if row['path']==label)
            data=(archives[row['archive']] if 'archive' in row else old_z).read(row['member'])
            assert hashlib.sha256(data).hexdigest()==row['sha256'];return json.loads(data)
        partitions={};states={};cold={};residuals=[]
        for opt in ('O0','O2'):
            for mode in ('local','zone'):
                r=load(RAW/(opt+'-'+mode+'-result.json'));partitions[opt,mode]=r
                assert r['native']['returncode']==0;seconds.append(r['native']['seconds'])
                b=load(RAW/(opt+'-'+mode+'-build.json'))
                artifact('native/partition/'+opt+'-'+mode+'.exe',b['executable'],b['executable_sha256'])
                for label,digest in b['source_sha256'].items():assert sha(REPO/label)==digest;sources.add(REPO/label)
            assert partitions[opt,'zone']['factor_16_to_1']=='1'
            assert D(partitions[opt,'local']['factor_16_to_1'])>2
            negative=RAW/'initial-local-depth-negative';nb=load(negative/(opt+'-build.json'))
            artifact('native/initial-negative/'+opt+'.exe',nb['executable'],nb['executable_sha256'])
            for label,digest in nb['source_sha256'].items():
                p=negative/('original-process.f90' if label.startswith('src/') else 'original-probe.f90');assert sha(p)==digest
            b=load(COMPONENT/(opt+'-build.json'));assert b['complete'];dependencies(opt,b,'component')
            db=load(FMR/(opt+'-dependency-build.json'));assert db['complete'] and len(db['objects'])==185
            for e in db['objects']:
                assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
                sources.add(REPO/e['source']);artifact('objects/FMR/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
                for path,digest in e['modules'].items():artifact('modules/FMR/'+opt+'/'+Path(path).name,path,digest)
            for root,label in ((SATCOLD,'SAT-cold'),(ACTIVE,'active-cold')):dependencies(opt,load(root/(opt+'-build.json')),label)
            for law in (0,1):
                current=load(COMPONENT/(opt+f'-mode{law}-result.json'));states[opt,law]=current
                previous=old('raw/component/'+opt+f'-mode{law}-result.json')
                for a,before in zip(current['audits'],previous['audits']):
                    assert a['values']==before['values']
                    assert a['counters'][1]==before['counters'][1]+2*a['counters'][4]
                    residuals.extend(map(D,a['cell_residual_cm']+[a['pool_residual_cm'],a['inventory_cm']]))
                seconds.append(current['native']['seconds'])
                c=load(SATCOLD/(opt+f'-law{law}-result.json'));cold[opt,law]=c
                previous=old('raw/SAT-FMR/'+opt+f'-law{law}-result.json')
                assert c['checkpoint_sha256']==previous['checkpoint_sha256']
                assert c['direct_sha256']==c['restored_sha256']==previous['direct_sha256']
                for p in Path(c['folder']).iterdir():
                    if p.is_file():artifact('SAT-cold/'+opt+f'/law{law}/'+p.name,p)
                seconds.extend(e['seconds'] for e in c['runs'])
            c=load(ACTIVE/(opt+'-result.json'));previous=old('raw/active-cold/'+opt+'-result.json')
            assert c['cold_sha256']==previous['cold_sha256'] and c['corruption_controls']==19
            for p in Path(c['folder']).iterdir():
                if p.is_file():artifact('active-cold/'+opt+'/'+p.name,p)
            seconds.extend(e['native']['seconds'] for e in c['records'])
            r=load(FMR/(opt+'-fmr-result.json'));assert r['native']['stdout']==old('raw/active-FMR/'+opt+'-fmr-result.json')['native']['stdout']
            artifact('native/active/'+opt+'.exe',r['executable'],r['executable_sha256'])
            neg=load(COMPONENT/(opt+'-singular-base-control.json'))
            assert all(e['returncode']!=0 and 'native-solve-refused' in e['stdout'] for e in neg['runs'])
            for kind in ('source','object','executable'):artifact('negative/base/'+opt+'/'+Path(neg[kind]).name,neg[kind],neg[kind+'_sha256'])
        for mode in ('local','zone'):
            for key in ('rows','legacy_rows','manufactured','independent_closed_column_branches'):
                assert partitions['O0',mode].get(key,[])==partitions['O2',mode].get(key,[])
        for law in (0,1):
            assert states['O0',law]['audits']==states['O2',law]['audits']
            assert cold['O0',law]['direct_sha256']==cold['O2',law]['direct_sha256']
        assert max(seconds)<20
        manual=Path('C:/Users/Veldh012/swap431-contract06-work/sources/full_manual.txt')
        pdf=manual.with_name('manual_0.pdf');assert sha(pdf)==load(RECORD/'BLOCK06_PRIMARY_AUTHORITY.json')['sha256']
        text=manual.read_text(encoding='utf-8');start=text.index('Lateral infiltration into and exfiltration out of the saturated matrix')
        end=text.index('Lateral exfiltration out of the saturated matrix as interflow',start)
        excerpt=RAW/'manual-6.35-6.36.txt';excerpt.write_text(text[start:end],encoding='utf-8')
        original=Path(FMR.parent.parent/'macro-complete01-O2/original-worker-reference/build/swap-selected/macrorate.f90')
        data=original.read_text(encoding='utf-8-sig');start=data.index('      subroutine SATFLOW(')
        end=data.index('      end subroutine',start)+len('      end subroutine')
        extract=RAW/'original-SATFLOW.f90';extract.write_text(data[start:end]+'\n',encoding='utf-8')
        q=dict(status='PHYSICAL_SEEPAGE_ZONE_MAPPING_AND_SELECTED_NATIVE_PRESERVATION_QUALIFIED',
            contract='SCIENCE03_SEEPAGE_ZONE_CONTRACT.json',compiler_sha256=sha(COMPILER),source_checkpoint='2bf77320f0c383dda89b52c3e79b933969cd553e',
            authority=dict(manual_pdf_sha256=sha(pdf),manual_text_sha256=sha(manual),original_macrorate_sha256=sha(original),
                manually_viewed_physical_page=103,printed_page=101,rendered_page_sha256=sha(RAW/'manual-page103.png'),
                original_source_archive_sha256=sha(REPO/'reference/swap-4.3.1/source-archives/SWAP.ZIP')),
            finding='Actual original typed SATFLOW and native local-depth control both change total Ernst discharge by factor'+partitions['O0','local']['factor_16_to_1']+'when only the same2cm wall subdivision changes from1to16segments. ManualDseep is a physical zone depth, not numericalDZ. Youngs remains additive.',
            correction='Selected native provider explicitly computes the actual complete empty-zone depth from candidate contacts, charges every cell visit, and passes it to the same signed source. Ernst distributes the homogeneous zone conductance conservatively over each dry segment. Unqualified varying-Kh/diameter Ernst zones refuse before source evaluation. Existing native solver, state/schema/history, Kh/cdarcy identity, Youngs and wet Darcy are preserved.',
            partition='Fixed physical2cm dry wall, pressure.3cm, Kh1,d10,P1: total explicit-zone source exactly equal over1/2/4/8/16segments and O0/O2. No state/history alteration or model period.',
            spatial='Manufactured fixed2cm profile h(x)=.3+x and macro level-.2cm; wet Darcy difference exactly-.5. With D=.2 and kappa=Kh/(d^2/8+D^2+d*ln10*D/pi), continuum rate=-E*(.3+D)*(2-D)-kappa*(.3*D+D^2/2). Constant-cell-head source error exactly(E-kappa)*ell_dry*ell_wet/2 up to recorded rounding, hence <=abs(E-kappa)*H^2/8. Actual2/4/8/16/32cell native source sums satisfy this independent bound for both laws. Fully wet manufactured hydrostatic exchange is zero within2e-15cm/day at every selected grid. This is a source consistency proof/control, not complete native grid convergence.',
            branch='Independent75decimal closed-column SPD pressure systems at the same physical macro level-.2cm have positive heads at2/4cells and negative upper heads at8/16cells for both laws. Positive pivots and residuals below1e-68 retained. A fixed-physical-case native refinement therefore requires mixed active/inactive phases; no clamping or all-SAT convergence claim.',
            preservation='Fresh affected185-source FMR dependency closure. Both selected native SAT endpoints, entire closed/material history and full cold checkpoint/follow-up files stay exact to accepted prior evidence, O0/O2. Whole-zone scan adds exactly2*source_evaluations to two-cell component work; counters not concealed. Real work/capacity refusal, rollback, direct smaller retry, component decoding and separate-process cold continuation pass. Prior active FMR stdout and full active cold files remain exact;19file-corruption cases per optimization pass.',
            component_work=[states['O0',law]['audits'][i]['counters'][1] for law in (0,1) for i in (0,1)],
            maximum_independent_inventory_residual_cm=str(max(map(abs,residuals))),maximum_native_route_seconds=max(seconds),
            budgets='20000actual work per physical proposal,20s per native/model invocation,64root/256box caps unchanged. Compiler preparation separately bounded/recorded. No broad solver campaign or original periods.',
            limitations='Homogeneous single connected P1 seepage zone only. Mixed phases, located saturation/desaturation events, initial inherited-Phi max integration, receding pool/drying, heterogeneous/MB/perched/geometry mapping, full temporal/source/grid/application and canonical gates remain open.',
            next='Implement and qualify native phase-event/initial-activation ownership and inherited max-law integration in the same architecture; then mixed-column spatial qualification and original day65/66/full applications. Do not repair a physically inadmissible refined branch with a Jacobian tweak.',
            original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        output=RECORD/'SCIENCE03_SEEPAGE_ZONE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
        contract=load(RECORD/q['contract']);contract['status']=q['status'];(RECORD/q['contract']).write_text(json.dumps(contract,indent=2)+'\n')
        files=[];blobs={};verified=set()
        def add(label,path):
            content=Path(path).read_bytes();digest=hashlib.sha256(content).hexdigest();row=dict(path=label,sha256=digest,bytes=len(content))
            if digest in external:
                name,member=external[digest]
                if digest not in verified:assert archives[name].read(member)==content;verified.add(digest)
                row.update(archive=name,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=content
            files.append(row)
        for root,label in ((RAW,'partition'),(COMPONENT,'component'),(SATCOLD,'SAT-FMR'),(FMR,'active-FMR'),(ACTIVE,'active-cold')):
            for p in sorted(root.glob('*.json')):add('raw/'+label+'/'+p.name,p)
        for p in sorted((RAW/'initial-local-depth-negative').iterdir()):add('raw/initial-negative/'+p.name,p)
        for label,p in artifacts.items():add(label,p)
        for p in sorted(sources):add('source/'+p.relative_to(REPO).as_posix(),p)
        for name in ('run_science03_saturated_partition.py',Path(__file__).name):add('source/tests/macro_complete01/'+name,HERE/name)
        add('authority/manual-6.35-6.36.txt',excerpt);add('authority/original-SATFLOW.f90',extract)
        add('authority/manual-page103.png',RAW/'manual-page103.png')
        for name in (output.name,q['contract']):add('records/'+name,RECORD/name)
        archive=RECORD/'SCIENCE03_SEEPAGE_ZONE_EVIDENCE.zip'
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=priors,
                external_blob_contract='Read archive-qualified rows from exact SHA256-checked accepted prior archive. All logical bytes read and verified.'),indent=2))
            for member,content in blobs.items():z.writestr(member,content)
        with zipfile.ZipFile(archive) as z:
            for row in files:
                content=(archives[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(content)==row['bytes'] and hashlib.sha256(content).hexdigest()==row['sha256']
    finally:
        for z in archives.values():z.close()
    preservation=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),new_blobs=len(blobs),
        external_verified_logical_files=sum('archive' in r for r in files),all_logical_members_read_and_hash_verified=True,
        required_prior_archives=[p['archive'] for p in priors])
    (RECORD/'SCIENCE03_SEEPAGE_ZONE_PRESERVATION.json').write_text(json.dumps(preservation,indent=2)+'\n')
    s=load(RECORD/'STATUS.json');s['stage']=q['status'];s['current_hypothesis']=q['finding']+' '+q['correction']+' '+q['limitations']
    s['next_action']=q['next'];s['science03']['seepage_zone_qualification']=output.name
    s['science03']['seepage_zone_preservation']='SCIENCE03_SEEPAGE_ZONE_PRESERVATION.json'
    s['interfaces_changed'].append('Optional explicit physical seepage-zone depth in signed SAT source; selected provider supplies candidate whole-zone depth with charged scan. Heterogeneous Ernst zones explicitly refuse pending their physical mapping.')
    (RECORD/'STATUS.json').write_text(json.dumps(s,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','component_work','maximum_native_route_seconds')}));print(json.dumps(preservation))


if __name__=='__main__':run()
