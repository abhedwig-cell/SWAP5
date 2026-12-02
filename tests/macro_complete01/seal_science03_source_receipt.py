"""Preserve fresh point ownership, all guards and the actual remaining FMR refusal."""
import hashlib
import json
import zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
from run_science03_fmr_material import RAW as FMR
from run_science03_arrival_cold import sealed
from audit_science03_time_refine import inventory

UNIT=PREVIOUS.parent/'source-receipt'
CONT=PREVIOUS.parent/'source-receipt-continuation'
REG=PREVIOUS.parent/'source-receipt-regression'


def load(p):return json.loads(Path(p).read_text())


def run():
    name='SCIENCE03_SOURCE_RECEIPT_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
    def tree(root,label):
        for p in root.rglob('*'):
            if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p)
    def build(b,label):
        for e in b['objects']:
            add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
            add('objects/'+label+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e.get('modules',{}).items():add('modules/'+label+'/'+Path(path).name,path,digest)
        if 'executable' in b:
            add('executables/'+label+'.exe',b['executable'],b['executable_sha256'])
            for mod,digest in b.get('modules',{}).items():add('modules/'+label+'/'+mod,Path(b['executable']).parent/mod,digest)
    try:
        prior('SCIENCE03_SOURCE_OWNERSHIP_EVIDENCE.zip')
        for opt in ('O0','O2'):
            unit=load(UNIT/(opt+'-result.json'));assert unit['native']['returncode']==0
            tokens=[t.split() for t in unit['native']['stdout'].splitlines() if t.strip()]
            refused=[int(t[1]) for t in tokens if t[0]=='SOURCE_RECEIPT_BINDING_REFUSED']
            assert refused==list(range(1,36))
            case=next(t[1:] for t in tokens if t[0]=='SOURCE_RECEIPT_PASS')
            assert case[:5]==['673','781','2322','1547','1546']
            build(load(UNIT/(opt+'-build.json')),'unit/'+opt)
            r=load(CONT/(opt+'-result.json'));assert r['status']=='OWN_RETRY_CONTINUATION_REFUSED_REQUIRES_DIAGNOSIS'
            assert len(r['runs'])==2 and all(x['returncode']!=0 for x in r['runs'])
            earlier=load(PREVIOUS.parent/'birth-plan-continuation'/(opt+'-result.json'))
            assert r['retry_sha256']==earlier['retry_sha256']
            for mode in ('write','read'):
                for label in ('step002-before.bin','step002-after.bin','refusal-owner.bin'):
                    assert sha(Path(r['folder'])/mode/label)==r['retry_sha256']
            d=load(CONT/(opt+'-diagnostic.json'));assert d['diagnostics_only'] and d['public_modules_exact']
            assert d['native']['stdout']==r['runs'][0]['stdout']
            diagnostics=[t.split()[1:] for t in d['native']['stderr'].splitlines() if t.lstrip().startswith('ARRIVAL_PREFLIGHT_DIAGNOSTIC')]
            complete=[t for t in diagnostics if t[0]=='1'];assert len(complete)==1 and complete[0][1]=='19234'
            failed_half=[t for t in diagnostics if float(t[-2])==1+3*2**-19 and float(t[-1])==2**-20]
            assert len(failed_half)==1 and failed_half[0][1]=='7858' and 'boundary-root-not-bracketed' in failed_half[0]
            assert '20001          14 work-limit' in r['runs'][0]['stdout']
            rows=inventory(r['runs']);assert any(t['event'] for t in rows)
            build(load(CONT/(opt+'-build.json')),'continuation/'+opt)
            for e in {e['original']:e for e in d['replacements']}.values():
                add('private/'+opt+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                add('private/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            add('executables/'+opt+'-diagnostic.exe',d['executable'],d['executable_sha256'])
            comparisons=[];seconds=[unit['native']['seconds'],d['native']['seconds']]+[x['seconds'] for x in r['runs']]
            for action in ('grown-native','static-native','grown-cold','static-cold'):
                current=load(REG/action/(opt+'-result.json'));build(load(REG/action/(opt+'-build.json')),action+'/'+opt)
                oldpath={'grown-native':'raw/grown-interval/','static-native':'raw/grown-interval/legacy-native/',
                    'grown-cold':'raw/grown-cold/','static-cold':'raw/grown-interval/legacy-FMR/'}[action]
                old=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip',oldpath+opt+'-result.json'))
                if action=='grown-native':
                    def physical(stdout):return '\n'.join(l for l in stdout.splitlines() if not l.startswith((
                        ' GROWN_INTERVAL_STATUS','GROWN_INTERVAL_WORK','GROWN_INTERVAL_REFUSAL_RETRY')))
                    assert current['native']['returncode']==0 and physical(current['native']['stdout'])==physical(old['native']['stdout'])
                    assert '    7588' in current['native']['stdout']
                    comparisons.append('grown native physical output exact; work8362->7588; genuine late rejection and direct smaller retry pass')
                elif action=='static-native':
                    assert current['native']['returncode']==0 and current['native']['stdout']==old['native']['stdout']
                    comparisons.append('static native stdout/work exact')
                else:
                    assert all(x['returncode']==0 for x in current['runs'])
                    for key in ('checkpoint_sha256','direct_sha256','restored_sha256'):assert current[key]==old[key]
                    assert len(current['independent_audit']['records'])==(12 if action=='grown-cold' else 15)
                    comparisons.append(action+' exact accepted/cold native owners with independent source/rows/inventory/CRC')
                seconds.extend([current['native']['seconds']] if 'native' in current else [x['seconds'] for x in current['runs']])
            active=load(FMR/(opt+'-fmr-result.json'))
            old=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
            assert active['native']['returncode']==0 and active['native']['stdout']==old['native']['stdout']
            comparisons.append('active FMR/macro-free stdout exact');seconds.append(active['native']['seconds'])
            dep=load(FMR/(opt+'-dependency-build.json'));assert dep['complete'] and len(dep['objects'])==192
            build(dep,'FMR/'+opt);add('raw/FMR/'+opt+'-dependency-build.json',FMR/(opt+'-dependency-build.json'))
            add('raw/FMR/'+opt+'-fmr-result.json',FMR/(opt+'-fmr-result.json'))
            add('executables/FMR/'+opt+'.exe',active['executable'],active['executable_sha256'])
            assert max(seconds)<20
            profiles[opt]=dict(unit_case=case,binding_refusals=refused,comparisons=comparisons,
                retry_sha256=r['retry_sha256'],complete_private_interval=complete[0],failed_half_preflight=failed_half[0],
                independent_inventory=rows,max_native_seconds=max(seconds))
        for key in ('unit_case','retry_sha256','complete_private_interval','failed_half_preflight'):
            assert profiles['O0'][key]==profiles['O2'][key]
        tree(UNIT,'raw/unit');tree(CONT,'raw/continuation');tree(REG,'raw/regressions')
        result=dict(status='FRESH_POINT_SOURCE_RECEIPT_QUALIFIED_FULL_PRIVATE_EVENT_FITS_FMR_HALF_STILL_REFUSES',
            source_parent='2a3badfe19',profiles=profiles,
            implementation='Existing runtime preparation module owns a private-field stack-local evaluation receipt. Only its minting wrapper executes the native grown source, records full original macro/matrix and parameter identity, immutable source context, point/Kh/shape/quadrature and exact mint-end prefix, and then exposes a valid receipt. Locator final fresh query remains mandatory. Receiver validates all bindings, charges each binding stage, consumes once and never charges the already-paid kernel twice. Entry invalidation protects every early preparation failure. No accepted state/codec, global cache, physical law, tolerance, budget or static/default route change.',
            qualification='35 empty/owner/parameter/matrix/node/lineage/revision/epoch/source-identity/config/point/Kh/shape/both-quadrature/shape/horizon/unpaid-prefix/consumed/late-binding/early-native-failure controls refuse O0/O2. Genuine late mint invalidates an old receipt. Fresh ordinary and receipt terminal preparations have exact macro, matrix, source, error, rows, raw reference, closure and independent inventory bits; work2322->1547. Genuine late preparation refuses without candidate. Native whole grown late rejection/direct smaller retry and existing actual FMR commit/cold baselines remain qualified; fresh192-source closure, O0 checked/trapped and plain O2.',
            actual='The literal own retry checkpoint remains exact. Its full private event+SAT interval now completes at19234work, including fresh raw-reference/closure/phase/remainder/whole rows and inventory. This is not a host commit: the FMR first-half route subsequently rejects at20001work with14completed ordinary source evaluations. It first spent7858work proving no native arrival bracket. Both direct and own-restarted FMR refuse with no candidate and exact full-owner byte preservation. No temporal convergence, completed window or accepted new half state is claimed.',
            next='Diagnose/qualify the necessary upper-sign test as a preflight ordering decision in the same original context: a valid upper residual>=0 already violates the required strict upper-negative bracket condition, so the expensive lower evaluation cannot make that bracket admissible. Preserve every actual source evaluation/error, strict sign/root/fresh gate and one shared20000counter, and do not claim root nonexistence. Test a private ordering-only candidate before changing working source; report real FMR admission/refusal, exact ownership and direct/restart equivalence. General history/time/grid/topology/options/canonical/original/independent applications remain open.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        p=RECORD/'SCIENCE03_SOURCE_RECEIPT_QUALIFICATION.json';p.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',p)
        for label in ('run_science03_source_receipt.py','science03_source_receipt_probe.f90','seal_science03_source_receipt.py'):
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
        (RECORD/'SCIENCE03_SOURCE_RECEIPT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
