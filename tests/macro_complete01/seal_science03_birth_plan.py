"""Preserve immutable chronological preparation, literal controls and remaining frontier."""
import hashlib
import json
import zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
from run_science03_fmr_material import RAW as FMR
from run_science03_arrival_cold import sealed
from audit_science03_time_refine import inventory

UNIT=PREVIOUS.parent/'birth-plan'
CONT=PREVIOUS.parent/'birth-plan-continuation'
REG=PREVIOUS.parent/'birth-plan-regression'


def load(p):return json.loads(Path(p).read_text())


def run():
    name='SCIENCE03_BIRTH_PLAN_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_RETRY_CONTINUE_EVIDENCE.zip')
        for opt in ('O0','O2'):
            unit=load(UNIT/(opt+'-result.json'));assert unit['native']['returncode']==0
            assert 'BIRTH_PLAN_LITERAL_QUERIES_AND_GUARDS_PASS' in unit['native']['stdout']
            lines=[t.split() for t in unit['native']['stdout'].splitlines()]
            queries=[t[1:] for t in lines if t and t[0]=='BIRTH_PLAN_QUERY'];assert len(queries)==20
            compare=next(t[1:] for t in lines if t[0]=='BIRTH_PLAN_SOURCE_COMPARE')
            assert compare[0]==compare[1] and compare[2]==compare[3] and compare[4]==compare[5]
            build(load(UNIT/(opt+'-build.json')),'unit/'+opt)
            r=load(CONT/(opt+'-result.json'));assert r['status']=='OWN_RETRY_CONTINUATION_REFUSED_REQUIRES_DIAGNOSIS'
            old=load(PREVIOUS.parent/'retry-continue'/(opt+'-result.json'))
            assert r['retry_sha256']==old['retry_sha256']
            root=Path(r['folder'])
            for mode in ('write','read'):
                for label in ('step002-before.bin','step002-after.bin','refusal-owner.bin'):
                    assert sha(root/mode/label)==r['retry_sha256']
            d=load(CONT/(opt+'-diagnostic.json'));assert d['diagnostics_only'] and d['public_modules_exact']
            assert d['native']['stdout']==r['runs'][0]['stdout']
            records=[t.split()[1:] for t in d['native']['stderr'].splitlines() if t.lstrip().startswith('REFINE_ROOT_PREPARATION')]
            assert len(records)==1 and records[0][0]=='18692'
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
                earlier=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip',oldpath+opt+'-result.json'))
                if action=='grown-native':
                    def physical(stdout):
                        return '\n'.join(l for l in stdout.splitlines() if not l.startswith((' GROWN_INTERVAL_STATUS',
                            'GROWN_INTERVAL_WORK','GROWN_INTERVAL_REFUSAL_RETRY')))
                    assert current['native']['returncode']==0 and physical(current['native']['stdout'])==physical(earlier['native']['stdout'])
                    assert '    8362' in current['native']['stdout']
                    comparisons.append('grown native physical output exact; work8483->8362; genuine late refusal/direct smaller retry retained')
                elif action=='static-native':
                    assert current['native']['returncode']==0 and current['native']['stdout']==earlier['native']['stdout']
                    comparisons.append('static native stdout/work exact')
                else:
                    assert all(x['returncode']==0 for x in current['runs'])
                    for key in ('checkpoint_sha256','direct_sha256','restored_sha256'):assert current[key]==earlier[key]
                    assert len(current['independent_audit']['records'])==(12 if action=='grown-cold' else 15)
                    comparisons.append(action+' exact accepted/cold native bytes and independent rows/sources/inventories')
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
            profiles[opt]=dict(queries=queries,source_compare=compare,comparisons=comparisons,
                retry_sha256=r['retry_sha256'],remaining_root=records[0],independent_inventory=inventory(r['runs']),max_native_seconds=max(seconds))
        for key in ('queries','source_compare','retry_sha256','remaining_root'):assert profiles['O0'][key]==profiles['O2'][key]
        tree(UNIT,'raw/unit');tree(CONT,'raw/continuation');tree(REG,'raw/regressions')
        result=dict(status='IMMUTABLE_CHRONOLOGICAL_BIRTH_PLAN_QUALIFIED_REMAINING_BUDGET_FRONTIER',profiles=profiles,
            source_parent='0ec0a55e33',implementation='Existing opaque grown-arrival scratch context retains validated owner/config and prepares fixed constant-geometry factors, completed-frame amplitudes and anchored ages once. Public read-only birth_reference evaluates the exact original partial affine frame and positive pair sums. Context pins all source identity/owner/revision/lineage/config/horizon via existing exact match; failed preparation invalidates prior context. No accepted raw history truncation, wall atomization, schema/codec/default/physical source change.',
            bounds='Prepared amplitude uses the literal original floating multiplication/division order; query ages retain (query-anchor)+age_at_anchor, never rounded absolute births. Original32eps per positive contribution and pair-sum depth allowance are reproduced. Twenty literal boundary/interior queries have identical reference/error bits and contribution counts. Matched-horizon grown source rate/reference/error bits are exact. All real constructor/query work and failed preflights remain charged in one20000counter, with every fresh terminal/closure/phase/remainder gate unchanged.',
            negative_controls='Wrong exact config, owner, future query/source horizons, genuine late query failure followed by exact direct retry, failed preparation invalidating an old plan, and inconsistent geometry all refuse O0/O2. Initial test wrongly required full source equivalence between differently prepared future cache horizons; its two-ULP reference and changed conservative error allowance were within original cache bounds. Original source/binary/input/results and the corrected matched-horizon test are retained. No production tolerance was relaxed.',
            qualification='Fresh192-source ABI closure, O0 checked/trapped and plain O2; selected static/grown native/FMR independent rows, source/inventory/CRC and cold owners qualified. Added contribution counters are truthful; latest unit and regressions rebuilt afterward. Existing physical output/native owners exact; smaller work numbers explicitly retained.',
            remaining='Own smaller retry and restart still match, but the next complete proposal exhausts20000. Root work drops19613->18692, leaving128? No acceptance inferred: actual preparation starts18709 and its fresh source consumes remaining1290 before refusal. This is bounded useful reuse, not a fully scalable history/event producer or time-convergence certificate.',
            next='A separate contract analysis is needed for same-state ownership of the final source evaluation between locator and preparation. The invariant is an exact-owner/point/parameters fresh source plus independent rows/inventory; do not silently replace fresh evaluation by an unkeyed cached result. Establish whether one private, identity-bound freshly minted source receipt can be consumed without duplicate execution, while keeping all state/config/horizon/error/budget/rollback gates. Do not implement or claim that admission before its contract and wrong-owner/point/parameter/horizon/late-budget controls are defined. General history/time/grid/topology/options/canonical/original/independent applications remain open.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        result['remaining']=result['remaining'].replace('leaving128? No acceptance inferred: ','with no acceptance inferred: ')
        p=RECORD/'SCIENCE03_BIRTH_PLAN_QUALIFICATION.json';p.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',p)
        for label in ('run_science03_birth_plan.py','science03_birth_plan_probe.f90','run_science03_adjacent_regression.py','seal_science03_birth_plan.py'):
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
        (RECORD/'SCIENCE03_BIRTH_PLAN_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
