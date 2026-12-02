"""Preserve native grown-prefix endpoint source and uncommitted scalar family."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,sha
from run_science03_grown_source import RAW,oracle_source
from run_science03_fmr_material import RAW as FMR
from run_science03_arrival_cold import sealed


def load(p):return json.loads(Path(p).read_text())


def run():
    archive='SCIENCE03_GROWN_SOURCE_EVIDENCE.zip';opened={};external={};artifacts={};profiles={};seconds=[];outputs=[]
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
        prior('SCIENCE03_GROWN_CLOCK_EVIDENCE.zip')
        assert (REPO/'tests/macro_complete01/science03_grown_source_oracle.f90').read_text()==oracle_source()
        for opt in ('O0','O2'):
            native=load(RAW/(opt+'-result.json'));audit=load(RAW/(opt+'-audit.json'))
            assert native['native']['returncode']==0 and len(audit['cases'])==5
            outputs.append(native['native']['stdout'])
            rows=[s.split() for s in native['native']['stdout'].splitlines()]
            root=next(s[1:] for s in rows if s[0]=='GROWN_SOURCE_ROOT')
            assert root[:3]==['7098','2','7178']
            points=[s for s in rows if s[0]=='GROWN_SOURCE'];assert len(points)==5
            assert [int(s[2]) for s in points[:3]]==[1615,1234,1443]
            assert all(s[4:6]==['T','none'] and int(s[2])<=20000 and int(s[3])<=64 for s in points)
            assert all(s[-1].endswith('E-18') for s in points)
            assert any(s[0]=='GROWN_SOURCE_CONTEXT_GUARDS_PASS' for s in rows)
            assert any(s[0]=='GROWN_SOURCE_BUDGET_RETRY_AND_RAW_NATIVE_CLOSURE_PASS' for s in rows)
            closures=[s for s in rows if s[0]=='GROWN_SOURCE_THEORY_CLOSURE'];assert len(closures)==5
            assert all(float(s[-1])==0 for s in closures)
            for label,digest in native['source_sha256'].items():add('source/'+label,REPO/label,digest)
            add('executables/source/'+opt+'.exe',native['executable'],native['executable_sha256'])
            for label,digest in audit['source_sha256'].items():add('source/'+label,REPO/label,digest)
            add('executables/oracle/'+opt+'.exe',audit['executable'],audit['executable_sha256'])
            for r in audit['cases'].values():
                tok=r['native']['stdout'].splitlines()[-1].split()
                assert int(tok[0])<=20000 and int(tok[1])<=64 and int(tok[2])<=256
                seconds.append(r['native']['seconds'])
            seconds.extend([native['native']['seconds'],audit['root_audit']['previous_native']['seconds']])
            # Preserve actual failed routes, without enlarging their caps.
            first=load(RAW/'root-cap-first'/(opt+'-refusal.json'))
            contextual=load(RAW/'root-cap-context'/(opt+'-refusal.json'))
            assert '20001' in first['native']['stdout'] and '20001' in contextual['native']['stdout']
            assert first['native']['returncode']!=0 and contextual['native']['returncode']!=0
            oracle_cap=load(RAW/'oracle-cap-first'/(opt+'-refusal.json'))
            assert oracle_cap['native']['returncode']!=0 and 'independent source-work cap' in oracle_cap['native']['stderr']
            seconds.extend([first['native']['seconds'],contextual['native']['seconds'],oracle_cap['native']['seconds']])
            b=load(FMR/(opt+'-dependency-build.json'));assert b['complete'] and len(b['objects'])==192
            build(b,'FMR',opt)
            active=load(FMR/(opt+'-fmr-result.json'))
            old=json.loads(sealed('SCIENCE03_GROWN_CLOCK_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
            assert active['native']['stdout']==old['native']['stdout']
            add('raw/FMR/'+opt+'-fmr-result.json',FMR/(opt+'-fmr-result.json'))
            add('raw/FMR/'+opt+'-dependency-build.json',FMR/(opt+'-dependency-build.json'))
            add('executables/FMR/'+opt+'.exe',active['executable'],active['executable_sha256'])
            arrival=load(RAW/'FMR-arrival'/(opt+'-result.json'))
            before=json.loads(sealed('SCIENCE03_GROWN_CLOCK_EVIDENCE.zip','raw/grown-clock/FMR-arrival/'+opt+'-result.json'))
            for key in ('checkpoint_sha256','direct_sha256','restored_sha256'):assert arrival[key]==before[key]
            assert arrival['runs'][0]['stdout']==before['runs'][0]['stdout']
            build(load(RAW/'FMR-arrival'/(opt+'-build.json')),'arrival-FMR',opt)
            seconds.extend([active['native']['seconds'],*[r['seconds'] for r in arrival['runs']]])
            profiles[opt]=dict(source_points=points,root=root,independent=audit,
                old_active_FMR_stdout_exact=True,old_arrival_FMR_stdout_and_native_bytes_exact=True)
        assert outputs[0]==outputs[1] and max(seconds)<20
        tree(RAW,'raw/grown-source')
        qualification=dict(status='GROWN_PREFIX_ENDPOINT_SOURCE_AND_SCALAR_FAMILY_QUALIFIED_PRIVATE_EVENT_PENDING',
            source_parent='20cbe99d17f56a2fe95d963049e5821e7feee8dc',
            implementation='Additional explicit grown-prefix source in the existing arrival source module, using incumbent raw history/reference and opaque prefix cache. Actual continuous prior physical births retain their own age/reference and pointwise max(Phi,Darcy). The pending frame uses the stable weighted root-age formulation and unchanged positive flux24 rule. Ordinary active candidate and production/runtime selection are unchanged.',
            context='Opaque scratch source context deep-pins exact macro origin and every reference-config bit, owner node and horizon. Preparation is charged once; each point matches the origin/config before using the same read-only cache. No accepted state or native codec/store is added. A failed preparation cannot retain an old context.',
            cut_proof='Positive inherited clock derivative bounds all chronological gaps below. For each past-grown frame, a positive strict downward-zero margin proves at most one cut even if Gprime is not negative everywhere. The pending support uses whole-Phi enclosure or the established weighted-cut derivative margin. All source/clock/cut iterations share the same20000counter, each cut/root<=64. Uniform whole-domain mean and birth-query error allowances, not sampled error maxima, propagate through the positive-part Lipschitz bound; no formal IEEE or universal quadrature proof is claimed.',
            source_qualification='Same actual first-half upper-cell source projection, original source8/flux24 and physical coefficients. Five selected points: earliest admissible day, original event-day witness, remaining upper endpoint, exact no-new-contact control and selected scalar root. O0 checked/trapped and plain O2 agree exactly. Native raw appended theta_s frame independently reproduces reference bits; late source-budget refusal leaves no published reference/rate and direct retry is exact.',
            independent='Real128 chronological source and continuous physical past-birth quadrature use independent birth-fraction bisection and8/16positive rules, with a different endpoint map. Source/old/past/young components and theory are compared. Adjacent root days have opposite independent source residual signs; Decimal80 independently reconstructs actual lower SAT row, upper mass, macro and total inventories. Each independent route retains its own20000/64/256/20second limits, never pooled into an admitted native proposal.',
            root_prototype='Test-only scalar family, not a native event receipt or HeadCalc/FMR acceptance: one context preparation plus every actual source and stock/pressure bookkeeping call totals7098work in2Ridderiterations, adjacent day bracket preserved. A near-zero rounded Ridder point is followed by a charged neighbor query; acceptance still requires opposite signs on adjacent native days and a fresh terminal query. One-less-work refusal and smaller-upper-bound retry are exact; the latter7178work selects identical root/source bits. No residual or budget limit is relaxed.',
            negative_controls='Initial root without context exhausts20000 at iteration11; context reuse alone still exhausts at20 because rounding repeats a near-root endpoint while bisecting the distant opposite endpoint. Read-only query trace retained. Charged adjacent-native bracketing closes this. Initial independent one-sided past-birth map also exhausts20000; symmetric fourth-power endpoint map resolves the same unchanged1e-24 rule criterion within7733work. Both original failures, actual executables, source, inputs and recipes remain preserved.',
            regression='Fresh192-source ABI preparation after result/context additions; actual active FMR stdout/macro-free control and prior static arrival full-half/rollback/direct-retry/native restart hashes remain exact. The shorter actual FMR request is still deliberately unqualified until native grown root/left/right/phase ordering and receipt composition are implemented.',
            next='Integrate this source and bound scalar family through the existing native locator, private terminal-left/closed-right preparation, phase path and interval producer. Qualify actual shorter FMR full-half/commit/rollback/native before any promotion. General topology/options/refinements/canonical/day65/66/full/independent applications remain open.',
            profiles=profiles,max_model_invocation_seconds=max(seconds),material_work_limit=20000,route_limit_seconds=20,
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        p=RECORD/'SCIENCE03_GROWN_SOURCE_QUALIFICATION.json';p.write_text(json.dumps(qualification,indent=2)+'\n');add('qualification.json',p)
        for label in ('run_science03_grown_source.py','science03_grown_source_probe.f90','science03_grown_source_oracle.f90',
            'science03_arrival_source_oracle.f90','science03_reference_gauss.f90','seal_science03_grown_source.py'):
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
        (RECORD/'SCIENCE03_GROWN_SOURCE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
