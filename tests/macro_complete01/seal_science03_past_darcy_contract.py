"""Preserve independently qualified strict old-support domination contract before edits."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'past-darcy-contract';PARENT=PREVIOUS.parent/'time-refine19'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_PAST_DARCY_CONTRACT_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_GLOBAL_REFINE19_EVIDENCE.zip')
        for opt in ('O0','O2'):
            r=load(RAW/(opt+'-result.json'));assert r['work']==6382 and r['seconds']<20
            assert all(x['strictly_Darcy'] for x in r['targets'][0]['supports'])
            assert not r['targets'][1]['supports'][-1]['strictly_Darcy']
            assert r['checkpoint_sha256']=='1b4fea83d3e82e9688078df4b36dd356e4faaa501b9e617f1e431cc2d1821fba'
            profiles[opt]=r
            source=PREVIOUS.parent/'grown-source'/(opt+'-case5-oracle-input.txt');add('inputs/'+opt+'-rule.txt',source)
            n=load(PARENT/(opt+'-result.json'));add('inputs/'+opt+'-owner.bin',Path(n['folder'])/'write/step003.bin',r['checkpoint_sha256'])
            add('inputs/'+opt+'-source-frame-log.json',PARENT/(opt+'-result.json'))
            add('inputs/'+opt+'-source-cost-log.json',PARENT/(opt+'-source-cost-diagnostic.json'))
            add('inputs/'+opt+'-native-parameters.txt',PARENT/(opt+'-input.txt'))
        a=dict(profiles['O0']);b=dict(profiles['O2']);a.pop('seconds');b.pop('seconds');assert a==b
        tree(RAW,'raw')
        result=dict(status='STRICT_PHYSICAL_BIRTH_DARCY_DOMINATION_CONTRACT_INDEPENDENTLY_QUALIFIED_NATIVE_IMPLEMENTATION_OPEN',
            source_parent='37b31c35de',profiles=profiles,
            physical_proof=profiles['O0']['proof'],
            next_minimum='Extend the existing opaque grown-arrival scratch context with optional charged historical segment derivative upper bounds and suffix maxima, using its already immutable literal birth coefficients. Build once per exact owner/config/node/horizon. Before the old-support expensive proof, combine the historical suffix maximum with the current pending-frame derivative upper. Use existing current/birth reference and time rounding allowances, and maximize the resulting Phi/Darcy ratio analytically over the complete physical age interval. Only strict certified domination can skip an old zero-excess support. No physical source value is approximated by a bound.',
            numerical_contract='Unsupported/marginal envelope returns UNKNOWN and retains the original full proof. Exhaustion stays a real shared-budget refusal, including constructor work. Actual active old supports, current-born quadrature/cut, final fresh source receipt and all native rows/raw-reference/phase/inventory/rollback gates remain. Record separately the count/minimum margin of certified Darcy supports; do not misrepresent that proof as the old zero-crossing margin. No accepted state or native codec field, new physical contact law, tolerance/cap or default selection change.',
            qualification_plan='First a native source-only unit on the literal new six-grown-frame prefix and the exact older source cases: independent ratio envelopes, strict all-Darcy and genuine active-support fallback, binding/identity/horizon/geometry/alpha/error/budget controls, exact physical reference/rate/native state and uncertainty checks, O0/O2. Then the same global finer19 native route only. Below50GiB avoid large jobs; reuse registered old unit workers whose exact old bytes are centrally preserved, retaining current FMR cache/oracles/soil DLL and live baselines.',
            scientific_scope='An analytic continuous-support certificate plus independent Decimal80 checks on two actual source query points. At near-root largest ratio upper0.9686538408855<1 across six supports; active midpoint last ratio upper1.067469610878 and a direct physical sample>1. Each audit6382work and below20seconds. Not native implementation, completed time refinement, global IEEE/libm certificate, or original/field/canonical admission.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_PAST_DARCY_CONTRACT.json';q.write_text(json.dumps(result,indent=2)+'\n');add('contract.json',q)
        for label in ('audit_science03_past_darcy_contract.py','seal_science03_past_darcy_contract.py'):
            add('runners/'+label,REPO/'tests/macro_complete01'/label)
        for label in ('src/process/macropore/mod_macropore_arrival_source.f90',
            'src/process/macropore/mod_macropore_growing_history_exchange.f90','src/runtime/mod_macropore_arrival_location.f90'):
            add('source/'+label,REPO/label)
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
        (RECORD/'SCIENCE03_PAST_DARCY_CONTRACT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
