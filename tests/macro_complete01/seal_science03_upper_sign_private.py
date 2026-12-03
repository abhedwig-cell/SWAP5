"""Preserve genuine coupled refusals and private successful uniform refinement."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'past-darcy-coupled19'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_UPPER_SIGN_PRIVATE_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_PAST_DARCY_NATIVE_EVIDENCE.zip')
        audit=load(RAW/'audit.json');assert audit['status'].startswith('PRIVATE_EXACT_ABI_SIXTEEN')
        for opt in ('O0','O2'):
            build(load(RAW/(opt+'-build.json')),'native/'+opt)
            b=load(RAW/(opt+'-result.json'));assert all(r['returncode']!=0 and '20001' in r['stdout'] for r in b['runs'])
            d=load(RAW/(opt+'-diagnostic.json'));assert d['diagnostics_only'] and d['public_modules_exact']
            for e in {e['original']:e for e in d['replacements']}.values():
                add('diagnostic/'+opt+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                add('diagnostic/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            add('diagnostic/'+opt+'/exe',d['executable'],d['executable_sha256'])
            for kind in ('upper-sign','upper-sign-diagnostic','adjacent-receipt-diagnostic'):
                cp=RAW/(opt+'-'+kind+'.json')
                if kind=='upper-sign-diagnostic' and not cp.exists():continue
                c=load(cp);assert c['public_module_exact']
                for key in ('source','object','executable'):add('private/'+opt+'/'+kind+'/'+key,c[key],c[key+'_sha256'])
                if kind.startswith('adjacent'):assert c['native']['returncode']==c['reader']['returncode']==0
                else:assert c['native']['returncode']==c['reader']['returncode']!=0
        tree(RAW,'raw')
        result=dict(status='PRIVATE_UPPER_BRACKET_BOUND_AND_FRESH_ADJACENT_RECEIPT_COMPLETE_UNIFORM19_TARGET_TIME_CONVERGENCE_OPEN',
            source_parent='01296f74db',audit=audit,
            baseline='New strict old-support Darcy certificate now composes the full private arrival at19585 work; true FMR refusal remains in first-half ordinary source after6517-work unbracketed arrival preflight.3 original accepted owners and refused full owner remain exact O0/O2 and own reader.',
            upper_sign='Private locator body reuses existing independently qualified typed whole-source upper bound, only after exact grown-family/context binding and only at initial upper endpoint. A strictly positive padded boundary residual lower bound disproves the necessary strict negative endpoint sign. It returns existing boundary-root-not-bracketed without a measured source or candidate. UNKNOWN falls back to actual source under remaining paid budget; exhaustion refuses. Final root signs, preparation, source/rows, inventories and phase gates untouched. Native comparisons with actual existing source show bound<=actual, active negative-upper points retain full evaluations. First half preflight6517->3208.',
            receipt='Upper-sign-only control reaches second half and genuinely exhausts at20001 during duplicate final source after measured adjacent opposite signs. New private rule mints existing opaque receipt for actual adjacent neighbor queries (+1 paid). Reuse only if last successful actual query day is exact final negative hi and its paid ending prefix equals current used work. Any intervening query/work, different point or invalid receipt retains fresh fallback. Existing consumer independently rebinds origin matrix/macro/parameter, exact point/quadrature, context and paid prefix and consumes once. No accepted cache/codec or synthetic source. Existing owner contract implementation unchanged.',
            qualification='Both checked/trapped O0 and plain O2 private bodies have exact original public module bytes.16 nominal2^-19 proposals from the original start reach fixed endpoint1+2^-15. Own fresh-process reader from first new checkpoint reproduces all subsequent native owners and final owner exactly; first3 original states exact. Maximum reported physical-route work19250. All native calls below20seconds. Independent Decimal80 full inventories,72 ordinary SAT source/cell/pool/SPD pressure checks, actual adjacent opposite signs and bound-vs-actual checks pass. No source/cap/tolerance/default/physics change.',
            limitations='Private candidate only, not working-source integration or canonical admission. New seven-grown half-history independent source/cell oracle and receipt-specific invalidation/forced-fresh control still required. Event closure remains4.02996773864e-7days above independent continuum upper bound, so no event-time convergence. Whole time/grid/process/options/topology/history/field application gates remain open. No original field periods launched; original day66 UNKNOWN; Route C.',
            next='Capture exact seven-grown private half-owner read-only; independently qualify actual old/young source and event rows within fixed caps. Test receipt invalidation against forced-fresh refusal. Only then integrate minimal locator body, refresh exact ABI cache in place and repeat same original uniform route, no broad campaign.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_UPPER_SIGN_PRIVATE_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_upper_sign.py','science03_upper_sign_patch.py','science03_adjacent_receipt_patch.py',
            'audit_science03_upper_sign.py','run_science03_refine_diagnostic.py','seal_science03_upper_sign_private.py'):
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
        (RECORD/'SCIENCE03_UPPER_SIGN_PRIVATE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
