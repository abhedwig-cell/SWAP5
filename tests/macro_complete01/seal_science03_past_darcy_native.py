"""Preserve native source proof, old ABI decoder, full controls and exact owner."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'past-darcy-native';CONTRACT=PREVIOUS.parent/'past-darcy-contract'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_PAST_DARCY_NATIVE_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_PAST_DARCY_CONTRACT_EVIDENCE.zip')
        for opt in ('O0','O2'):
            a=load(RAW/(opt+'-audit.json'));assert a['primary_total_before']==9299 and a['primary_total_after']==8261
            assert a['aggregate_diagnostic_work']==[13078,15013,14649] and a['wrong_bindings']==18
            build(load(RAW/(opt+'-build.json')),'unit/'+opt)
            extract=load(RAW/(opt+'-extract.json'));assert extract['native']['returncode']==0
            assert extract['packets']['owner-roundtrip.bin']==a['source_checkpoint_sha256']
            for label in ('source','object','executable'):add('extract/'+opt+'/'+label,extract[label],extract[label+'_sha256'])
            for e in extract['reused_objects']:
                add_source('old-decoder/source/'+e['source_sha256']+'/'+e['source'],e['source'],e['source_sha256'])
                add('old-decoder/objects/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
                for path,digest in e.get('modules',{}).items():add('old-decoder/modules/'+opt+'/'+Path(path).name,path,digest)
            for label in ('full','legacy'):
                control=load(RAW/(opt+'-'+label+'-build.json'));assert control['public_module_exact']
                for key in ('source','object','executable'):add('controls/'+opt+'/'+label+'/'+key,control[key],control[key+'_sha256'])
            source=load(RAW/(opt+'-result.json'));full=load(RAW/(opt+'-full-result.json'));legacy=load(RAW/(opt+'-legacy-result.json'))
            seconds=[r['native']['seconds'] for r in (extract,source,full,legacy)]
            assert max(seconds)<20
            proof=load(CONTRACT/(opt+'-result.json'));assert proof['work']==6382 and proof['seconds']<20
            assert all(s['strictly_Darcy'] for s in proof['targets'][0]['supports'])
            profiles[opt]=dict(audit=a,max_native_seconds=max(seconds),independent=proof)
        assert profiles['O0']['audit']==profiles['O2']['audit']
        tree(RAW,'raw/native');tree(CONTRACT,'raw/independent')
        result=dict(status='NATIVE_PAST_DARCY_CERTIFICATE_EXACT_PHYSICS_ACTIVE_FALLBACK_BINDING_BUDGET_AND_OWNER_QUALIFIED_FMR_OPEN',
            source_parent='7e6d0f5426',profiles=profiles,
            implementation='Existing immutable grown-arrival scratch context now prepares charged per-frame chronological derivative upper bounds and suffix maxima from its already owned literal birth coefficients. Q endpoints bound affine partial references; the maximum with the frozen right derivative covers any ensuing no-growth gap. Earlier positive roots decrease across each segment. Optional unsupported proof retains original full evaluation; construction exhaustion refuses. At each theta_s source query combine that suffix with the current pending-frame derivative upper and existing error/time allowances. A strict whole physical-support ratio bound discharges only old zero-excess supports. Current pending integration, actual active old support and all fresh source/native gates remain.',
            diagnostics='past_darcy_certified and past_darcy_margin name the new proof separately. past_crossing_margin now covers only old supports that needed the original crossing proof; it can remain the no-crossing sentinel when all old supports were discharged. No invented measured source or uncertainty is returned by a bound, and no accepted history/codec/physics/default flag/tolerance/cap changes.',
            qualification='Actual full finer native owner read/write exact before native macro/matrix extraction; decoder uses its pinned archived pre-edit ABI and original objects, no model proposal. O0 checked/trapped and plain O2. At both literal point arguments all14 physical fields, including exact reference/rate/error/cut and active past excess, match full-proof and original-no-plan controls bit for bit.18 wrong bindings refuse. Source and plan budgets one below measured need genuinely refuse without valid output or original owner mutation. Aggregate diagnostic work13078/15013/14649 all below20000 and all native calls below20seconds. Independent continuous-support envelope agrees, including active last support fallback.',
            actual_work='Context preparation2801->2983 (+182 paid once). Near-root source2523->1808 with six old supports certified, active midpoint3975->3470 with five certified and the active sixth fully integrated. One preparation plus both queries9299->8261. Native source-body public ABI is unchanged by the final conservative right-derivative correction, verified before reusing41 unchanged unit objects. Raw pre-edit full-proof control and exact source identities remain preserved.',
            scope='Source-only native qualification in the exact original global-finer six-grown-frame prefix and the independent actual active midpoint. Fresh current source native ABI has not yet been linked/qualified in the full coupled FMR route; its new scratch/result layout requires the affected existing dependency suffix rebuild. Whole temporal/grid/process/options/topology/dynamic-history/field/canonical gates stay open. Default owned-material route remains experimental/off, whole science RouteC and original day66 rootUNKNOWN.',
            next='Refresh the affected modules in the existing registered O0/O2 FMR caches, retaining exact source/object/module provenance. Then qualify only the same globally finer19 native route and own reader within unchanged20000/64/256/20seconds; report actual admission/refusal, independent inventory and fresh point/phase gates. If another budget frontier remains, diagnose that exact stage rather than enlarging caps or starting a broad campaign.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_PAST_DARCY_NATIVE_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_global_prefix_extract.py','science03_global_prefix_extract.f90','run_science03_past_darcy.py',
            'science03_past_darcy_probe.f90','audit_science03_past_darcy_native.py','audit_science03_past_darcy_contract.py','seal_science03_past_darcy_native.py'):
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
        (RECORD/'SCIENCE03_PAST_DARCY_NATIVE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
