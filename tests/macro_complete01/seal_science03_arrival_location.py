"""Seal selected native root ownership and exact inherited source evidence."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_arrival_location import RAW,PROBE,generated_probe


def load(p):return json.loads(Path(p).read_text())


def run():
    assert PROBE.read_text()==generated_probe()
    opened={};external={};artifacts={};results={}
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
        parent='SCIENCE03_ARRIVAL_PREPARATION_EVIDENCE.zip';prior(parent)
        rows_before={r['path']:r for r in json.loads(opened[parent].read('MANIFEST.json'))['files']}
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));assert b['complete'] and len(b['objects'])==39
            assert b['compiler_sha256']==sha(COMPILER)
            for e in b['objects']:
                add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
                if e['source'].startswith('src/') and not e['source'].endswith('mod_macropore_arrival_location.f90'):
                    assert rows_before['source/'+e['source']]['sha256']==e['source_sha256']
                add(f'objects/{opt}/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for name,digest in b['modules'].items():add(f'modules/{opt}/'+name,Path(b['executable']).parent/name,digest)
            add(f'native/{opt}.exe',b['executable'],b['executable_sha256'])
            r=load(RAW/(opt+'-result.json'));results[opt]=r
            assert r['status']=='NATIVE_SELECTED_BOUNDARY_ROOT_AND_TYPED_PREPARATION_PASS_HOST_AND_TRAJECTORY_PENDING'
            assert not r['host_event_admitted'] and not r['trajectory_ordering_proven']
            assert r['native']['seconds']<20
            lines={l.split()[0]:l.split()[1:] for l in r['native']['stdout'].splitlines() if l.strip()}
            assert lines['ARRIVAL_LOCATION_ROOT'][:3]==['14927','15374','38']
            assert lines['ARRIVAL_LOCATION_REFUSAL_RETRY']==['15373','15374','15006']
            # The actual probe also asserts exact native root day, complete
            # left/right macro values and right head identity to the separately
            # qualified diagnostic root and preparation. Preserve its input
            # and actual encoded right bytes identically to that sealed record.
            for suffix in ('','.'+'prepared-right.bin','.'+'context.txt'):
                p=RAW/(opt+'-input.txt'+suffix)
                before=rows_before['raw/'+p.name]
                assert sha(p)==before['sha256']
        assert results['O0']['native']['stdout']==results['O2']['native']['stdout']
        q=dict(status='NATIVE_SELECTED_BOUNDARY_ROOT_AND_PREPARATION_QUALIFIED_TRAJECTORY_AND_HOST_PENDING',
            source_checkpoint='b51863d51cd428a9c0765580d1033becca08f9bb',
            implementation='Native locate_static_prefix_arrival owns callback-derived constitutive inventory, homogeneous native matrix conductance, signed SAT wall tuples, representable no-growth lower boundary, strict water-derivative margin, bounded scalar bisection and fresh terminal preparation under one local counter. No original fixture constants .95/.12/.04/.05/1cm or absolute day1 are embedded in the native locator. The selected uniform-grid/static-prefix domain is explicit and unsupported cases refuse.',
            native='O0 checked/trapped and plain O2 produce exact stdout. The locator returns exactly the same adjacent native day bracket and terminal-left/closed-right values as the independently qualified diagnostic. Root14927actual work and38iterations, combined15374 after existing preparation. Limit15373 produces genuine late refusal after rerunning the whole native root prefix and leaves no ready preparation. Smaller-horizon15006 equals a fresh direct run in complete macro values, matrix pressure, end day and work. A pre-arrival horizon refuses with boundary-root-not-bracketed instead of inventing an endpoint.',
            independent_inheritance='All38 preceding component source hashes match SCIENCE03_ARRIVAL_PREPARATION_EVIDENCE.zip. Original input, literal real128 context and actual encoded right material bytes are exact to that sealed evidence; the running probe asserts full native source/preparation endpoint equality. Its independent real128 source/cut/bracket and Decimal75 right-pressure qualification remains the relevant finite control. No unchanged original period or full186-source ABI was rerun or newly claimed.',
            bound='The selected frozen-real water residual has a strict positive derivative margin of about .0703626140570039cm/day for its sign-reversed slope; it brackets one boundary root at adjacent native days. Native rounding/source allowances remain measured finite controls rather than a formal IEEE/libm/all-quadrature certificate.',
            ordering_frontier='A unique scalar boundary residual is not automatically a proof of the complete physical trajectory or ordering. The material owner declares linear theta and wet-support interpolation over the interval; upper theta then reaches theta_s only at its terminal left endpoint and wet support grows without reaching capacity. Before host admission bind this phase-order argument to the actual constitutive branch and SAT algebraic pressure constraints, including any initial forcing-switch pressure adjustment. Do not reinterpret a backward-Euler endpoint root as the exact continuous-time ODE event.',
            integration_frontier='No kernel/FMR publication, forged SW_SOLVE_CONVERGED result, generic endpoint-event bypass, time-head substitution or temporal/transport sensitivity inheritance. Native locator plus private preparation is still an experimental service. Ordinary runtime, scientific state/schema/codec, source callbacks and the protected macro-free architecture are unchanged.',
            budgets='20000actual work per selected proposal,64scalar/cut iterations,256applicable boxes,20seconds per native/model invocation. Prior independent validation remains separate, never extra admitted work. Compiler preparation is separate.',
            next='Complete phase/forcing-boundary ownership for the declared material interpolation, then consume the native locator and private preparation in an explicit existing runtime/FMR interval branch with truthful ledgers, trace/temporal guards and native candidate ownership. Qualify actual kernel commit, late rollback and native cold continuation; then generalize grown histories/topology/options and complete canonical/full applications.',
            host_event_admitted=False,trajectory_ordering_proven=False,original_periods_launched=0,
            original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        out=RECORD/'SCIENCE03_ARRIVAL_LOCATION_QUALIFICATION.json';out.write_text(json.dumps(q,indent=2)+'\n')
        for p in RAW.rglob('*'):
            if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
        for name in ('run_science03_arrival_location.py',Path(__file__).name):
            add('source/tests/macro_complete01/'+name,REPO/'tests/macro_complete01'/name)
        add('records/'+out.name,out)
        rows=[];blobs={}
        for label,p in sorted(artifacts.items()):
            data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,bytes=len(data),sha256=digest)
            if digest in external:
                owner,member=external[digest];assert opened[owner].read(member)==data;row.update(archive=owner,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=data
            rows.append(row)
        archive=RECORD/'SCIENCE03_ARRIVAL_LOCATION_EVIDENCE.zip';priors=[records[name] for name in opened]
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
        (RECORD/'SCIENCE03_ARRIVAL_LOCATION_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
        status=load(RECORD/'STATUS.json');status.update(stage=q['status'],current_hypothesis=q['implementation'],next_action=q['next'])
        status['science03'].update(arrival_location_qualification=out.name,arrival_location_preservation='SCIENCE03_ARRIVAL_LOCATION_PRESERVATION.json')
        (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
        print(json.dumps(p))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
