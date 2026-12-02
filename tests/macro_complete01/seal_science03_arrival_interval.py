"""Seal the composed native event interval, phase ownership and exact controls."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,COMPILER,sha
from run_science03_arrival_interval import RAW,PROBE,generated_probe


def load(p):return json.loads(Path(p).read_text())


def run():
    assert PROBE.read_text()==generated_probe()
    opened={};external={};artifacts={};results={};seconds=[]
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
        parent='SCIENCE03_ARRIVAL_LOCATION_EVIDENCE.zip';prior(parent);prior('SCIENCE03_PHASE_ORDER_EVIDENCE.zip')
        parent_rows={r['path']:r for r in json.loads(opened[parent].read('MANIFEST.json'))['files']}
        changed={'src/runtime/mod_macropore_arrival_location.f90','src/runtime/mod_macropore_arrival_preparation.f90'}
        added={'src/runtime/mod_macropore_constitutive_phase.f90','src/runtime/mod_macropore_arrival_phase_path.f90',
            'src/runtime/mod_macropore_arrival_interval.f90'}
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));assert b['complete'] and len(b['objects'])==42
            assert b['compiler_sha256']==sha(COMPILER)
            for e in b['objects']:
                add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
                if e['source'].startswith('src/') and e['source'] not in changed|added:
                    assert parent_rows['source/'+e['source']]['sha256']==e['source_sha256']
                add(f'objects/{opt}/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for name,digest in b['modules'].items():add(f'modules/{opt}/'+name,Path(b['executable']).parent/name,digest)
            add(f'native/{opt}.exe',b['executable'],b['executable_sha256'])
            r=load(RAW/(opt+'-result.json'));results[opt]=r;seconds.append(r['native']['seconds'])
            assert r['status']=='NATIVE_WHOLE_ARRIVAL_INTERVAL_PHASE_PATH_BALANCES_REFUSAL_RETRY_PASS_FMR_PENDING'
            assert not r['host_event_admitted']
            lines={l.split()[0]:l.split()[1:] for l in r['native']['stdout'].splitlines() if l.strip()}
            assert lines['ARRIVAL_INTERVAL_WORK']==['14928','15376','15414','268','15686']
            assert lines['ARRIVAL_INTERVAL_REFUSAL_RETRY']==['15685','15686','15318']
            assert lines['ARRIVAL_INTERVAL_DIAGNOSTICS']==['50','1','1','6','2']
            assert lines['ARRIVAL_INTERVAL_TWO_HALVES'][0]=='286'
            assert all(D(x)==0 for x in lines['ARRIVAL_INTERVAL_TWO_HALVES'][1:])
            assert lines['ARRIVAL_INTERVAL_BOUNDARY_ONLY']==['14520']
            a=r['independent_whole_interval_audit']
            assert max(map(abs,map(D,a['per_cell_residual_cm']+[a['macro_residual_cm'],a['inventory_cm']])))<D('2e-15')
            # The physical first-event source/history/closed state remains
            # exactly the preceding independently qualified discriminator.
            for suffix in ('','.prepared-right.bin','.context.txt'):
                p=RAW/(opt+'-input.txt'+suffix)
                assert sha(p)==parent_rows['raw/'+p.name]['sha256']
        assert max(seconds)<20
        assert results['O0']['native']['stdout']==results['O2']['native']['stdout']
        assert sha(RAW/'O0-input.txt.interval-final.bin')==sha(RAW/'O2-input.txt.interval-final.bin')
        q=dict(status='NATIVE_COMPOSED_ARRIVAL_INTERVAL_PHASE_HISTORY_BALANCES_QUALIFIED_FMR_PENDING',
            source_checkpoint='f870748427',
            implementation='Private positive-duration material interval composes native boundary localization, fresh terminal-left/closed-right preparation, typed phase-path/initial SAT-pressure evidence and the existing all-SAT native owner for the remaining duration. Fresh whole-interval constitutive increments, integrated matrix faces, per-cell/macro/global mass gates and actual endpoint clocks all validate before a result becomes ready. No ordinary whole-interval HeadCalc convergence is manufactured.',
            selected_context='Original layer1 two1cm fixed mixed static-prefix fixture h[-.5,+.5], C.05each/W.04/.05, source8/flux24, upper active epoch1/lower closed epoch0, zero matrix external flux/source/sink/root and macro input1. Full duration2^-15days includes an actual arrival plus nonzero saturated remainder. This is not an original field checkpoint or an admitted FMR route.',
            phase='Fresh actual default-provider phase classification at accepted, terminal-left and closed-right tuples; exact accepted macro/base matrix bits and parameter ID bind the private preparation to its origin. The declared linear theta/contact frame stays upper-UNSAT until its terminal pressure0, and a checked monotonic rational/Ksat branch plus positive lower-pressure bound keeps the lower cell SAT. This is declared-interpolation ordering with explicit native rounding evidence, not an exact continuous-time ODE or all-IEEE trajectory proof. An actual state-independent B110 source binding must be identically zero over the path; two zero endpoint samples are not used to infer that fact.',
            initial_pressure='One precharged native affine lower-pressure solve records the forcing-switch adjustment from[ -.5,+.5] to[-.5,.5897196261682244] without elapsed time, storage increment, epoch or source-clock change. Fresh actual theta/increment/source callbacks gate the projected lower row. The scratch initial-right matrix is retained in the private interval and exposed only by a validated snapshot. It is not a generic solve-free kernel endpoint command.',
            time_integration='Last unsaturated transfer is evaluated at the genuine active left limit before closing history. Saturated right pressure and remaining positive-duration native step use their own sources; they never replace the preceding interval source. Returned rate is the integrated exchange divided by total duration, not a purported instantaneous final source. Per-cell integrated faces and actual stock increments revalidate the whole interval at2e-15cm, with2e-14cm global inventory guard.',
            budget='Actual combined work14928root+448terminal preparation+38phase/source/initial-pressure proof+268native remainder+4fresh whole-storage callbacks=15686. Cap15685 genuinely refuses after the native remainder and before final publication. Smaller duration15318 matches fresh direct execution exactly. Explicit pressure bookkeeping now charges the previously omitted one-cell terminal-pressure solve and water-bound pressure solve; the20000cap and all physical/source/iteration/tolerance rules are unchanged. Aggregate50linear solves include41root-family/bound pressure solves,1terminal-left,1terminal-right,1initial-pressure and6genuine remainder backsolves.',
            controls='Wrong accepted stock by one ULP, wrong base-pressure bits and nonzero bound source refuse the phase receipt. A refused full interval exposes no snapshot and leaves the immutable accepted owner exact. The exact-arrival endpoint works with no remainder at14520work and matches the previously qualified closed-right state. The final material codec roundtrip and O0/O2 closed-history bytes are exact; this is not yet a full-owner cold restart claim.',
            full_half='A genuine native first half containing the same localized arrival followed by the unchanged all-SAT native second half (286work) has EXACT final water, pressure and closed sorption-reference bits to the full interval. Inactive raw-frame partitioning differs as expected; no claim of byte-identical physical history partition across different step sequences is made. Full FMR candidate selection/lineage/commit and temporal-error/trace adapters remain to be qualified.',
            independent='Decimal80 actual binary inputs independently reconstruct final signed SAT wall/gravity constraints, per-cell integrated faces, actual callback storage increment, macro balance and whole inventory. Native input, literal real128 context and closed-right event bytes remain exact to the preceding sealed source/root/preparation evidence. All unchanged prior host/native sources match their recorded hashes except the explicit preparation-origin and pressure-accounting changes. No field periods or unchanged broad campaign were repeated.',
            independent_inventory_cm=results['O0']['independent_whole_interval_audit']['inventory_cm'],
            maximum_model_invocation_seconds=max(seconds),
            next='Consume the private interval in the EXISTING owned-material runtime and FMR backend through an explicit experimental route and immutable configuration identity. Keep ordinary HeadCalc status semantics unchanged; transport/trace/temporal/sensitivity and unqualified process profiles must not inherit averaged rates or pressure-jump derivatives. Compile the complete shared ABI and qualify real full/two-half kernel candidate selection, commit, late rollback and native separate-process restart. Then extend past-grown event sources/topology/options and complete canonical/full applications.',
            host_event_admitted=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
            full_macro_goal_achieved=False)
        out=RECORD/'SCIENCE03_ARRIVAL_INTERVAL_QUALIFICATION.json';out.write_text(json.dumps(q,indent=2)+'\n')
        for p in RAW.rglob('*'):
            if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
        for name in ('run_science03_arrival_interval.py',Path(__file__).name):
            add('source/tests/macro_complete01/'+name,REPO/'tests/macro_complete01'/name)
        add('records/'+out.name,out)
        rows=[];blobs={}
        for label,p in sorted(artifacts.items()):
            data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,bytes=len(data),sha256=digest)
            if digest in external:
                owner,member=external[digest];assert opened[owner].read(member)==data;row.update(archive=owner,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=data
            rows.append(row)
        archive=RECORD/'SCIENCE03_ARRIVAL_INTERVAL_EVIDENCE.zip';priors=[records[name] for name in opened]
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
        (RECORD/'SCIENCE03_ARRIVAL_INTERVAL_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
        status=load(RECORD/'STATUS.json');status.update(stage=q['status'],current_hypothesis=q['implementation'],next_action=q['next'])
        status['science03'].update(arrival_interval_qualification=out.name,arrival_interval_preservation='SCIENCE03_ARRIVAL_INTERVAL_PRESERVATION.json')
        (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
        print(json.dumps(p))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
