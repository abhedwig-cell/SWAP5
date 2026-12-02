"""Seal integrated root search, selected regressions and independent refined source."""
import hashlib
import json
import zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
from run_science03_fmr_material import RAW as FMR
from run_science03_arrival_cold import sealed
from audit_science03_time_refine import inventory

ROOT=PREVIOUS.parent/'adjacent-integrated'
RETRY=PREVIOUS.parent/'refine-retry-integrated'
SOURCE=PREVIOUS.parent/'refined-source'


def load(p):return json.loads(Path(p).read_text())


def run():
    name='SCIENCE03_ADJACENT_INTEGRATED_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
            for mod,digest in b.get('modules',{}).items():
                add('modules/'+label+'/'+mod,Path(b['executable']).parent/mod,digest)
    try:
        prior('SCIENCE03_REFINE_RETRY_EVIDENCE.zip')
        for opt in ('O0','O2'):
            compares=[];seconds=[];stats={}
            for action in ('grown-native','static-native','grown-cold','static-cold'):
                r=load(ROOT/action/(opt+'-result.json'));build(load(ROOT/action/(opt+'-build.json')),action+'/'+opt)
                oldpath={'grown-native':'raw/grown-interval/','static-native':'raw/grown-interval/legacy-native/',
                    'grown-cold':'raw/grown-cold/','static-cold':'raw/grown-interval/legacy-FMR/'}[action]
                old=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip',oldpath+opt+'-result.json'))
                if action.endswith('native'):
                    assert r['native']['returncode']==0 and r['native']['stdout']==old['native']['stdout']
                    seconds.append(r['native']['seconds']);compares.append(action+' exact stdout/work')
                else:
                    assert all(x['returncode']==0 for x in r['runs'])
                    for key in ('checkpoint_sha256','direct_sha256','restored_sha256'):assert r[key]==old[key]
                    assert len(r['independent_audit']['records'])==(12 if action=='grown-cold' else 15)
                    seconds.extend(x['seconds'] for x in r['runs']);compares.append(action+' exact native owners and independent sources/rows/inventory')
                stats[action]=r['status'] if 'status' in r else 'NATIVE_PASS'
            active=load(FMR/(opt+'-fmr-result.json'))
            old=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
            assert active['native']['returncode']==0 and active['native']['stdout']==old['native']['stdout']
            compares.append('active FMR and macro-free exact stdout');seconds.append(active['native']['seconds'])
            dep=load(FMR/(opt+'-dependency-build.json'));assert dep['complete'] and len(dep['objects'])==192
            build(dep,'FMR/'+opt);add('raw/FMR/'+opt+'-dependency-build.json',FMR/(opt+'-dependency-build.json'))
            add('raw/FMR/'+opt+'-fmr-result.json',FMR/(opt+'-fmr-result.json'))
            add('executables/FMR/'+opt+'.exe',active['executable'],active['executable_sha256'])
            b=load(RETRY/(opt+'-candidate-build.json'));assert not b['candidate_replacements'];build(b,'retry/'+opt)
            r=load(RETRY/(opt+'-result.json'));assert not r['candidate_test_only']
            old=json.loads(sealed('SCIENCE03_REFINE_RETRY_EVIDENCE.zip','raw/'+opt+'-result.json'))
            assert r['status']==old['status'] and r['retry_sha256']==old['retry_sha256']
            assert [x['stdout'] for x in r['runs']]==[x['stdout'] for x in old['runs']]
            folder=Path(r['folder'])
            for filename in ('step001-before.bin','step001-after.bin','refusal-owner.bin'):
                assert sha(folder/'reject-retry'/filename)==r['checkpoint_sha256']
            assert sha(folder/'reject-retry/retry.bin')==sha(folder/'direct/retry.bin')==r['retry_sha256']
            seconds.extend(x['seconds'] for x in r['runs']);rows=inventory(r['runs'])
            source=load(SOURCE/(opt+'-result.json'));assert source['status']=='INDEPENDENT_REFINED_EVENT_SOURCE_PASS'
            assert source['native']['returncode']==0;seconds.append(source['native']['seconds'])
            add('executables/refined-source/'+opt+'.exe',source['executable'],source['executable_sha256'])
            assert max(seconds)<20
            profiles[opt]=dict(comparisons=compares,status=stats,retry_sha256=r['retry_sha256'],
                refusal_checkpoint_sha256=r['checkpoint_sha256'],independent_retry_inventory=rows,
                refined_source_work=18886,refined_source_cut_iterations=64,refined_source_created_boxes=21,
                refined_source_reference_error=source['reference_error'],refined_source_rate_error=source['rate_error'],
                max_native_seconds=max(seconds))
        for key in ('retry_sha256','refusal_checkpoint_sha256','refined_source_reference_error','refined_source_rate_error'):
            assert profiles['O0'][key]==profiles['O2'][key]
        assert load(SOURCE/'O0-result.json')['native']['stdout']==load(SOURCE/'O2-result.json')['native']['stdout']
        tree(ROOT,'raw/regressions');tree(RETRY,'raw/retry');tree(SOURCE,'raw/refined-source')
        result=dict(status='BOUNDED_ADJACENT_NATIVE_SEARCH_INTEGRATED_WITH_PHASE_REFUSAL_AND_SOURCE_CHECK',profiles=profiles,
            source_parent='674bee17d3',implementation='Only existing grown-root adjacent_bracket now checks at most four successive native times near a root. Every evaluated neighbor is charged to the same20000counter, stays inside the bracket and closes only on actual opposite signs at adjacent days. Existing safeguarded Ridder, strict final source, terminal-left/closed-right preparation, phase path, fresh rows and inventory are unchanged. Static search/default selection/physical state/codec/source identity/flux/tolerances unchanged.',
            qualification='Fresh192-source FMR closure verifies all source/compiler/object/module bytes; only dependency suffix after the modified module recompiles. O0 checked/trapped and plain O2. Existing static/grown native output/work exact, static/grown FMR accepted/cold native owners exact, all selected independent source/row/inventory/CRC controls pass, active FMR/macro-free stdout exact. Genuine refined phase refusal and whole-owner rollback then direct smaller retry match the prior test-only candidate. No phase gate waived.',
            independent_source='One literal three-grown-support private arrival point independently reconstructed from exact accepted printed frames and actual private-half theta/stock diagnostics. Its continuous physical support uses real128 chronological reference and a different positive integration map. Uniform cubic and quartic young quadrature both genuinely exceed20000; original sources/binaries/inputs/results retained. Read-only diagnostics locate global uniform refinement as cost. Adaptive8/16positive Gauss leaf error sum meets the same1e-24comparison with18886work,64cut iterations,21createdboxes. This is a finite quadrature comparison and frozen-real source check, not formal all-quadrature/IEEE/ODE proof. The native family zero-crossing proof remains the regime certificate; no pool with admitted proposal work.',
            scope='The small root-search optimization is integrated only in the default-OFF experimental arrival route. Full/half phase disagreement still refuses, and closure-time convergence is not established by equal final SAT water/pressure. General history/time/grid/options/topology/dynamic geometry, canonical composition, original day65/66/full481Andelst/final coldstart/independent applications remain open.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        p=RECORD/'SCIENCE03_ADJACENT_INTEGRATED_QUALIFICATION.json';p.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',p)
        for label in ('run_science03_adjacent_regression.py','run_science03_refine_retry.py','science03_refine_retry_probe.f90',
            'run_science03_refined_source.py','science03_refined_source_oracle.f90','seal_science03_adjacent_integrated.py'):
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
        (RECORD/'SCIENCE03_ADJACENT_INTEGRATED_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
