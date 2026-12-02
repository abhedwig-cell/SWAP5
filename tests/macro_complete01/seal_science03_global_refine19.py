"""Preserve one global refinement refusal, exact owner and actual source cost frontier."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'time-refine19'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_GLOBAL_REFINE19_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_SATURATED_REMAINDER_EVIDENCE.zip')
        audits=load(RAW/'audit.json')
        for opt in ('O0','O2'):
            r=load(RAW/(opt+'-result.json'));assert r['status']=='REFINEMENT_REFUSED_REQUIRES_DIAGNOSIS'
            assert r['steps']==16 and r['step_duration']==2**-19 and len(r['runs'])==2
            assert all(x['returncode']!=0 and '20001' in x['stdout'] and 'grown-young-cut' in x['stdout'] for x in r['runs'])
            build(load(RAW/(opt+'-build.json')),'native/'+opt)
            for kind in ('diagnostic','source-cost-diagnostic'):
                d=load(RAW/(opt+'-'+kind+'.json'));assert d['diagnostics_only'] and d['public_modules_exact']
                assert d['native']['stdout']==r['runs'][0]['stdout']
                for e in {e['original']:e for e in d['replacements']}.values():
                    add('private/'+opt+'/'+kind+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                    add('private/'+opt+'/'+kind+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
                add('executables/'+opt+'/'+kind+'.exe',d['executable'],d['executable_sha256'])
            a=audits[opt];assert len(a['inventory'])==15 and a['max_native_seconds']<20
            assert a['files']['write/step003.bin']==a['files']['read/step003.bin']=='1b4fea83d3e82e9688078df4b36dd356e4faaa501b9e617f1e431cc2d1821fba'
            assert a['files']['write/refusal-owner.bin']==a['files']['write/step003.bin']==a['files']['read/refusal-owner.bin']
            q=a['source_queries'][-1];assert q[5:8]==['F','2','grown-young-cut']
            assert int(q[3])==18358 and int(q[4])==1641
            profiles[opt]=a
        assert profiles['O0']['files']==profiles['O2']['files']
        assert profiles['O0']['cost_records']==profiles['O2']['cost_records']
        tree(RAW,'raw')
        result=dict(status='GLOBAL_FINER19_THREE_COMMITS_EXACT_FOURTH_TRUE_WORK_REFUSAL_SIX_OLD_SUPPORT_COSTS_LOCALIZED',
            source_parent='8a96948768',profiles=profiles,
            native='One globally finer nominal2^-19 trajectory from the original fixture start, requested16 proposals to the same fixed endpoint. Exactly3 proposals accept, retaining6 fine-half grown upper frames. Proposal4 from1.0000057220458984 to1.0000076293945312 refuses at20001material work, stage grown-young-cut. Own separate reader reproduces accepted steps2/3 and the exact refused owner. O0/O2 exact. This prefix differs from the earlier mixed-mesh checkpoint at the same time and must not be interchanged.',
            instrumentation='Two private read-only body diagnostics retain exact public module bytes, native physical stdout and every original serialized owner. Additional past-support and pending-source cost logging executes no new model query and leaves the shared work counter unchanged.15 emitted earlier physical intervals per profile pass independent total inventories; every before/after-trial owner and refused owner exact. No completed refined endpoint, event root, temporal convergence or absence-of-root proof is claimed.',
            measured='At a near-root source point1.0000070205956890, all6 old grown physical supports are proven Darcy-dominated by the existing expensive path:801source work, zero past excess. Pending cut/integration uses1722 more, total2523. The next far midpoint has one genuinely active old support and costs3975 total, while near-root points remain all-old-Darcy. Current final source attempt starts with18358alreadypaid and exhausts during pending cut work. The root adjacency eligibility guard based on the strict lower derivative bound did not try neighboring days at the first near-root residual-3.11283e-17; no new search heuristic is implemented here.',
            proposed_structural_direction='Derive a reusable charged per-node chronological derivative envelope over the full fixed-geometry affine history, using positive Q endpoint sums and frozen completed roots. Bound every physical birth-reference gap with that envelope and the already declared value/birth-time floating error allowances. A strict pointwise Phi<=Darcy certificate may skip only zero-excess old supports, returning UNKNOWN/falling back to the existing full proof otherwise. Active old supports, current-born quadrature, final fresh point, uncertainty, row/inventory/phase gates, all work and caps remain mandatory. Prove and test before integrating; this is a source evaluation bound, not a changed contact law or Jacobian repair.',
            candidate_math='For source_theta_deficit>=0, certified clock derivativeM and reference allowanceE, age>=tau>0 gives deficit+gap <=(M+(deficit+E)/tau)*age. Thus Phi<=A/2*(M+(deficit+E)/tau)^alpha*age^(alpha-0.5). For one old affine support Darcy=D*(base+v*(age-tau)). With beta=alpha-0.5 in(0,0.5), the ratio upper envelope has its maximum at an endpoint or age_star=beta*(base-v*tau)/((1-beta)*v), clamped to the physical age interval. Verify every positivity/geometry/monotone-reference/rounding condition before declaring strict domination; no quadrature atoms as walls. This is a proposed certificate, not a qualified implementation.',
            storage='Shared cleanup used existing explicit releases and rechecked protections/processes. It deleted eligible reproducible resources, net783835136bytes freed. Exit3 reflects7already-absent registered worktree paths, with no deletion attempted there; no ACL/force/lock workaround, other active task release or unique evidence deletion. Exact operational report copied in raw/storage-cleanup.json.',
            next='Derive and qualify the strict physical-birth Darcy domination bound in the exact current6-grown-frame prefix and the existing actual source contexts, O0/O2, before minimal integration. Assess whether it removes measured old-support proof work without changing physical source/reference/error/state bits; preserve active-support fallback and real budget/phase refusal. Then retry only the same globally finer route under unchanged20000/64/256/20seconds; no broad solver campaign.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_GLOBAL_REFINE19_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_time_refine.py','science03_time_refine19_probe.f90',
            'run_science03_refine_diagnostic.py','seal_science03_global_refine19.py'):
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
        (RECORD/'SCIENCE03_GLOBAL_REFINE19_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
