"""Preserve truthful candidate refusal and derive the next arrival contract."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,sha
from run_science03_candidate_frontier import RAW


def load(p):return json.loads(Path(p).read_text())


def run():
    result={};diag=[];artifacts={};external={};opened={}
    archive='SCIENCE03_CANDIDATE_FRONTIER_EVIDENCE.zip'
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
        if digest:assert sha(path)==digest
        artifacts[label]=Path(path)
    try:
        prior('SCIENCE03_YOUNG_BOUND_EVIDENCE.zip')
        for opt in ('O0','O2'):
            p=RAW/(opt+'-result.json');r=load(p)
            assert r['public_modules_exact'] and r['native']['returncode']==0 and r['native']['seconds']<20
            lines=[s.split() for s in r['native']['stderr'].splitlines() if s.lstrip().startswith(('CANDIDATE_BOUNDARY','ARRIVAL_PREFLIGHT'))]
            diag.append(lines)
            # Distinguish the intentionally late budget refusal from the
            # shorter split's genuinely unsupported grown-prefix crossing.
            failures=[s for s in lines if s[0]=='CANDIDATE_BOUNDARY_REFUSAL' and s[2]=='0']
            assert len(failures)==1
            f=failures[0];assert f[1:4]==['2','0','2214']
            v=list(map(float,f[4:]));assert len(v)==12
            assert v[0]==1+2**-17 and v[1]==1+2**-16
            assert v[2]>0 and v[3]>0 and v[4]==.405 and v[5]==.405 and v[6]<.405 and v[7]==.405
            stage=[s for s in lines if s[0]=='ARRIVAL_PREFLIGHT_DIAGNOSTIC' and s[3]=='static-prefix-contract']
            assert len(stage)==1 and stage[0][1:3]==['3','27']
            prefix=[];at=lines.index(f)
            for s in lines[at+1:]:
                if s[0]!='CANDIDATE_BOUNDARY_PREFIX':break
                if s[1]=='1':prefix.append(s)
            assert len(prefix)==2
            assert prefix[0][2]=='1' and prefix[1][2]=='3'
            assert float(prefix[1][7])>float(prefix[1][6]) and float(prefix[1][9])>float(prefix[1][8])
            result[opt]=dict(native_seconds=r['native']['seconds'],trial=f,active_prefix=prefix,preflight=stage[0],
                unchanged_stdout_and_checkpoint=True,public_module_bytes_exact=True)
            add('raw/'+p.name,p)
            add('binary/'+opt+'.exe',r['executable'],r['executable_sha256'])
            for e in r['replacements']:
                add('diagnostic-source/'+opt+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                add('diagnostic-object/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for e in r['reused_objects']:
                # All exact non-replaced modules/objects are inherited from
                # the SHA-verified parent; public replacement modules are exact.
                for path,digest in e['modules'].items():
                    add('module/'+opt+'/'+Path(path).name,path,digest)
            for p in Path(r['folder']).iterdir():
                if p.is_file():add('outputs/'+opt+'/'+p.name,p)
        assert diag[0]==diag[1]
        contract=dict(status='GROWN_PREFIX_ARRIVAL_COVERAGE_GAP_CONFIRMED_NO_GUARD_RELAXATION',
            source_parent='bf5ccd4fe2',diagnostic_variant='Two private-body writes only; no new query, assignment, budget, state or public module bytes. Non-replaced compiler objects/source pinned exactly. Full fixture stdout and accepted checkpoint remain exact.',
            observation='After the actual source-qualified unsaturated first half, accepted upper theta is0.40499989064225717, head -0.07188328116078097 and W0.040006981267688632. Active frames1/3 contain a newly grown, moistening segment. Arrival preflight refuses static-prefix-contract after27 charged work. Ordinary solver then proposes upper h0.14421881477824233/theta_s, and active builder refuses at2214 provider work,2243 runtime work. No candidate is published; original owner is restored.',
            guard_ownership='Existing builder intentionally excludes candidate_theta>=theta_s for an already active nonempty history. Its boundary_trial option only supports freshly opened zero-reference activation. Letting this trial pass would not supply the missing one-sided weighted cut, exact event ordering, closure or right-phase receipts.',
            completed_prefix_clock='For a completed growing frame, the frozen reference source is a positive sum c_kj*sqrt(t-b_kj), with b_kj=end_k-span_k*u_j² and c_kj=Gamma*width_k*w_j*u_j*S_birth_kj/Vmatrix. Inherited contact adds c0*sqrt(t-activation). These coefficients reproduce the existing frozen reference rule; they are not replacements for the continuous physical wall support.',
            pending_frame_clock='A new affine theta-to-theta_s frame still has Tnew(t)=B*t^1.5*P0(t/dt). Only the prior clock changes from one inherited square root to the sum of shifted square roots. The reference mean over root-age lag must include all prior coefficients, with stable divided differences; physical old-frame Phi must use each continuous birth reference/age and integrate max(Phi,Darcy) with proved cuts.',
            required_proof=['Bound the actual positive prefix clock first and second derivatives over the whole selected terminal interval; do not reuse the single static-prefix coefficient.',
                'Establish a weighted young-cut certificate at zero terminal deficit and per-frame cuts for continuous past-grown physical support, with positive gap/error bounds.',
                'Re-establish boundary water-root uniqueness, chronological source/phase ordering and terminal-left/closed-right native ownership for this prefix.',
                'Compose through existing private interval producer and FMR full/two-half, exact rollback/retry/native and per-cell/inventory gates within the same20000work/64iteration/256box/20second limits. Refuse when no proof or budget remains.'],
            scope='This is an observed coverage gap and a derived contract, not implementation or qualification of grown-prefix arrival. General topology/options, original day65/66/full/independent applications and canonical admission remain open.',
            profiles=result,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        p=RECORD/'SCIENCE03_CANDIDATE_FRONTIER_CONTRACT.json';p.write_text(json.dumps(contract,indent=2)+'\n');add('contract.json',p)
        for label in ('run_science03_candidate_frontier.py','seal_science03_candidate_frontier.py'):
            add('runners/'+label,REPO/'tests/macro_complete01'/label)
        for label in ('src/runtime/mod_macropore_material_candidate.f90','src/runtime/mod_macropore_arrival_location.f90',
            'src/process/macropore/mod_macropore_arrival_source.f90','src/runtime/mod_macropore_arrival_preparation.f90'):
            add('source/'+label,REPO/label)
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
        receipt=dict(archive=archive,sha256=sha(RECORD/archive),bytes=(RECORD/archive).stat().st_size,
            logical_files=len(files),new_blobs=len(written),external_files=sum('archive' in r for r in files),
            verification='Every new and inherited member read and SHA256-checked; parent owner archives SHA256-checked.',full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_CANDIDATE_FRONTIER_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
