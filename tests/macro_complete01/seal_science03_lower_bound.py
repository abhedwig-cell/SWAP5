"""Preserve typed bound controls and actual private FMR/native-owner completion."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
from run_science03_fmr_material import RAW as FMR
UNIT=PREVIOUS.parent/'lower-bound';CONT=PREVIOUS.parent/'lower-bound-continuation'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_LOWER_BOUND_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_LOWER_SIGN_CONTRACT_EVIDENCE.zip')
        audits=load(CONT/'independent-inventory.json')
        for opt in ('O0','O2'):
            unit=load(UNIT/(opt+'-result.json'));assert unit['native']['returncode']==0
            lines=[l.split() for l in unit['native']['stdout'].splitlines()]
            refused=[int(l[1]) for l in lines if l[0]=='BOUND_BINDING_REFUSED'];assert refused==list(range(1,17))
            value=next(l[1:] for l in lines if l[0]=='LOWER_BOUND');assert value[0]=='102'
            independent=load(PREVIOUS.parent/'lower-sign'/(opt+'-audit.json'))
            # Native padding counts all12 node frames; independent envelope counts6 upper frames.
            assert D(value[1])>=D(independent['source_rate_upper'])
            assert D(value[1])-D(independent['source_rate_upper'])<D('1e-14')
            assert D(value[1])>D(independent['native_source_rate'])+D(independent['native_rate_error'])
            build(load(UNIT/(opt+'-build.json')),'unit/'+opt)
            b=load(CONT/(opt+'-build.json'));build(b,'continuation/'+opt)
            baseline=load(CONT/(opt+'-result.json'));assert all(r['returncode']!=0 for r in baseline['runs'])
            c=load(CONT/(opt+'-lower-bound-candidate.json'))
            assert c['lower_bound_candidate'] and c['public_modules_exact']
            assert c['native']['returncode']==0 and c['reader']['returncode']==0
            for e in {e['original']:e for e in c['replacements']}.values():
                add('private/'+opt+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                add('private/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            add('executables/'+opt+'-private.exe',c['executable'],c['executable_sha256'])
            folder=Path(c['folder']);tree(folder,'raw/'+opt+'/private')
            assert sha(folder/'retry.bin')==baseline['retry_sha256']
            assert (folder/'continued.bin').read_bytes()==(folder/'read/continued.bin').read_bytes()
            assert sha(folder/'continued.bin')=='1328af55a6c7a102f3f7c06aa8cadf9b5cd686da5fea2108226fdc3224e82b54'
            roots=[l.split()[1:] for l in c['native']['stderr'].splitlines() if l.lstrip().startswith('REFINE_ROOT_PREPARATION')]
            assert [int(r[0]) for r in roots]==[17378,18972]
            for r in roots:assert float(r[3])>0 and float(r[4])<0
            preflight=[l.split()[1:] for l in c['native']['stderr'].splitlines() if l.lstrip().startswith('ARRIVAL_PREFLIGHT_DIAGNOSTIC')]
            composed=[r for r in preflight if r[0]=='1'];assert [int(r[1]) for r in composed]==[17919,19553]
            signs=[l.split()[1:] for l in c['native']['stderr'].splitlines() if l.lstrip().startswith('LOWER_SIGN_BOUND')]
            assert len(signs)==2 and all(r[2]=='T' for r in signs)
            seconds=[unit['native']['seconds'],c['native']['seconds'],c['reader']['seconds']]+[r['seconds'] for r in baseline['runs']]
            assert max(seconds)<20
            dep=load(FMR/(opt+'-dependency-build.json'));assert len(dep['objects'])==192 and dep['complete'];build(dep,'FMR/'+opt)
            add('raw/FMR/'+opt+'-dependency-build.json',FMR/(opt+'-dependency-build.json'))
            profiles[opt]=dict(unit_bound=value,refusals=refused,signs=signs,roots=roots,preflight=composed,
                continued_sha256=sha(folder/'continued.bin'),max_native_seconds=max(seconds),independent_inventory=audits[opt])
        for key in ('unit_bound','refusals','signs','roots','preflight','continued_sha256'):
            assert profiles['O0'][key]==profiles['O2'][key],key
        tree(UNIT,'raw/unit');tree(CONT,'raw/continuation')
        result=dict(status='TYPED_SOURCE_BOUND_QUALIFIED_PRIVATE_SAME_WINDOW_AND_OWN_RESTART_PASS_NATIVE_LOCATOR_INTEGRATION_OPEN',
            source_parent='10b3e30694',profiles=profiles,
            implementation='New separately typed fallible source upper bound in existing process module. Existing opaque immutable context supplies exact owner/config/horizon binding and certified prefix; one query locally rebuilds chronological frame envelope with charged terms. No extra accepted field or codec, no existing context constructor or actual source work changes. Every actual source law stays intact. The literal selected point bound costs102 vs4167 actual source work; late cap101 refuses at102 without valid bound.16 owner/config/node/horizon/point/rule/budget controls refuse.',
            private_locator='Body-only candidate keeps public ABI exact: necessary upper sign first, then optionally a conservative positive lower sign from the distinct bound and fresh native affine lower row. Failed/nonpositive bound falls back to actual evaluation with all work retained; exhausted bound propagates refusal. Bound seeds safeguarded interpolation as an inequality only. If final/neighbor lower point still carries only the bound, it must be freshly evaluated before a signed adjacent bracket can be accepted. Final actual upper source mint and all terminal/native raw-reference/closure/phase/remainder/whole rows/inventory gates remain mandatory.',
            qualification='Same original own retry checkpoint remains exact. Full private event composes17919, second-half event19553 within20000. Final actual adjacent signs and fresh final source are present for both. FMR accepts the window; separate native owner reader has exact final bytes, matching O0/O2. Decimal80 independent total inventories pass9 emitted intervals per profile. No model invocation exceeds20seconds. Production locator is unchanged; acceptance still private pending native integration and selected regressions.',
            limits='Independent Decimal80 lower envelope is checked at the literal private lower point. Newly admitted event source has native same-state/error/row gates but its new per-cell independent real128 source check remains open; total inventory alone does not qualify internal source. Full/half physical metric excludes closed epoch time/reference and general future-history norms. Its tiny accepted actual temporal metric is not a time-convergence certificate. Whole goal, original/canonical/general applications remain open.',
            next='Integrate the qualified private locator minimum, then qualify actual same-window native FMR and exact own restart; run existing static/grown controls and genuine phase-refusal/rollback/direct smaller retry. Independently audit the newly admitted event source under unchanged20000/64/256/20seconds limits; retain refusal if that audit exhausts.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_LOWER_BOUND_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_lower_bound.py','science03_lower_bound_probe.f90','science03_lower_bound_patch.py',
            'run_science03_lower_bound_continue.py','run_science03_refine_diagnostic.py','seal_science03_lower_bound.py'):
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
        (RECORD/'SCIENCE03_LOWER_BOUND_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
