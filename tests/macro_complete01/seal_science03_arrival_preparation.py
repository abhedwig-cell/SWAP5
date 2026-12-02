"""Preserve actual typed preparation, independent native pressure and refusal."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_arrival_preparation import RAW,PROBE,generated_probe


def load(p):return json.loads(Path(p).read_text())


def run():
    assert PROBE.read_text()==generated_probe()
    opened={};external={};artifacts={};seconds=[];results={}
    records={p['archive']:p for f in RECORD.glob('SCIENCE03*_PRESERVATION.json') if 'archive' in (p:=load(f))}
    def prior(name):
        if name in opened:return
        assert sha(RECORD/name)==records[name]['sha256']
        z=zipfile.ZipFile(RECORD/name);opened[name]=z
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            owner=row.get('archive',name)
            if owner!=name:prior(owner)
            external[row['sha256']]=(owner,row['member'])
    def add(label,path,digest=None):
        if digest is not None:assert sha(path)==digest,str(path)
        artifacts[label]=Path(path)
    try:
        prior('SCIENCE03_ARRIVAL_SOURCE_EVIDENCE.zip')
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));assert b['complete'] and len(b['objects'])==38
            assert b['compiler_sha256']==sha(COMPILER)
            for e in b['objects']:
                add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
                add(f'objects/{opt}/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for name,digest in b['modules'].items():add(f'modules/{opt}/'+name,Path(b['executable']).parent/name,digest)
            add(f'native/{opt}.exe',b['executable'],b['executable_sha256'])
            qb=load(RAW/(opt+'-oracle-build.json'))
            add(f'native/{opt}-oracle.exe',qb['executable'],qb['executable_sha256'])
            for label,digest in qb['source_sha256'].items():add('source/'+label,REPO/label,digest)
            r=load(RAW/(opt+'-result.json'));results[opt]=r
            assert r['status']=='TYPED_ARRIVAL_PREPARATION_NATIVE_RIGHT_AND_LATE_REFUSAL_PASS_HOST_PENDING'
            assert not r['host_event_admitted'];seconds.append(r['native']['seconds'])
            lines={l.split()[0]:l.split()[1:] for l in r['native']['stdout'].splitlines() if l.strip()}
            assert lines['ARRIVAL_PREPARATION_WORK']==['14922','15369','13']
            assert lines['ARRIVAL_PREPARATION_REFUSAL_RETRY']==['15368','15369','15001']
            assert lines['ARRIVAL_PREPARATION_RIGHT_DIAGNOSTICS']==['0','0','1','0','0','0']
            assert int(lines['ARRIVAL_PREPARATION_NATIVE_RIGHT_CHECK'][0])==360
            assert int(lines['ARRIVAL_PREPARATION_NATIVE_DOUBLE_CLOCK_CHECK'][0])==360
            assert max(map(abs,map(D,r['independent_right_audit']['zero_storage_rows_cm_day'])))<D('2e-15')
            for case in r['independent_source_audit']['cases'].values():seconds.append(case['native']['seconds'])
        assert max(seconds)<20
        assert results['O0']['native']['stdout']==results['O2']['native']['stdout']
        assert sha(RAW/'O0-input.txt.prepared-right.bin')==sha(RAW/'O2-input.txt.prepared-right.bin')
        q=dict(status='TYPED_SELECTED_ARRIVAL_PREPARATION_NATIVE_PRESSURE_REFUSAL_RETRY_QUALIFIED_HOST_PENDING',
            source_checkpoint='9b4b8cc76adb92aaed98504e5406632583a41682',
            implementation='Private trial-only preparation with separate terminal-left and closed-right matrix/macro snapshots and residuals. Fresh native constitutive increments, actual pooled contact view, independently reconstructed raw left theory and existing epoch closure. Selected homogeneous native matrix conductance comes from actual callback K/area/grid; affine SAT tuples come from native signed source evaluations at0/1. One explicit2x2 pressure solve is charged before execution, followed by fresh retention/increment/source callbacks and right rate gates. No hard-coded .95/.12, manufactured HeadCalc convergence, scratch clock or accepted history duplication.',
            scope='Selected original layer1 two1cm static-prefix upper arrival, lower fully wet SAT, Youngs law, fixed geometry, closed matrix external fluxes and zero source/sink/root. The event root still comes from the separately qualified selected diagnostic reduction. This constructor does not yet own localization/first-event proof, runtime/kernel commit, temporal/transport semantics or own native cold continuation.',
            budget='Actual aggregate work14922root+447preparation=15369; the final right stage13 includes4native coefficient samples,1linear solve,2retention tuples,2constitutive increments,2zero external source tuples and2fresh signed source evaluations. Cap15368 genuinely refuses before the final source query, publishes no snapshot and preserves the accepted owner. Recomputed smaller-horizon root plus preparation15001 matches a fresh direct root/preparation exactly. Caps20000/64/256/20seconds unchanged. Native solve diagnostics are not disguised as material/source calls.',
            independent_native='Actual existing HeadCalc/pooled provider solves the all-SAT zero-storage pressure constraints with fixed stocks and zero input in an independent scratch problem:360material work,1HeadCalc call,3nonlinear iterations,9linear solves,3Jacobian builds and3backtracking attempts. Both original and doubled scratch duration reproduce the prepared pressure within2e-15cm. All scratch history is discarded. This validation is outside the physical proposal and is not extra admitted budget.',
            independent='Real128 seven-context left source/root/mean/cut controls repeated using the prior SHA-verified independent executable; Decimal75 signed wall integrals and gravity stencil independently check actual prepared right heads/zero-storage rows. O0 checked/trapped and plain O2 stdout and closed-right material bytes are exact. No formal global IEEE/libm/quadrature/application proof.',
            negative_controls='Wrong source identity, wrong endpoint, one-ULP accepted theta mismatch, wrong initial phase and nonzero external sink all refuse without a snapshot. Real late budget failure reruns its root prefix and preserves the owner. Prepared right material encoding/decoding is exact; no claim of genuine committed FMR/native restart.',
            preserved_controls='Initial capacity==0 engineering guard correctly failed on the actual native MoisCap numerical floor at saturation. Physical storage uses actual constitutive increments/returned theta; no capacity callback was changed. Also preserved the successful first auxiliary-native composition (15716material work), whose9linear solves were visible only after solver return. Final preparation uses one explicitly precharged2x2 solve and leaves the full native solve as independent validation, preserving the original budget semantics.',
            maximum_model_invocation_seconds=max(seconds),host_event_admitted=False,original_periods_launched=0,
            original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False,
            next='Move the selected event-root reduction into a native owner using actual callback-derived coefficients and one combined counter, with genuine first-event ordering/localization. Compose its private preparation through an explicit runtime/FMR interval branch; retain the ordinary HeadCalc path and all temporal/transport guards. Then qualify genuine kernel commit, late rollback and native cold continuation before field/day66/full-application admission.')
        out=RECORD/'SCIENCE03_ARRIVAL_PREPARATION_QUALIFICATION.json';out.write_text(json.dumps(q,indent=2)+'\n')
        for p in RAW.rglob('*'):
            if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
        for name in ('run_science03_arrival_preparation.py',Path(__file__).name):
            add('source/tests/macro_complete01/'+name,REPO/'tests/macro_complete01'/name)
        add('records/'+out.name,out)
        rows=[];blobs={}
        for label,p in sorted(artifacts.items()):
            data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,bytes=len(data),sha256=digest)
            if digest in external:
                owner,member=external[digest];assert opened[owner].read(member)==data;row.update(archive=owner,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=data
            rows.append(row)
        archive=RECORD/'SCIENCE03_ARRIVAL_PREPARATION_EVIDENCE.zip';priors=[records[name] for name in opened]
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('MANIFEST.json',json.dumps(dict(files=rows,required_prior_archives=priors),indent=2))
            for name,data in blobs.items():z.writestr(name,data)
        with zipfile.ZipFile(archive) as z:
            for row in rows:
                data=(opened[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
        p=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(rows),new_blobs=len(blobs),
            external_verified_logical_files=sum('archive' in r for r in rows),all_logical_members_read_and_hash_verified=True,
            required_prior_archives=[p['archive'] for p in priors])
        (RECORD/'SCIENCE03_ARRIVAL_PREPARATION_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
        status=load(RECORD/'STATUS.json');status.update(stage=q['status'],current_hypothesis=q['implementation'],next_action=q['next'])
        status['science03'].update(arrival_preparation_qualification=out.name,arrival_preparation_preservation='SCIENCE03_ARRIVAL_PREPARATION_PRESERVATION.json')
        (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
        print(json.dumps(p))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
