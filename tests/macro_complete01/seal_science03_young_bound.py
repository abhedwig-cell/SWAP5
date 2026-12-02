"""Seal actual coarse-bound refusal, conservative correction and FMR frontier."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,sha
from run_science03_young_bound import RAW
from run_science03_fmr_material import RAW as FMR
from run_science03_arrival_cold import sealed


def load(p):return json.loads(Path(p).read_text())


def run():
    artifacts={};opened={};external={};results={};seconds=[]
    name='SCIENCE03_YOUNG_BOUND_EVIDENCE.zip'
    def prior(archive):
        if archive in opened:return
        record=load(RECORD/archive.replace('_EVIDENCE.zip','_PRESERVATION.json'))
        assert sha(RECORD/archive)==record['sha256']
        z=zipfile.ZipFile(RECORD/archive);opened[archive]=z
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            owner=row.get('archive',archive)
            if owner!=archive:prior(owner)
            external[row['sha256']]=(owner,row['member'])
    def add(label,path,digest=None):
        path=Path(path)
        if digest:assert sha(path)==digest,str(path)
        artifacts[label]=path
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
        prior('SCIENCE03_ARRIVAL_COLD_EVIDENCE.zip')
        audit=load(RAW/'bound-audit.json');assert audit['diagnostic_profiles_exact']
        for opt in ('O0','O2'):
            before=load(RAW/'before'/(opt+'-result.json'));after=load(RAW/'after'/(opt+'-result.json'))
            for key in ('checkpoint_sha256','direct_sha256','restored_sha256'):
                assert before[key]==after[key]
            records=after['independent_audit']['records']
            assert len(records)==14 and sum(not r['independent_source'] for r in records)==1
            negative=next(s.split()[1:] for s in after['runs'][0]['stdout'].splitlines() if 'ARRIVAL_FMR_SHORTER_SPLIT_UNQUALIFIED' in s)
            assert negative[:2]==['2243','active-candidate-builder']
            replay=load(RAW/(opt+'-replay-result.json'));assert 'YOUNG_BOUND_SOURCE_RETRY_EXACT' in replay['native']['stdout']
            oracle=load(RAW/(opt+'-oracle-result.json'))
            assert set(oracle['cases'])=={'refused-trial','successful-first-half'}
            for c in oracle['cases'].values():assert c['source_work']<=20000 and c['cut_iterations']<=64
            b=load(FMR/(opt+'-dependency-build.json'));assert b['complete'] and len(b['objects'])==192
            build(b,'FMR',opt);build(load(RAW/'after'/(opt+'-build.json')),'arrival-FMR',opt)
            active=load(FMR/(opt+'-fmr-result.json'))
            old=json.loads(sealed('SCIENCE03_ARRIVAL_COLD_EVIDENCE.zip','raw/active-FMR/'+opt+'-fmr-result.json'))
            assert active['native']['stdout']==old['native']['stdout']
            add('raw/FMR/'+opt+'-fmr-result.json',FMR/(opt+'-fmr-result.json'))
            add('raw/FMR/'+opt+'-dependency-build.json',FMR/(opt+'-dependency-build.json'))
            add('raw/FMR/'+opt+'-input.txt',FMR/(opt+'-fmr-input.txt'))
            add('executables/FMR/'+opt+'.exe',active['executable'],active['executable_sha256'])
            regression=RAW.parent/'young-bound-regression'
            r=load(regression/(opt+'-source8-result.json'));assert r['direct_retry_exact']
            for key in ('old_native','current_native'):add('inputs/source8/'+opt+'/'+Path(r[key]).name,r[key],r[key+'_sha256'])
            for root in (RAW,regression):tree(root,'raw/'+root.name)
            for label,obj in (('replay',replay),('oracle',oracle),('regression',load(regression/(opt+'-build.json')))):
                for k in ('executable','oracle'):
                    if k in obj:add('executables/'+label+'/'+opt+'-'+k+'.exe',obj[k],obj.get(k+'_sha256'))
            seconds.extend(r['seconds'] for r in before['runs']+after['runs'])
            seconds.extend(c['native']['seconds'] for c in oracle['cases'].values())
            seconds.extend([replay['native']['seconds'],active['native']['seconds'],r['seconds']])
            results[opt]=dict(shorter_refusal=negative,replay=replay['native']['stdout'],oracle=oracle['cases'],
                checkpoint_sha256=after['checkpoint_sha256'],final_sha256=after['direct_sha256'],independent_rows=records)
        assert max(seconds)<20
        assert results['O0']['replay']==results['O2']['replay']
        qualification=dict(status='CONSERVATIVE_FROZEN_SOURCE_CLOCK_BOUND_QUALIFIED_SHORTER_FMR_STILL_REFUSES',
            source_commit_parent='13c405455b77ba3edebce2ae383512e64393214f',
            scope='Minimal proof-bound repair in existing growing-history exchange, current young support and target past-frame clock share one endpoint helper. No source/state/clock/cut equation, tolerance, budget or default route change.',
            mathematical_contract='For positive endpoint deficits and 0<alpha<=1, Q(r)=sum(w*u²*(1.5*z^alpha+alpha*delta*r*q*z^(alpha-1))), z=d0+delta*r*q and q=1-u². Its derivative has sign(delta), since 2.5*d0+(alpha+1.5)*delta*r*q>0. Both Q bounds are endpoint sums. Summed terms may be signed. A128epsilon absolute-term allowance refuses uncertain positivity and enlarges the upper bound. Fresh d0=0 branch remains distinct.',
            negative='Actual O0/O2 identical dt2^-17 trial falsely failed old margin -2.80877 although Qmin is positive and corrected cut margin is0.00963776. Frozen old binaries/full source diagnostic retained. Projected one-node replay renumbers original frames1/3 to1/2; it certifies a source trial, not a converged matrix candidate.',
            current_frontier='Shorter requested FMR interval2^-16 now has a successful unsaturated first half, independently source-qualified in real128 and ledger-qualified in Decimal80. It still genuinely refuses at2243 work, active-candidate-builder, and publishes no candidate. Static-prefix arrival has no proof for the resulting grown prefix. The exact next refused trial must be captured before extending arrival ownership.',
            regressions='Actual normal FMR arrival rollback/late budget/direct retry/full-owner separate-process native continuation preserve checkpoint and final bytes. Active FMR stdout/macro-free control exact to sealed parent. Original selected source8 native/oracle/mass/late budget/retry pass O0/O2. No broad repeat of unaffected18 legacy contexts; their previous archive remains historical evidence.',
            limitations='Frozen-rule algebra with explicit floating allowance and independent real128/Decimal checks; no formal IEEE/libm or all-quadrature certificate. No full application/time/grid qualification or canonical admission.',
            audit=audit,profiles=results,max_model_invocation_seconds=max(seconds),
            material_work_limit=20000,route_limit_seconds=20,original_periods_launched=0,
            original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        path=RECORD/'SCIENCE03_YOUNG_BOUND_QUALIFICATION.json';path.write_text(json.dumps(qualification,indent=2)+'\n')
        add('qualification.json',path)
        for label in ('run_science03_young_bound.py','science03_young_bound_probe.f90','seal_science03_young_bound.py',
            'science03_growing_exchange_oracle.f90','science03_reference_gauss.f90','run_science03_arrival_cold.py',
            'run_science03_fmr_material.py','run_science03_growing_exchange.py'):
            add('runners/'+label,REPO/'tests/macro_complete01'/label)
        files=[];written=set();new=0
        with zipfile.ZipFile(RECORD/name,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for label,p in sorted(artifacts.items()):
                data=p.read_bytes();digest=hashlib.sha256(data).hexdigest()
                row=dict(path=label,sha256=digest,size=len(data))
                if digest in external:row['archive'],row['member']=external[digest]
                else:
                    row['member']='blobs/'+digest
                    if digest not in written:z.writestr(row['member'],data);written.add(digest);new+=1
                files.append(row)
            z.writestr('MANIFEST.json',json.dumps(dict(files=files),indent=2)+'\n')
        with zipfile.ZipFile(RECORD/name) as z:
            for r in files:
                owner=opened[r['archive']] if 'archive' in r else z
                data=owner.read(r['member'])
                assert len(data)==r['size'] and hashlib.sha256(data).hexdigest()==r['sha256']
        preservation=dict(archive=name,sha256=sha(RECORD/name),bytes=(RECORD/name).stat().st_size,
            logical_files=len(files),new_blobs=new,external_files=sum('archive' in r for r in files),
            verification='Every actual new/external member read and SHA256-checked after writing; prior owner archives verified.',
            full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_YOUNG_BOUND_PRESERVATION.json').write_text(json.dumps(preservation,indent=2)+'\n')
        print(json.dumps(preservation))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
