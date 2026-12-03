"""Integrate sealed mathematical bodies and validate the official198source ABI."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-runtime'
CHANGED=('src/process/macropore/mod_macropore_arrival_source.f90','src/runtime/mod_macropore_arrival_location.f90')

def load(p):return json.loads(Path(p).read_text())
def prepare():
    RAW.mkdir(exist_ok=False);prior=load(ROOT/'arrival15-policy/O0-dependency-build.json');old=load(ROOT/'young14-runtime/O0-dependency-build.json')
    rows=[]
    for label in CHANGED:
        e=next(e for e in prior['objects'] if e['original_source']==label)
        baseline=next(e for e in old['objects'] if e['source']==label)
        assert sha(REPO/label)==baseline['source_sha256'] and sha(e['source'])==e['source_sha256']
        other=next(e for e in load(ROOT/'arrival15-policy/O2-dependency-build.json')['objects'] if e['original_source']==label)
        assert other['source_sha256']==e['source_sha256']
        before=RAW/('before-'+Path(label).name);before.write_bytes((REPO/label).read_bytes())
        private=RAW/('qualified-'+Path(label).name);private.write_bytes(Path(e['source']).read_bytes())
        text=private.read_text(encoding='utf-8');removed=[]
        if label==CHANGED[0]:
            lines=text.splitlines(keepends=True)
            removed=[l for l in lines if "write(*,*)'ARRIVAL15_YOUNG_BOX '" in l];assert len(removed)==1
            text=''.join(l for l in lines if l not in removed)
            marker='    if(keep_exact)then\n';assert text.count(marker)==1
            text=text.replace(marker,marker+'''      if(limit==0)then
        report%status=2;report%work_used=1;return
      endif
      if(limit<1.or.limit>20000)return
''',1)
        assert 'ARRIVAL15_' not in text
        (REPO/label).write_text(text,encoding='utf-8')
        rows.append(dict(source=label,before_sha256=sha(before),qualified_sha256=sha(private),integrated_sha256=sha(REPO/label),removed_diagnostic_statements=removed))
    receipt=dict(sources=rows,only_change_from_qualified_bodies='Remove one diagnostic write and explicitly reject invalid exact-prefix work limits; location body byteexact.',
        public_optional_argument='retain_exact_prefix default false',caller='only explicit policy2selects true',full_macro_goal_achieved=False)
    (RAW/'integration.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

def run(opt):
    prior=load(ROOT/'arrival15-policy'/(opt+'-dependency-build.json'));entries=prior['objects'];assert prior['complete'] and len(entries)==198
    number=1
    while (Path(RES[opt]['path'])/f'worker-science03-arrival15-runtime-{number:03d}').exists():number+=1
    ch=sha(COMPILER);worker=Path(RES[opt]['path'])/f'worker-science03-arrival15-runtime-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        if e['original_source'] not in CHANGED:assert sha(REPO/e['original_source'])==e['source_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    updated=[]
    for e in entries:
        label=e['original_source']
        if label in CHANGED:
            src=REPO/label;obj=worker/(src.stem+'.o')
            flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
            cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
            (RAW/(opt+'-'+src.stem+'-compile.json')).write_text(json.dumps(cr,indent=2)+'\n');assert cr['returncode']==0,cr
            for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'Official body changed qualified public ABI'
            q=dict(source=label,original_source=label,source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),flags=flags,
                compiler_sha256=ch,recipe=cr,compiler_preparation_timeout_seconds=20,modules={str(worker/Path(p).name):h for p,h in e['modules'].items()})
        else:q=dict(e,source=label,unchanged_source_object_module_compiler_hashes_verified=True)
        updated.append(q)
    result=dict(objects=updated,complete=True,worker=str(worker),compiler_sha256=ch,prior=prior,public_module_bytes_exact=True,
        scope='Complete official198sourceABI:2newly compiled official bodies+196actual verified unchanged objects from fresh qualified198interfaceclosure. No old-interface object reused; not a claim of198newcompilations.',
        full_macro_goal_achieved=False)
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'OFFICIAL198_ABI_EXACT_TO_QUALIFIED_INTERFACE')

if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1])
