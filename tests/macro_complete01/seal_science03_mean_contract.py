"""Seal exact-lag defect, equivalent stable kernel and positive mean-plan contract."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'mean-contract';SEVEN=PREVIOUS.parent/'seven-event'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_MEAN_CONTRACT_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
    def add_source(label,relative,digest):
        p=REPO/relative
        if sha(p)!=digest:
            assert digest in external
            owner,member=external[digest];data=opened[owner].read(member)
            assert hashlib.sha256(data).hexdigest()==digest
            folder=RAW/'archived-source';folder.mkdir(exist_ok=True);p=folder/(digest+'.f90')
            if p.exists():assert p.read_bytes()==data
            else:p.write_bytes(data)
        add(label,p,digest)
    def tree(root,label):
        for p in root.rglob('*'):
            if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p)
    def build(b,label):
        for e in b['objects']:
            add_source('source/'+e['source_sha256']+'/'+e['source'],e['source'],e['source_sha256'])
            add('objects/'+label+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e.get('modules',{}).items():add('modules/'+label+'/'+Path(path).name,path,digest)
        if 'executable' in b:
            add('executables/'+label+'.exe',b['executable'],b['executable_sha256'])
            for mod,digest in b.get('modules',{}).items():add('modules/'+label+'/'+mod,Path(b['executable']).parent/mod,digest)
    try:
        prior('SCIENCE03_SEVEN_EVENT_EVIDENCE.zip')
        profiles={}
        for opt in ('O0','O2'):
            r=load(RAW/(opt+'-result.json'));audit=load(RAW/(opt+'-audit.json'));plan=load(RAW/(opt+'-plan-contract.json'))
            assert r['native']['returncode']==0 and audit['work']==1812 and plan['degree']==22 and plan['plan_work']==1152
            for key in ('source','executable','input'):add('mean/'+opt+'/'+key,r[key],r[key+'_sha256'])
            add('mean/'+opt+'/rule',r['rule'],r['rule_sha256'])
            stable=load(SEVEN/(opt+'-stable-oracle.json'))
            assert stable['results'][0]['native']['returncode']!=0 and 'independent source-work cap' in stable['results'][0]['native']['stderr']
            q=stable['results'][1]['native'];assert q['returncode']==0 and int(q['stdout'].splitlines()[-1].split()[0])==17471
            assert all(x['native']['seconds']<20 for x in stable['results'])
            for key in ('source','executable'):add('stable/'+opt+'/'+key,stable[key],stable[key+'_sha256'])
            add('stable/'+opt+'/result.json',SEVEN/(opt+'-stable-oracle.json'))
            profiles[opt]=dict(audit=audit,plan=plan,stable_control=stable['results'])
        assert profiles['O0']['audit']['samples']==profiles['O2']['audit']['samples']
        assert profiles['O0']['plan']['coefficients']==profiles['O2']['plan']['coefficients']
        tree(RAW,'raw')
        result=dict(status='EXACT_PHYSICAL_LAG_MEAN_DEFECT_FIXED_IN_ORACLE_CONTRACT_POSITIVE_FROZEN_MEAN_TAIL_DERIVED_NATIVE_PLAN_PENDING',
            source_parent='35a78ed7c4',profiles=profiles,
            finding='Independent absolute-day reference subtraction loses tiny physical contact ages even in real128: atdelta2^-90the naive mean becomes0 while the physical mean remains1.3034305591573e-5; from2^-100the reconstructed age itself becomes0. Equivalent lag divided differences retain the correct positive derivative limit. Decimal100 exact-input comparison at13literal ages agrees within1e-35. Charged native diagnostic1812work, O0/O2exact, below20seconds. No model proposal or state edit.',
            discrimination='The minimally corrected independent oracle keeps the same original physical integrals, positive8/16rules,1e-24coarse/fine threshold,20kactualwork/64cuts/256boxes/20seconds. Its original five-grown control finishes17471work, but current seven-grown case still genuinely refuses. Hence the tiny-age defect is proven but is not the measured source-work bottleneck; no source-uncertainty acceptance claim.',
            derived_plan='A positive scaled Taylor expansion of completed root divided differences has a uniform geometric tail fromrho=dt/min(root_age). Exclude last accepted growing frame/current partial frame from compression and keep exact. Current48older positive roots haverho_max0.241672..., degree22suffices. Charge1152actualcoefficientpreparations. Hölder subadditivity foralpha in(0,1) converts a uniform mean enclosure into a whole-young-rate bound without a sampled derivative lower bound. Reserve1e-26within original1e-24coarse/fine threshold and add compression bound to stopping error.78Decimal100age checks validate the positive polynomial/tail/source-bound identities; finite native/libm/rounding and actual whole-source qualification still pending.',
            next='Implement only this derived immutable bounded mean plan in the independent oracle, retaining exact cut sign queries, last accepted/current partial source and paid work. Validate its positivity/tail against the independent Decimal100 contract, then rerun the same seven-grown and original five-grown source controls within unchanged caps. Do not integrate private native locator before independent source uncertainty/upper-cell qualification.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_MEAN_CONTRACT_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_mean_contract.py','science03_mean_contract_probe.f90','audit_science03_mean_contract.py',
            'audit_science03_frozen_mean_plan.py','science03_stable_lag_source_oracle.f90','run_science03_seven_bracket_oracle.py','seal_science03_mean_contract.py'):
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
        (RECORD/'SCIENCE03_MEAN_CONTRACT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
