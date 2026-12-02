"""Preserve private necessary upper sign ordering, refusal and exact process input."""
import hashlib,json,zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
CONT=PREVIOUS.parent/'source-receipt-continuation'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_UPPER_FIRST_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_SOURCE_RECEIPT_EVIDENCE.zip')
        for opt in ('O0','O2'):
            baseline=load(CONT/(opt+'-result.json'))
            capture=load(CONT/(opt+'-upper-first-capture.json'))
            ordered=load(CONT/(opt+'-upper-first-candidate.json'))
            assert capture['ordering_only_candidate'] and capture['public_modules_exact']
            assert capture['native']['stdout']==ordered['native']['stdout']
            assert capture['reader']['stdout']==ordered['reader']['stdout']
            root=Path(capture['folder'])
            snapshots={}
            for label in ('private-half-macro.bin','private-half-matrix.bin'):
                assert (root/label).read_bytes()==(root/'read'/label).read_bytes()
                snapshots[label]=dict(sha256=sha(root/label),bytes=(root/label).stat().st_size)
            assert snapshots['private-half-macro.bin']['sha256']=='d51aa80b5a5e8d8d8c22e7631d79413eae0504f62d5a876b18e2f7f12be2a38f'
            assert snapshots['private-half-matrix.bin']['sha256']=='204d57e2952518ecc732a9b5693c2883110f45f80d61b76d4d630c10191987e3'
            for d,kind in ((ordered,'candidate'),(capture,'capture')):
                assert not d['diagnostics_only']
                assert d['native']['returncode']!=0 and d['reader']['returncode']==d['native']['returncode']
                assert max(d['native']['seconds'],d['reader']['seconds'])<20
                folder=Path(d['folder'])
                assert sha(folder/'retry.bin')==baseline['retry_sha256']
                for where in (folder,folder/'read'):
                    assert sha(where/'refusal-owner.bin')==baseline['retry_sha256']
                    for before in where.glob('step*-before.bin'):
                        assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
                assert '20001' in d['native']['stdout'] and 'grown-past-clock-bound' in d['native']['stdout']
                for e in {e['original']:e for e in d['replacements']}.values():
                    add('private/'+opt+'/'+kind+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                    add('private/'+opt+'/'+kind+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
                add('executables/'+opt+'/'+kind+'.exe',d['executable'],d['executable_sha256'])
                tree(folder,'raw/'+opt+'/'+kind)
                add('results/'+opt+'-'+kind+'.json',CONT/(opt+'-upper-first-'+('capture' if kind=='capture' else 'candidate')+'.json'))
            b=capture['capture_build']
            add('source/capture.f90',b['source'],b['source_sha256'])
            add('objects/'+opt+'/capture.o',b['object'],b['object_sha256'])
            build(load(CONT/(opt+'-build.json')),'continuation/'+opt)
            preflights=[t.split()[1:] for t in ordered['native']['stderr'].splitlines() if t.lstrip().startswith('ARRIVAL_PREFLIGHT_DIAGNOSTIC')]
            target=[t for t in preflights if float(t[-2])==1+3*2**-19 and float(t[-1])==2**-20]
            assert len(target)==1 and target[0][1]=='4579' and 'upper-root-sign-not-negative' in target[0]
            actual=[l for l in ordered['native']['stderr'].splitlines() if l.lstrip().startswith('REFINE_ROOT_PREPARATION')]
            assert any(l.lstrip().startswith('REFINE_BOUNDARY_ROW') and '19713' in l for l in ordered['native']['stderr'].splitlines())
            profiles[opt]=dict(snapshots=snapshots,preflight=target[0],root_preparations=actual,
                private_first_half_begin=1+3*2**-19,private_first_half_end=1+7*2**-20,
                retry_sha256=baseline['retry_sha256'],max_native_seconds=max(ordered['native']['seconds'],ordered['reader']['seconds'],capture['native']['seconds'],capture['reader']['seconds']))
        assert profiles['O0']['snapshots']==profiles['O2']['snapshots']
        assert profiles['O0']['preflight']==profiles['O2']['preflight']
        result=dict(status='PRIVATE_UPPER_FIRST_PREFLIGHT_SAVES_WORK_FIRST_HALF_PASSES_SECOND_HALF_REFUSES',
            source_parent='93da43abd6',profiles=profiles,
            contract='A valid upper residual>=0 violates the existing strict upper-negative bracket requirement regardless of the lower value. Test that necessary sign first and refuse this bracket without computing its lower endpoint. This proves neither global root nonexistence nor an admitted event. All actual source/error/root/fresh-source gates and one shared20000 counter remain.',
            qualification='Private body replacement only; public modules exact. O0 checked/trapped and plain O2. Same own accepted retry checkpoint and exact full-owner rollback/direct-own-reader equivalence. Capture adds no model source work and has exact stdout against the ordering-only route. Each native invocation below20seconds.',
            actual='No-bracket preflight7858->4579. First private half now completes. Second half reaches actual adjacent opposite signed native times with19713 work; mandatory final fresh source then exhausts20000 and refuses. Whole FMR window has no candidate and is not committed.',
            snapshot_scope='The exact private first-half macro codec packet and matrix bit packet are preserved as process input for a focused diagnostic. They are not a full native FMR owner, accepted host checkpoint or new serialization contract.',
            next='Independently replay this exact private input, derive and test a conservative inexpensive positive lower-endpoint sign bound, retaining final actual adjacent signs and mandatory final fresh source. Prototype and contract first; unchanged physics, tolerance, budget and route limits. Do not waive temporal phase disagreement.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_UPPER_FIRST_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_refine_diagnostic.py','science03_capture_private_arrival.f90','seal_science03_upper_first.py'):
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
        (RECORD/'SCIENCE03_UPPER_FIRST_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
