"""Preserve the own-restart continuation budget frontier and bounded reuse contract."""
import hashlib
import json
import zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_retry_continue import RAW
from audit_science03_time_refine import inventory


def load(p):return json.loads(Path(p).read_text())


def run():
    name='SCIENCE03_RETRY_CONTINUE_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_ADJACENT_INTEGRATED_EVIDENCE.zip')
        for opt in ('O0','O2'):
            b=load(RAW/(opt+'-build.json'));r=load(RAW/(opt+'-result.json'));root=Path(r['folder'])
            assert r['status']=='OWN_RETRY_CONTINUATION_REFUSED_REQUIRES_DIAGNOSIS'
            assert len(r['runs'])==2 and all(x['returncode']!=0 and x['seconds']<20 for x in r['runs'])
            digest=r['retry_sha256']
            for mode in ('write','read'):
                for label in ('step002-before.bin','step002-after.bin','refusal-owner.bin'):
                    assert sha(root/mode/label)==digest
            d=load(RAW/(opt+'-diagnostic.json'));assert d['diagnostics_only'] and d['public_modules_exact']
            assert d['native']['stdout']==r['runs'][0]['stdout'] and d['native']['seconds']<20
            lines=[t.split()[1:] for t in d['native']['stderr'].splitlines() if t.lstrip().startswith('REFINE_ROOT_PREPARATION')]
            assert len(lines)==1 and lines[0][0]=='19613'
            left=[t.split()[1:] for t in d['native']['stderr'].splitlines() if t.lstrip().startswith('REFINE_PREPARATION_SOURCE')]
            assert len(left)==1 and left[0][:3]==['19630','369','F']
            assert float(lines[0][3])>0>float(lines[0][4])
            rows=inventory(r['runs'])
            profiles[opt]=dict(retry_sha256=digest,root=lines[0],left_source=left[0],independent_inventory=rows,
                seconds=[x['seconds'] for x in r['runs']]+[d['native']['seconds']])
            for e in b['objects']:
                add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
                add('objects/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
                for path,sha256 in e.get('modules',{}).items():add('modules/'+opt+'/'+Path(path).name,path,sha256)
            add('executables/'+opt+'.exe',b['executable'],b['executable_sha256'])
            # Only the last compile of a given private module is linked.
            for e in {e['original']:e for e in d['replacements']}.values():
                add('private/'+opt+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                add('private/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            add('executables/'+opt+'-diagnostic.exe',d['executable'],d['executable_sha256'])
        for key in ('retry_sha256','root','left_source'):assert profiles['O0'][key]==profiles['O2'][key]
        contract=dict(scope='Proposal-local immutable chronological query plan for the exact existing constant-geometry positive source rule; no accepted-history truncation/compression or physical wall atomization.',
            identity='Pin exact original history/config/node/epoch/revision/lineage and allowed past horizon. Wrong origin/config/time or failed preparation invalidates the plan and refuses; no renewal of the same proposal budget.',
            algebra='T(birth) is the same inherited sqrt term plus completed-frame positive source quadrature roots and at most one partial affine frame. Prepare constant validation/geometry factors, exact completed-frame seed/length/anchor data and frame ownership once. Query the actual partial frame with the original elapsed/duration deficit and frozen source nodes. Preserve anchored age arithmetic and original positive pair-sum order where possible.',
            bounds='No absolute rounded birth date. Retain the current whole-frame birth-time allowance and explicit positive-sum FP allowance, plus any new preparation rounding. Prove a uniform allowance for the full selected frame; compare it to existing past_query_error and propagate unchanged source-error and2e-15cell/CP,2e-14inventory gates. No sampled maximum substitution or tolerance relaxation.',
            budget='Charge every real preparation scan/coefficient and every evaluated term/query to the same20000counter, including all failed static preflights/root probes/fresh terminal/closure/phase/remainder work. Cache validation may be reused only for the exact immutable proposal owner/config. No cached whole source result replacing fresh final gates, no accepted state/cache serialization, no extra admission pool.',
            qualification='First test literal uncached/cached chronological values and errors at original accepted and private-frame boundaries and interior young births, with O0/O2, wrong-identity/horizon/unsupported-geometry/late-budget refusal and direct smaller retry. Then qualify the same current own retry continuation, exact rollback/native restart and existing selected static/grown controls. Preserve original raw history and negative evidence. Max20seconds per selected route; no field periods or broad solver campaign.')
        result=dict(status='OWN_RETRY_CONTINUATION_BUDGET_FRONTIER_AND_CHRONOLOGICAL_REUSE_CONTRACT',profiles=profiles,
            source_parent='06a10fd67e',finding='The exact smaller retry checkpoint is reproduced, but the next own step and its separate-process restart refuse before exposing a candidate. All full-owner native bytes remain identical. Adjacent signed root takes19613work; mandatory preparation reaches19630 before the left-source query, which has only370work remaining and cannot complete. Last source stage name grown-past-zero-crossing is a stopped stage, not evidence of physical failure of that proof. Fixed20000work and all fresh gates remain unchanged.',
            next_contract=contract,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        p=RECORD/'SCIENCE03_RETRY_CONTINUE_QUALIFICATION.json';p.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',p)
        for p in RAW.rglob('*'):
            if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
        for label in ('run_science03_retry_continue.py','science03_retry_continue_probe.f90','run_science03_refine_diagnostic.py','seal_science03_retry_continue.py'):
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
        (RECORD/'SCIENCE03_RETRY_CONTINUE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
