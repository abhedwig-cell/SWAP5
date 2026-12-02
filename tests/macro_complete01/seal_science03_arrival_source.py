"""Seal selected arrival source/root evidence, without host-event admission."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_arrival_source import RAW,PROBE,generated_probe


def load(p):return json.loads(Path(p).read_text())


def run():
    assert PROBE.read_text()==generated_probe()
    artifacts={};opened={};external={};seconds=[];results={}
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
        p=Path(path)
        if digest is not None:assert sha(p)==digest,str(p)
        artifacts[label]=p
    try:
        prior('SCIENCE03_NODE_RELEASE_EVIDENCE.zip')
        previous={r['path']:r for r in json.loads(opened['SCIENCE03_NODE_RELEASE_EVIDENCE.zip'].read('MANIFEST.json'))['files']}
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));assert b['complete'] and len(b['objects'])==37
            assert b['compiler_sha256']==sha(COMPILER)
            for e in b['objects']:
                add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
                if e['source'].startswith('src/') and not e['source'].endswith('mod_macropore_arrival_source.f90'):
                    assert previous['source/'+e['source']]['sha256']==e['source_sha256']
                add(f'objects/{opt}/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for name,digest in b['modules'].items():add(f'modules/{opt}/'+name,Path(b['executable']).parent/name,digest)
            add(f'native/{opt}.exe',b['executable'],b['executable_sha256'])
            qb=load(RAW/(opt+'-oracle-build.json'))
            for label,digest in qb['source_sha256'].items():add('source/'+label,REPO/label,digest)
            add(f'native/{opt}-oracle.exe',qb['executable'],qb['executable_sha256'])
            r=load(RAW/(opt+'-result.json'));results[opt]=r
            assert r['status']=='SELECTED_NATIVE_ARRIVAL_SOURCE_ROOT_DIAGNOSTIC_INDEPENDENT_PASS_HOST_EVENT_PENDING'
            assert r['host_event_admitted'] is False
            seconds.append(r['native']['seconds'])
            a=r['independent_audit'];assert len(a['cases'])==7
            for case in a['cases'].values():
                seconds.append(case['native']['seconds']);tok=case['native']['stdout'].split()
                assert int(tok[0])<=20000 and int(tok[1])<=64 and int(tok[2])<=256
            assert max(map(abs,map(D,a['matrix_residual_cm']+[a['macro_residual_cm'],a['inventory_cm']])))<D('2e-15')
            assert D(a['frozen_real_water_derivative_margin'])>0
            for name in ('source-left.bin','source-closed.bin'):
                p=RAW/(opt+'-input.txt.'+name);add(f'capsules/{opt}/'+name,p)
        assert max(seconds)<20
        assert results['O0']['native']['stdout']==results['O2']['native']['stdout']
        for name in ('source-left.bin','source-closed.bin'):
            assert sha(RAW/('O0-input.txt.'+name))==sha(RAW/('O2-input.txt.'+name))
        q=dict(status='SELECTED_NATIVE_ARRIVAL_SOURCE_ROOT_QUALIFIED_HOST_EVENT_PENDING',
            source_checkpoint='f8c0104a8e7b88b93162910c7c1cc7c8dd97e385',
            scope='Isolated static-prefix two-cell original-soil arrival source and scalar reduction only. No ordinary HeadCalc converged result, runtime publication, accepted FMR event or own cold event continuation.',
            implementation='Stable log1p/expm1 birth-reference divided differences, finite source-rule derivative enclosures, strict weighted-cut bound or whole-Phi bound, exact no-growth branch, positive spatial max integration and both-end regularization. Existing host sources match the preceding node-release evidence byte for byte; the new module is not wired into the runtime.',
            context='Original layer1 two1cm fixed mixed fixture, h[-.5,+.5], C.05each, W.04/.05, upper static epoch1 and lower closed epoch0; source8, flux24. Selected forcing top0,bottom0,macro input1. This is not an original field checkpoint.',
            native='O0 checked/trapped and plain O2 have identical stdout and source-only encoded boundary/closed bytes. Root14922 actual work,38 iterations; cap14921 genuinely refuses at14922 without publishing a day or changing accepted input. Smaller horizon14554 agrees with fresh direct execution and reaches the same representable endpoint. Source-only close and exact codec roundtrip preserve physical stock and closed memory. These controls are not full host rollback or restart qualification.',
            independent='Seven real128 contexts per optimization: root, adjacent previous native endpoint, no-growth, whole-Phi, two upper bounds and lower admissible endpoint. Literal chronological reference differences, independent bisection64 and polynomial endpoint map versus native Ridder/rational map. Independent composite positive8/16 rules use at most16 panels and7291 work. Mean at age fraction2^-40 remains positive. Finite quadrature and floating-point allowances do not constitute a formal all-quadrature/IEEE/libm proof.',
            callback='The actual default constitutive callback at h>=0 returns the stored theta difference. Its matrix increment differs from the unrounded rational wet relation by2.3486089545968e-17cm. Both are recorded independently; no continuous-conductivity option was enabled and no callback physics changed.',
            derivative_proof='Write R(tau)=dM-tau*Q(tau), Q=F*(hL-1)+Jleft. The lower SAT pressure term increases with wet length. Old support max can decrease no faster than -zold*Phi_upper/(2*age_begin). At fixed current birth fraction the young support length and Darcy increase; the new reference difference has logarithmic derivative at least1.5/tau, and the old difference at least1/tau-1/(2*age_begin). Therefore young Phi increases when tau<2*(alpha-.5)*age_begin/alpha. With Qmin=F*(hL_min-1)+E*zold^2/2>0, Rprime<=-Qmin+tau_max*zold*Phi_upper/(2*age_begin)<0 over the selected finite bracket. Independent margin is recorded below. This is a frozen-real reduction plus measured native error, not global IEEE uniqueness.',
            derivative_margin=results['O0']['independent_audit']['frozen_real_water_derivative_margin'],
            adjacent_native_day_bracket=results['O0']['independent_audit']['adjacent_native_day_bracket'],
            independent_inventory_cm=results['O0']['independent_audit']['inventory_cm'],
            resolution_negative_control='Preserved original one-end whole-Phi oracle exhaustion at unchanged20000 work and native subflux discrepancy about1.62e-20. Both endpoints require regularization; native rational and independent polynomial maps now agree without changing quadrature orders, tolerances or caps. All failed-control binaries, sources and receipts are retained.',
            maximum_model_invocation_seconds=max(seconds),
            limits='20000 actual work per selected physical proposal,64 scalar/cut iterations,256 applicable boxes,20seconds per invocation. Separate independent validation is never added to admitted work. Compiler preparation is separate.',
            next='Derive typed terminal-left/closed-right event ownership in the existing kernel/FMR transaction and native restart before wiring this source into an accepted event. Preserve last-interval active transfer; closing memory or changing SAT pressure after an ordinary final-rate check cannot inherit that check. General grown prefix, first-event ordering, forcing jumps, mixed Ernst/topology/options and full application qualifications remain pending.',
            original_periods_launched=0,host_event_admitted=False,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        out=RECORD/'SCIENCE03_ARRIVAL_SOURCE_QUALIFICATION.json';out.write_text(json.dumps(q,indent=2)+'\n')
        cpath=RECORD/'SCIENCE03_NATIVE_ARRIVAL_CONTRACT.json';c=load(cpath)
        c.update(status=q['status'],source_scalar_diagnostic_qualified=True,host_event_admitted=False,qualification=out.name)
        c['exact_reduction']=c['exact_reduction'].replace('rather than subtracting rounded stored theta','using its actual default h>=0 stored-theta branch; record the unrounded rational relation separately')
        cpath.write_text(json.dumps(c,indent=2)+'\n')
        for p in RAW.rglob('*'):
            if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
        for p in (REPO/'tests/macro_complete01').glob('run_science03*.py'):add('source/'+p.relative_to(REPO).as_posix(),p)
        add('source/'+Path(__file__).relative_to(REPO).as_posix(),__file__)
        for p in (out,cpath):add('records/'+p.name,p)
        rows=[];blobs={}
        for label,p in sorted(artifacts.items()):
            data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,bytes=len(data),sha256=digest)
            if digest in external:
                owner,member=external[digest];assert opened[owner].read(member)==data;row.update(archive=owner,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=data
            rows.append(row)
        archive=RECORD/'SCIENCE03_ARRIVAL_SOURCE_EVIDENCE.zip';priors=[records[name] for name in opened]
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
        (RECORD/'SCIENCE03_ARRIVAL_SOURCE_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
        status=load(RECORD/'STATUS.json');status.update(stage=q['status'],current_hypothesis=q['scope'],next_action=q['next'])
        status['science03'].update(arrival_source_qualification=out.name,arrival_source_preservation='SCIENCE03_ARRIVAL_SOURCE_PRESERVATION.json')
        (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
        print(json.dumps(p));print(q['status'])
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
