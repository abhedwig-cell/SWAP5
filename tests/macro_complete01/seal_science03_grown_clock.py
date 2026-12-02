"""Preserve bounded stable prefix-clock means and unchanged incumbent FMR."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,sha
from run_science03_grown_clock import RAW
from run_science03_fmr_material import RAW as FMR
from run_science03_arrival_cold import sealed


def load(p):return json.loads(Path(p).read_text())


def run():
    archive='SCIENCE03_GROWN_CLOCK_EVIDENCE.zip';opened={};external={};artifacts={};profiles={};seconds=[]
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
            for path,digest in e['modules'].items():add('modules/'+label+'/'+opt+'/'+Path(path).name,path,digest)
        if 'executable' in b:add('executables/'+label+'/'+opt+'.exe',b['executable'],b['executable_sha256'])
    try:
        prior('SCIENCE03_CANDIDATE_FRONTIER_EVIDENCE.zip')
        out=[]
        for opt in ('O0','O2'):
            native=load(RAW/(opt+'-result.json'));out.append(native['native']['stdout'])
            assert native['native']['returncode']==0
            for label,digest in native['source_sha256'].items():add('source/'+label,REPO/label,digest)
            add('executables/clock/'+opt+'.exe',native['executable'],native['executable_sha256'])
            lines=[s.split() for s in native['native']['stdout'].splitlines()]
            simple=next(s[1:] for s in lines if s[0]=='GROWN_CLOCK_MEAN_PASS')
            compressed=next(s[1:] for s in lines if s[0]=='GROWN_CLOCK_COMPRESSED_PASS')
            assert simple[0]=='776' and compressed==['4902','4474','26']
            assert sum(s[0]=='GROWN_CLOCK_MEAN' for s in lines)==12
            assert sum(s[0]=='GROWN_CLOCK_COMPRESSED' for s in lines)==4
            assert any(s[0]=='GROWN_CLOCK_GUARDS_PASS' for s in lines)
            b=load(FMR/(opt+'-dependency-build.json'));assert b['complete'] and len(b['objects'])==192
            build(b,'FMR',opt)
            active=load(FMR/(opt+'-fmr-result.json'))
            old=json.loads(sealed('SCIENCE03_YOUNG_BOUND_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
            assert active['native']['stdout']==old['native']['stdout']
            add('raw/FMR/'+opt+'-fmr-result.json',FMR/(opt+'-fmr-result.json'))
            add('raw/FMR/'+opt+'-dependency-build.json',FMR/(opt+'-dependency-build.json'))
            add('raw/FMR/'+opt+'-input.txt',FMR/(opt+'-fmr-input.txt'))
            add('executables/FMR/'+opt+'.exe',active['executable'],active['executable_sha256'])
            arrival=load(RAW/'FMR-arrival'/(opt+'-result.json'))
            previous=json.loads(sealed('SCIENCE03_YOUNG_BOUND_EVIDENCE.zip','raw/young-bound-diagnostic/after/'+opt+'-result.json'))
            for key in ('checkpoint_sha256','direct_sha256','restored_sha256'):assert arrival[key]==previous[key]
            assert arrival['runs'][0]['stdout']==previous['runs'][0]['stdout']
            build(load(RAW/'FMR-arrival'/(opt+'-build.json')),'arrival-FMR',opt)
            legacy=load(RAW.parent/'grown-clock-legacy'/(opt+'-source8-result.json'))
            assert legacy['uncached_work']==4794 and legacy['total_cached_proposal_work']==1934
            lb=load(RAW.parent/'grown-clock-legacy'/(opt+'-build.json'))
            for label,r in lb['outputs'].items():
                for path,digest in r['source_sha256'].items():add('source/'+path,REPO/path,digest)
                add('executables/legacy/'+opt+'-'+label+'.exe',r['executable'],r['executable_sha256'])
            profiles[opt]=dict(native_stdout=native['native']['stdout'],actual_prefix_total_work=int(simple[0]),
                split_coefficient_compression_total_work=int(compressed[0]),legacy_total_work=1934,
                incumbent_active_FMR_stdout_exact=True,incumbent_arrival_stdout_and_checkpoint_final_hashes_exact=True)
            seconds.extend([native['native']['seconds'],active['native']['seconds'],legacy['seconds']])
            seconds.extend(r['seconds'] for r in arrival['runs'])
        assert out[0]==out[1] and max(seconds)<20
        tree(RAW,'raw/grown-clock');tree(RAW.parent/'grown-clock-legacy','raw/legacy')
        bounds=load(RAW/'clock-bounds.json')
        qualification=dict(status='EXISTING_PREFIX_CACHE_STABLE_MEAN_AND_CLOCK_BOUNDS_QUALIFIED',source_parent='c48d7349462925ce08f8e076557f770e66ad9943',
            implementation='Extend existing opaque material-age cache and history-prefix builder with explicit optional mean tolerance. Value-only construction and work/selection stay unchanged. No new accepted owner, source law, physical clock, codec or production selection.',
            numerical_contract='Stable Horner polynomial divided differences and rationalized retained roots avoid subtraction of equal clocks, including lag0. Differentiated geometric binomial remainder bounds all lags across the prepared horizon. Roundoff allowance and source-count-scaled positive endpoint accumulation bound the mean, first derivative and negative second derivative. All new coefficient generation and represented query terms consume the existing shared work budget. Identity/revision/epoch/horizon guards remain mandatory.',
            retention='If polynomial degree plus retained root count is no smaller than the full root count, the explicit mean cache retains the exact original coefficients. Already spent preparation work is never reclaimed. No quadrature atom is substituted for continuous physical wall support.',
            qualification='Actual two-frame grown prefix projected to its source cell, original source8/geometry/soil. O0 checked/trapped and plain O2 exact.12mean queries include zero lag and2^-40lag plus endpoints/interior, with independent real128 chronological/direct-root enclosures. An identical kernel split into16exact binary parts tests the compressed path against a separate real128 direct sum. These independent controls each have their own bounded validation budget; no pooling into an admitted physical proposal.',
            guards='Late build and query budget refusal leave no published cache/value; direct query retry exact. Wrong physics/source/lineage/revision/node/epoch, missing mean proof, excess horizon, arithmetic floor and positive zero-age singularity refuse. Zero-weight zero-age input evaluates without division.',
            regression='Fresh192-source ABI dependency closure, actual active FMR stdout/macro-free control and normal arrival full-half/commit/rollback/direct-retry/native separate-process continuation preserve predecessor stdout/checkpoint/final hashes. Legacy source8 prefix-value/inverse/error-aware candidate probe remains1934work versus uncached4794. No broad repeat of unaffected historical applications.',
            remaining='Only the native clock building block is qualified. Selected whole-family frozen-real young two-interval and past zero-crossing certificates and strict boundary water monotonicity now have positive algebraic margins; these need native endpoint-source implementation and floating/error gates, root/order/receipt composition and actual shorter FMR qualification. Earlier negative global derivative margins remain preserved as insufficient proofs. Original day65/66/full/independent applications and canonical admission remain open.',
            frozen_real_bound_diagnosis=bounds,profiles=profiles,max_model_invocation_seconds=max(seconds),
            scope='Finite independent checks and frozen-real remainder algebra with explicit floating allowances; not a formal IEEE/libm/all-quadrature/global ODE or full application certificate.',
            material_work_limit=20000,route_limit_seconds=20,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        p=RECORD/'SCIENCE03_GROWN_CLOCK_QUALIFICATION.json';p.write_text(json.dumps(qualification,indent=2)+'\n');add('qualification.json',p)
        for label in ('run_science03_grown_clock.py','science03_grown_clock_probe.f90','seal_science03_grown_clock.py'):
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
        (RECORD/'SCIENCE03_GROWN_CLOCK_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
