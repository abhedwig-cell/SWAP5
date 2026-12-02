"""Preserve literal temporal refusal, whole-owner restore and direct smaller retry."""
import hashlib
import json
import zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_refine_retry import RAW,PARENT
from audit_science03_time_refine import inventory


def load(p):return json.loads(Path(p).read_text())


def run():
    name='SCIENCE03_REFINE_RETRY_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
    try:
        prior('SCIENCE03_TIME_REFINEMENT_EVIDENCE.zip')
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-candidate-build.json'));r=load(RAW/(opt+'-result.json'));root=Path(r['folder'])
            assert r['status']=='REFINE_TRUE_PHASE_REFUSAL_ROLLBACK_SMALLER_RETRY_EXACT'
            assert all(x['returncode']==0 and x['seconds']<20 for x in r['runs'])
            assert 'REFINE_LITERAL_PHASE_REFUSAL_PASS' in r['runs'][0]['stdout']
            assert sha(root/'reject-retry/step001-before.bin')==r['checkpoint_sha256']
            assert sha(root/'reject-retry/step001-after.bin')==r['checkpoint_sha256']
            assert sha(root/'reject-retry/refusal-owner.bin')==r['checkpoint_sha256']
            assert sha(root/'reject-retry/retry.bin')==sha(root/'direct/retry.bin')==r['retry_sha256']
            errors=[]
            for x in r['runs']:
                errors.append([line.split()[1:] for line in x['stderr'].splitlines() if line.lstrip().startswith('REFINE_ACTUAL_TEMPORAL')])
            assert len(errors[0])==2 and len(errors[1])==1
            assert float(errors[0][0][2])>1e300
            assert errors[0][1]==errors[1][0] and 0<=float(errors[1][0][2])<=1
            rows=inventory(r['runs'])
            profiles[opt]=dict(checkpoint_sha256=r['checkpoint_sha256'],retry_sha256=r['retry_sha256'],
                actual_temporal=errors,independent_inventory=rows,seconds=[x['seconds'] for x in r['runs']])
            for e in b['objects']:
                add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
                add('objects/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
                for path,digest in e.get('modules',{}).items():add('modules/'+opt+'/'+Path(path).name,path,digest)
            for e in b['candidate_replacements']:
                add('private/'+opt+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                add('private/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            add('executables/'+opt+'.exe',b['executable'],b['executable_sha256'])
        for k in ('checkpoint_sha256','retry_sha256','actual_temporal'):
            assert profiles['O0'][k]==profiles['O2'][k],k
        for p in RAW.rglob('*'):
            if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
        for label in ('run_science03_refine_retry.py','science03_refine_retry_probe.f90','seal_science03_refine_retry.py'):
            add('runners/'+label,REPO/'tests/macro_complete01'/label)
        result=dict(status='TEST_ONLY_ADJACENT_SEARCH_TRUE_PHASE_REFUSAL_ROLLBACK_AND_DIRECT_SMALLER_RETRY_EXACT',
            profiles=profiles,source_parent='c238257e30',max_work=20000,route_limit_seconds=20,
            scope='Literal own native checkpoint, actual full/half discrete phase disagreement, exact full-owner byte preservation, no rejected candidate, then half-duration retry. Fresh process direct smaller retry matches all committed bytes O0/O2. Decimal80 inventory and actual raw temporal error, not unused huge diagnostic sentinel. Root search candidate only; original source/history/codec/tolerances/defaults unchanged. Independent source oracle for these new histories and general time/physical convergence remain open.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        p=RECORD/'SCIENCE03_REFINE_RETRY_QUALIFICATION.json';p.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',p)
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
        receipt=dict(archive=name,sha256=sha(RECORD/name),bytes=(RECORD/name).stat().st_size,
            logical_files=len(files),new_blobs=len(written),external_files=sum('archive' in r for r in files),
            verification='All actual new/external members read and SHA256-checked; all owner archives SHA256-checked.',full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_REFINE_RETRY_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
