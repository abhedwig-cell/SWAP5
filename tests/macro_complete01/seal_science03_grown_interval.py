"""Preserve actual grown native composition, FMR commit, rollback and own restart."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,sha
from run_science03_grown_interval import RAW as NATIVE
from run_science03_grown_cold import RAW as COLD
from run_science03_fmr_material import RAW as FMR
from run_science03_arrival_cold import sealed


def load(p):return json.loads(Path(p).read_text())


def run():
    archive='SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip';opened={};external={};artifacts={};profiles={};seconds=[];comparisons=[]
    def prior(name):
        if name in opened:return
        record=load(RECORD/name.replace('_EVIDENCE.zip','_PRESERVATION.json'))
        assert sha(RECORD/name)==record['sha256']
        z=zipfile.ZipFile(RECORD/name);opened[name]=z
        for r in json.loads(z.read('MANIFEST.json'))['files']:
            owner=r.get('archive',name)
            if owner!=name:prior(owner)
            external[r['sha256']]=(owner,r['member'])
    def add(label,path,digest=None):
        if digest:assert sha(path)==digest,str(path)
        artifacts[label]=Path(path)
    def tree(root,label):
        for p in root.rglob('*'):
            if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p)
    def build(b,label,opt):
        for e in b['objects']:
            add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
            add('objects/'+label+'/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e.get('modules',{}).items():add('modules/'+label+'/'+opt+'/'+Path(path).name,path,digest)
        if 'executable' in b:
            add('executables/'+label+'/'+opt+'.exe',b['executable'],b['executable_sha256'])
            for name,digest in b.get('modules',{}).items():
                path=Path(b['executable']).parent/name;add('modules/'+label+'/'+opt+'/'+name,path,digest)
    try:
        prior('SCIENCE03_GROWN_SOURCE_EVIDENCE.zip')
        stdout=[]
        for opt in ('O0','O2'):
            n=load(NATIVE/(opt+'-result.json'));c=load(COLD/(opt+'-result.json'));stdout.append(n['native']['stdout'])
            assert n['native']['returncode']==0 and 'GROWN_INTERVAL_NATIVE_COMPOSITION_PASS_FMR_PENDING' in n['native']['stdout']
            assert n['independent_audit']['prefix_theta_stocks_exact_to_original_FMR_first_half']
            lines={s.split()[0]:s.split()[1:] for s in n['native']['stdout'].splitlines() if s.strip()}
            assert lines['GROWN_INTERVAL_WORK']==['7281','8155','8193','286','8483']
            assert lines['GROWN_INTERVAL_REFUSAL_RETRY']==['8482','8483','8563','5966']
            assert 'GROWN_INTERVAL_ORIGIN_SOURCE_GUARDS_PASS' in lines
            assert c['status']=='ACTUAL_SHORTER_FMR_GROWN_COMMIT_AND_OWN_COLD_CONTINUATION_EXACT'
            assert c['direct_sha256']==c['restored_sha256']
            assert len(c['independent_audit']['records'])==12
            assert sum(r['kind']=='grown-event' for r in c['independent_audit']['records'])==2
            assert len(c['independent_audit']['actual_closed_epochs'])>=3
            for f in c['independent_audit']['files'].values():assert f['crc32_verified']
            assert 'GROWN_FMR_BUDGET_REFUSAL_AND_RETRY' in c['runs'][0]['stdout']
            assert 'ARRIVAL_FMR_DIRECT_SMALLER_RETRY_EXACT' in c['runs'][0]['stdout']
            build(load(NATIVE/(opt+'-build.json')),'native-grown',opt)
            build(load(COLD/(opt+'-build.json')),'FMR-grown',opt)
            b=load(FMR/(opt+'-dependency-build.json'));assert b['complete'] and len(b['objects'])==192
            build(b,'FMR',opt)
            active=load(FMR/(opt+'-fmr-result.json'))
            old=json.loads(sealed('SCIENCE03_GROWN_SOURCE_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
            assert active['native']['stdout']==old['native']['stdout'];comparisons.append(opt+' active-FMR stdout/macro-free exact')
            add('raw/FMR/'+opt+'-fmr-result.json',FMR/(opt+'-fmr-result.json'))
            add('raw/FMR/'+opt+'-dependency-build.json',FMR/(opt+'-dependency-build.json'))
            add('executables/FMR/'+opt+'.exe',active['executable'],active['executable_sha256'])
            legacy=NATIVE/'legacy-native';lb=load(legacy/(opt+'-build.json'));build(lb,'native-static',opt)
            lr=load(legacy/(opt+'-result.json'))
            before=json.loads(sealed('SCIENCE03_ARRIVAL_INTERVAL_EVIDENCE.zip','raw/'+opt+'-result.json'))
            assert lr['native']['stdout']==before['native']['stdout'];comparisons.append(opt+' static native interval stdout/work exact')
            legacy=NATIVE/'legacy-FMR';build(load(legacy/(opt+'-build.json')),'FMR-static',opt)
            lr=load(legacy/(opt+'-result.json'))
            before=json.loads(sealed('SCIENCE03_GROWN_SOURCE_EVIDENCE.zip','raw/grown-source/FMR-arrival/'+opt+'-result.json'))
            for k in ('checkpoint_sha256','direct_sha256','restored_sha256'):assert lr[k]==before[k]
            assert 'ARRIVAL_FMR_SHORTER_SPLIT_QUALIFIED' in lr['runs'][0]['stdout']
            assert len(lr['independent_audit']['records'])==15
            comparisons.append(opt+' normal static FMR checkpoint/final/native hashes exact; former shorter negative now positive')
            seconds.extend([n['native']['seconds'],active['native']['seconds']])
            seconds.extend(r['seconds'] for r in c['runs']+lr['runs'])
            profiles[opt]=dict(native_work=8483,native_late_refusal=[8482,8483],native_smaller_work=8563,
                native_boundary_only_work=5966,native_independent=n['independent_audit'],FMR_independent=c['independent_audit'],
                checkpoint_sha256=c['checkpoint_sha256'],final_sha256=c['direct_sha256'])
        assert stdout[0]==stdout[1]
        assert profiles['O0']['checkpoint_sha256']==profiles['O2']['checkpoint_sha256']
        assert profiles['O0']['final_sha256']==profiles['O2']['final_sha256']
        assert max(seconds)<20
        tree(NATIVE,'raw/grown-interval');tree(COLD,'raw/grown-cold')
        qualification=dict(status='EXPERIMENTAL_GROWN_NATIVE_INTERVAL_AND_ACTUAL_FMR_COMMIT_COLD_QUALIFIED',
            source_parent='269227b276805de1488f37731e54b4c06b791f7d',
            implementation='Existing native locator dispatches only after an explicitly charged static-prefix refusal to the qualified grown source/context. Its exact source-free/default-rational/Ksat/full-wall family binding precedes certification. Positive chronological clock certificates establish nondecreasing integrated max-law terms; the lower affine SAT row gives a strict scalar margin. Safeguarded Ridder plus charged adjacent-native probes retain actual signs and fresh final source. Existing terminal-left/closed-right preparation, phase path and SAT remainder remain the owners.',
            invariants='One20000work budget contains rejected static preflight, one context preparation, every source/row/root/closure/phase/remainder query and fresh whole rows. No flux reduction or physical/store/codec/source-identity/default-policy change. SW_SOLVE_NOT_RUN remains the complete event producer status, consumed only through the existing guarded FMR private receipt. No fabricated ordinary convergence. Source uncertainty propagates both through left preparation and the final whole per-cell/CP gates; independent total inventory remains separate.',
            native='Genuine same-original ordinary native first step constructs the full two-node grown prefix, including its material metadata. Theta/stocks match earlier FMR scratch exactly; pressure offsets of a few ULP are explicitly retained. From that native owner, complete grown event+SAT interval8483work, genuine late refusal at8482cap, direct smaller retry8563work, full versus halves, boundary-only5966work, exact material-codec roundtrip, wrong-origin pressure/stock and nonzero-source/unsupported-constitutive refusal all pass O0/O2. Actual FMR below also qualifies its own literal owner rather than relying on these pressure offsets.',
            FMR='Original fixture requested2^-16days now completes actual full/two-half acceptance and kernel commit. Its accepted first-half original source state feeds a grown second-half event. Budget1000 refuses full/larger trials without changing the owner; retry at20000matches a fresh direct owner. A complete native full-owner checkpoint is read in a separate OS process and continued; direct/restored bytes and both profiles match. The budget1000FMR refusal occurs before grown composition; active-grown late refusal is the distinct native8482control, not falsely claimed as the same FMR event.',
            independent='12actual FMR static/grown/ordinary/SAT invocations per profile are distinguished by guarded original source states/times, not guessed from saturated theta. SHA-verified independent real128 upper sources, actual accepted closed epoch time/reference, Decimal80 actual-head native storage increments, signed SAT rows, integrated faces, per-cell/CP/global inventories, native root and whole interval and actual file CRC32 pass. Read-only diagnostics do not enable an accepted flux trace. Frozen-real family proofs and explicit FP allowances are not a formal IEEE/libm/all-quadrature/exact-ODE certificate.',
            preservation='Fresh42-source native and192-source shared FMR ABI closures, O0 checked/trapped and plain O2. Prior static native output/work unchanged and normal FMR native checkpoint/final hashes exact. The current static FMR fixture and audit were updated to require the newly successful shorter trial; historical negative source/binaries/raw archives remain immutable. Active FMR/macro-free stdout exact. No broad repeat of unaffected historical applications.',
            comparisons=comparisons,profiles=profiles,max_model_invocation_seconds=max(seconds),
            next='Bounded time refinement over the same original start and fixed physical endpoint, with actual admission/error, phase time/reference and native-owner evidence; diagnose any refusal rather than loosen controls. General ordinary max-support coverage, source/grid refinement, bounded full history, dynamic/multidomain/topology/options mapping, canonical reconciliation and original day65/66/full481Andelst/final coldstart/independent applications remain required.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        p=RECORD/'SCIENCE03_GROWN_INTERVAL_QUALIFICATION.json';p.write_text(json.dumps(qualification,indent=2)+'\n');add('qualification.json',p)
        for label in ('run_science03_grown_interval.py','science03_grown_interval_probe.f90','run_science03_grown_cold.py',
            'science03_grown_cold_probe.f90','run_science03_arrival_cold.py','science03_arrival_cold_probe.f90',
            'seal_science03_grown_interval.py'):
            add('runners/'+label,REPO/'tests/macro_complete01'/label)
        files=[];written=set()
        with zipfile.ZipFile(RECORD/archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for label,p in sorted(artifacts.items()):
                data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,size=len(data))
                if digest in external:row['archive'],row['member']=external[digest]
                else:
                    row['member']='blobs/'+digest
                    if digest not in written:z.writestr(row['member'],data);written.add(digest)
                files.append(row)
            z.writestr('MANIFEST.json',json.dumps(dict(files=files),indent=2)+'\n')
        with zipfile.ZipFile(RECORD/archive) as z:
            for row in files:
                owner=opened[row['archive']] if 'archive' in row else z
                data=owner.read(row['member']);assert len(data)==row['size'] and hashlib.sha256(data).hexdigest()==row['sha256']
        receipt=dict(archive=archive,sha256=sha(RECORD/archive),bytes=(RECORD/archive).stat().st_size,logical_files=len(files),
            new_blobs=len(written),external_files=sum('archive' in r for r in files),verification='All new/external actual members read and SHA256-checked; all owner archives SHA256-checked.',full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_GROWN_INTERVAL_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
