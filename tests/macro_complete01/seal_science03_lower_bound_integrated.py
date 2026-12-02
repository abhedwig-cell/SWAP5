"""Preserve native source-bound integration, controls and truthful independent audit limits."""
import hashlib,json,zipfile,zlib
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
from run_science03_fmr_material import RAW as FMR
from run_science03_arrival_cold import sealed
from audit_science03_time_refine import inventory
CONT=PREVIOUS.parent/'lower-bound-integrated';PHASE=PREVIOUS.parent/'lower-bound-phase-retry'
REG=PREVIOUS.parent/'lower-bound-regression';EVENT=PREVIOUS.parent/'five-event';SOURCE=PREVIOUS.parent/'lower-bound-source'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_LOWER_BOUND_INTEGRATED_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_LOWER_BOUND_EVIDENCE.zip')
        for opt in ('O0','O2'):
            r=load(CONT/(opt+'-result.json'));assert r['status']=='TWO_SMALL_COMMITS_COVER_REFUSED_WINDOW_COLD_EXACT'
            assert all(x['returncode']==0 for x in r['runs'])
            c=load(CONT/(opt+'-diagnostic.json'));assert c['diagnostics_only'] and c['public_modules_exact']
            assert c['native']['stdout']==r['runs'][0]['stdout']
            root=Path(r['folder']);files={}
            for p in root.rglob('*.bin'):
                data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little');files[p.relative_to(root).as_posix()]=sha(p)
            assert files['write/continued.bin']==files['read/continued.bin']=='1328af55a6c7a102f3f7c06aa8cadf9b5cd686da5fea2108226fdc3224e82b54'
            for where in ('write','read'):
                for before in (root/where).glob('step*-before.bin'):
                    assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
            rows=inventory(r['runs']);assert rows
            build(load(CONT/(opt+'-build.json')),'continuation/'+opt)
            for e in {e['original']:e for e in c['replacements']}.values():
                add('private/'+opt+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                add('private/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            add('executables/'+opt+'-diagnostic.exe',c['executable'],c['executable_sha256'])
            phase=load(PHASE/(opt+'-result.json'));assert phase['status']=='REFINE_TRUE_PHASE_REFUSAL_ROLLBACK_SMALLER_RETRY_EXACT'
            assert all(x['returncode']==0 for x in phase['runs'])
            original=load(PREVIOUS.parent/'refine-retry-integrated'/(opt+'-result.json'))
            assert phase['retry_sha256']==original['retry_sha256']==r['retry_sha256']
            build(load(PHASE/(opt+'-build.json')),'phase/'+opt)
            comparisons=[];seconds=[x['seconds'] for x in r['runs']+phase['runs']]+[c['native']['seconds']]
            for action in ('grown-native','static-native','grown-cold','static-cold'):
                current=load(REG/action/(opt+'-result.json'));build(load(REG/action/(opt+'-build.json')),action+'/'+opt)
                oldpath={'grown-native':'raw/grown-interval/','static-native':'raw/grown-interval/legacy-native/',
                    'grown-cold':'raw/grown-cold/','static-cold':'raw/grown-interval/legacy-FMR/'}[action]
                old=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip',oldpath+opt+'-result.json'))
                if action=='grown-native':
                    def physical(stdout):return '\n'.join(l for l in stdout.splitlines() if not l.startswith((
                        ' GROWN_INTERVAL_STATUS','GROWN_INTERVAL_WORK','GROWN_INTERVAL_REFUSAL_RETRY')))
                    assert current['native']['returncode']==0 and physical(current['native']['stdout'])==physical(old['native']['stdout'])
                    comparisons.append('grown native physical output exact;7588->6648work, actual late refusal and direct smaller retry pass')
                elif action=='static-native':
                    assert current['native']['returncode']==0 and current['native']['stdout']==old['native']['stdout']
                    comparisons.append('static native stdout and work exact, including established out-of-horizon refusal code')
                else:
                    assert all(x['returncode']==0 for x in current['runs'])
                    for key in ('checkpoint_sha256','direct_sha256','restored_sha256'):assert current[key]==old[key]
                    comparisons.append(action+' exact accepted/full owner restart and independent process audit')
                seconds.extend([current['native']['seconds']] if 'native' in current else [x['seconds'] for x in current['runs']])
            active=load(FMR/(opt+'-fmr-result.json'))
            old=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
            assert active['native']['returncode']==0 and active['native']['stdout']==old['native']['stdout']
            dep=load(FMR/(opt+'-dependency-build.json'));assert dep['complete'] and len(dep['objects'])==192;build(dep,'FMR/'+opt)
            add('raw/FMR/'+opt+'-dependency-build.json',FMR/(opt+'-dependency-build.json'))
            add('raw/FMR/'+opt+'-fmr-result.json',FMR/(opt+'-fmr-result.json'))
            add('executables/FMR/'+opt+'.exe',active['executable'],active['executable_sha256'])
            event=load(EVENT/(opt+'-result.json'));assert event['native']['returncode']==0
            for key in ('source','object','executable','input'):add('event/'+opt+'/'+key,event[key],event[key+'_sha256'])
            for e in event['reused_objects']:
                add('event/source/'+e['source'],REPO/e['source'],e['source_sha256'])
                add('event/objects/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            finite=load(EVENT/(opt+'-audit.json'));assert finite['native_physical_contract_passed'] and not finite['old_fixture_target_passed']
            assert finite['oracle_work']==19193 and finite['oracle_created_boxes']==14
            for kind in ('','-adaptive','-polynomial'):
                oracle=load(SOURCE/(opt+kind+'-result.json'))
                add('oracle/executable/'+opt+kind+'.exe',oracle['executable'],oracle['executable_sha256'])
                seconds.append(oracle['native']['seconds'])
                if kind: add('oracle/source/'+opt+kind+'.f90',oracle['source'],oracle['source_sha256'])
                else: assert oracle['native']['returncode']!=0 and 'independent source-work cap' in oracle['native']['stdout']+oracle['native']['stderr']
                if kind=='-adaptive':assert oracle['native']['returncode']!=0
                if kind=='-polynomial':assert oracle['native']['returncode']==0 and oracle['status']=='INDEPENDENT_FIVE_GROWN_EVENT_SOURCE_COMPARISON_FAIL'
            seconds.extend([active['native']['seconds'],event['native']['seconds']]);assert max(seconds)<20
            profiles[opt]=dict(native_files=files,independent_inventory=rows,comparisons=comparisons,
                phase_retry_sha256=phase['retry_sha256'],finite_event_audit=finite,max_native_seconds=max(seconds))
        for key in ('native_files','finite_event_audit','phase_retry_sha256'):
            assert profiles['O0'][key]==profiles['O2'][key]
        for folder,label in ((CONT,'continuation'),(PHASE,'phase'),(REG,'regression'),(EVENT,'event'),(SOURCE,'source')):tree(folder,'raw/'+label)
        result=dict(status='LOWER_SIGN_NATIVE_CONTINUATION_RESTART_AND_REAL_PHASE_ROLLBACK_RETRY_QUALIFIED_FINITE_EVENT_ERROR_CONTRACT_PASS',
            source_parent='f17a21b6c1',profiles=profiles,
            implementation='Qualified private minimum integrated in the incumbent default-OFF arrival locator. Necessary upper-negative sign first; cheap separately typed conservative positive lower sign seeds safeguarded interpolation only. Any final or neighboring lower endpoint still carrying a bound is evaluated freshly; final upper source mint and terminal closure/phase/rows/inventory stay fresh. Failed/nonpositive bound falls back with paid work retained, bound exhaustion refuses. Existing boundary-root-not-bracketed refusal code is retained. No accepted state/codec, physical law, budget/tolerance or default selection changed.',
            native='Same literal own retry window now accepts O0/O2 within20seconds and a19557work actual proposal, with exact separately read own native final owner. Private-vs-integrated final SHA exact. Native process replay of exact five-grown-frame prefix localizes at19153work; final actual opposite signed adjacent days and unchanged point source/uncertainty. Existing static stdout/work and static/grown cold bytes remain exact, grown native work7588->6648. Original earlier full/two-half discrete phase disagreement still truly refuses at12714work; exact rollback then direct smaller retry match. Active/macro-free controls exact.',
            independent='Decimal80 inventories and fresh actual native event snapshots are compared with an independent real128 chronological source. Uniform past integration genuinely exhausts20000; adaptive sqrt(age) past integration preserves its1e-24 threshold and saves work. Rational young mapping still exhausts. The derived monotone polynomial F(x)=5*x^4-4*x^5 has Fprime=20*x^3*(1-x)>0, order4 at0 and order2 at1, regularizing endpoint behavior without rational-map complex poles. Positive8/16 adaptive rules finish unchanged1e-24 thresholds at19193work and14totalcreatedboxes, O0/O2 exact.',
            retained_negative='The inherited fixture-only2e-18 absolute rate target fails: actual binary64-vs-real128 difference4.3986874032e-18=0.6339176624ULP, one ULP between native and rounded independent result. It remains FAIL in raw comparison and audit; no assertion silently broadened. Independent amount difference2.2286420400e-24cm is within the native source uncertainty5.6448289816e-22cm. Actual independent upper/lower cell and pool residuals about6.29e-18cm pass existing2e-15cm, inventory about1.67e-24cm passes2e-14cm. This finite agreement within the actual native error contract is not a rigorous libm/all-quadrature/global-ODE certificate.',
            scientific_scope='One declared fixed two-cell/default-rational/Ksat/source-free family with chronological continuous birth supports. Full-owner rollback/restart and pointwise balances are qualified, not general temporal/grid/options/topology/dynamic-geometry or field admission. Closed epoch time/reference are still outside the full/half temporal metric. Source model remains experimental and whole scientific routeC; original day66 rootUNKNOWN.',
            next='Continue the newly accepted own checkpoint through the short saturated remainder to the same fixed refinement endpoint, with exact native restart O0/O2 and independent signed-source/cell/inventory audit. Then assess event/history-sensitive temporal convergence and the next missing independent process/grid benchmark before longer original field applications. Reconcile canonical before integration. No broad solver campaign.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_LOWER_BOUND_INTEGRATED_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_lower_bound_source.py','science03_lower_bound_source_oracle.f90',
            'science03_lower_bound_polynomial_oracle.f90','science03_five_event_probe.f90','run_science03_five_event.py',
            'audit_science03_five_event.py','seal_science03_lower_bound_integrated.py'):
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
        (RECORD/'SCIENCE03_LOWER_BOUND_INTEGRATED_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
