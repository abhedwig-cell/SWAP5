"""Seal actual seven-grown native snapshot, refusal controls and independent frontier."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'seven-event';COUPLED=PREVIOUS.parent/'past-darcy-coupled19'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_SEVEN_EVENT_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_UPPER_SIGN_PRIVATE_EVIDENCE.zip')
        audit=load(RAW/'audit.json');assert audit['status'].startswith('SEVEN_GROWN_NATIVE_EVENT_AND_ELIGIBILITY')
        for opt in ('O0','O2'):
            n=load(RAW/(opt+'-native.json'));assert n['native']['returncode']==0
            for key in ('source','object','executable','input'):add('event/'+opt+'/'+key,n[key],n[key+'_sha256'])
            for e in n['reused_objects']:
                add_source('reused/source/'+e['source_sha256']+'/'+e['source'],e['source'],e['source_sha256'])
                add('reused/objects/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            oracle=load(RAW/(opt+'-oracle.json'));assert oracle['native']['returncode']!=0
            add('original-oracle/'+opt+'/exe',oracle['executable'],oracle['executable_sha256'])
            for kind in ('bracket','smooth','weighted'):
                o=load(RAW/(opt+'-'+kind+'-oracle.json'))
                for key in ('source','executable'):add('independent/'+opt+'/'+kind+'/'+key,o[key],o[key+'_sha256'])
                add('independent/'+opt+'/'+kind+'/rule',o['rule'],o['rule_sha256'])
            for kind in ('adjacent-receipt-diagnostic-capture','adjacent-receipt-invalid-day','adjacent-receipt-invalid-prefix'):
                cp=COUPLED/(opt+'-'+kind+'.json');c=load(cp);assert c['public_module_exact']
                for key in ('source','object','executable'):add('controls/'+opt+'/'+kind+'/'+key,c[key],c[key+'_sha256'])
                if 'capture' in kind:
                    assert c['native']['returncode']==c['reader']['returncode']==0
                    cb=c['capture_build']
                    for key in ('source','object'):add('capture/'+opt+'/'+key,cb[key],cb[key+'_sha256'])
                else:assert c['native']['returncode']==c['reader']['returncode']!=0
                add('controls/'+opt+'/'+kind+'/result.json',cp);tree(Path(c['folder']),'raw/'+opt+'/'+kind)
        tree(RAW,'raw/seven-event')
        result=dict(status='SEVEN_GROWN_NATIVE_REPLAY_AND_EXACT_RECEIPT_INVALIDATION_QUALIFIED_FULL_INDEPENDENT_SOURCE_WORK_FRONTIER_RETAINED',
            source_parent='7019068222',audit=audit,
            native='Read-only exact native macro codec/matrix packet capture of the actual first private half-owner at1+7*2^-20. Full original trajectory stdout and all original S5 owners unchanged; write/read captures exact O0/O2. Fresh process event replay from that owner locates the actual adjacent signed bracket and native source/rows/preparation at18585root/18810wholepreparation work, original authority unchanged. Independent Decimal80 lower SAT source/cell and total inventory pass. Upper source uncertainty is explicitly not independently qualified.',
            invalidation='Separate private controls invalidate only the local receipt eligibility day or exact ending-work metadata. Both O0/O2 and own reader fall back to an actual fresh source, genuinely exhaust20001 in grown-past-zero-crossing, and preserve the original accepted/refused owner and every before/after trial byte. No falsely reused candidate or cache.',
            independent='Immutable original real128/poly4 source check genuinely exhausts20k. A single safeguarded actual-bracket old support root reduces its old-side work10833->8317 and retains width<=2^-64 within64iterations, but still refuses young work. Analytically smoother poly8 worsens the control too and is rejected. A distinct positive Jacobi x^(2alpha) factor with exact Darcy polynomial integrates the same physical excess and verifies moments0..2n-1 to5e-30; still refuses the current seven-grown case. Previous five-grown case finishes with17463work for bracketed poly4 and19815for weighted rule, while its inherited sub-ULP mismatch remains preserved in its original accepted archive. All1e-24 coarse/fine thresholds,20kactualwork/64roots/256boxes/20seconds preserved. No completed seven-grown full source integral or source-uncertainty certificate is claimed.',
            scope='Private locator only. Working production/science source remains unchanged at01296f74db. No canonical reconciliation, full time/grid/process/options/topology/history/application admission or original field periods. Event-time convergence remains open; original day66 UNKNOWN; Route C.',
            next='Stop unconstrained map/order trials. Analyze the exact partial chronological-reference mean near the frozen source-rule birth scales; derive bounded positive source enclosure or stable divided differences with independent budget accounting. Independently qualify actual source uncertainty/upper cell before minimal working-source integration and the same original native route.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_SEVEN_EVENT_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_upper_sign.py','run_science03_seven_event.py','science03_seven_event_probe.f90',
            'run_science03_seven_bracket_oracle.py','science03_bracketed_polynomial_oracle.f90','science03_smooth_polynomial_oracle.f90',
            'science03_weighted_source_oracle.f90','audit_science03_seven_event.py','seal_science03_seven_event.py'):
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
        (RECORD/'SCIENCE03_SEVEN_EVENT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
