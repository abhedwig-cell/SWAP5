"""Correct only the full-support diagnostic; preserve the qualified fresh ABI."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'young-cut-fixed';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_growing_history_exchange.f90'
def run(opt):
    prior=json.loads((ROOT/'bounded-policy'/(opt+'-dependency-build.json')).read_text());entries=prior['objects'];assert prior['complete'] and prior['fresh_compilations']==198
    worker=Path(RES[opt]['path'])/'worker-science03-young-cut-fixed';worker.mkdir();ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h;shutil.copyfile(p,worker/Path(p).name)
    old=next(e for e in entries if e['original_source']==LABEL)
    original=Path(old['source']).read_text(encoding='utf-8');marker='      full_support=rl>=R;boxed=.true.';assert original.count(marker)==1
    helper=(REPO/'tests/macro_complete01/science03_refinement21_cut_enclosure.inc').read_text()
    a=helper.index('      ! The outward lower cut');z=helper.index('    end subroutine',a);replacement=helper[a:z].rstrip('\n')
    src=worker/Path(LABEL).name;src.write_text(original.replace(marker,replacement),encoding='utf-8');obj=worker/(src.stem+'.o')
    flags=[f for f in old['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    (RAW/(opt+'-compile.json')).write_text(json.dumps(cr,indent=2)+'\n');assert cr['returncode']==0,cr
    for p,h in old['modules'].items():assert sha(worker/Path(p).name)==h,'Diagnostic fix changed ABI'
    new=dict(source=str(src),original_source=LABEL,source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),flags=flags,
        compiler_sha256=ch,recipe=cr,compiler_preparation_timeout_seconds=20,modules={str(worker/Path(p).name):h for p,h in old['modules'].items()})
    result=dict(objects=[new if e['original_source']==LABEL else e for e in entries],complete=True,worker=str(worker),compiler_sha256=ch,prior=prior,
        inherited_fresh_source_closure=198,newly_compiled_bodies=1,public_module_bytes_exact=True,
        scope='1diagnostic-only growing body+197actual verified current-interface objects from qualified fresh198closure. Not198newcompilations.',
        physical_rate_error_reference_cut_bounds_work_and_native_layout_changed=False,full_macro_goal_achieved=False)
    (RAW/(opt+'-dependency-build.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'FULL_SUPPORT_DIAGNOSTIC_FIXED_CURRENT198_ABI_EXACT')
if __name__=='__main__':run(sys.argv[1])
