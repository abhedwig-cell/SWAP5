"""Verbatim certificate/cohort/shape helpers with original captured candidate."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-guards';RAW.mkdir(exist_ok=True)
def run(opt):
    b=json.loads((ROOT/'refinement128-cache'/(opt+'-dependency-build.json')).read_text());entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-refinement128-guards-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
    text=(REPO/'tests/macro_complete01/science03_refinement128_guards.f90').read_text()
    original=(REPO/'src/process/macropore/mod_macropore_growing_history_exchange.f90').read_text(encoding='utf-8')
    a=original.index('    subroutine coarse_clock_derivative(');z=original.index('    logical function coarse_whole_Darcy',a);coarse=original[a:z]
    a=original.index('    subroutine source_clock_shape_bounds(');z=original.index('    subroutine diagnose_young_bound',a);shape=original[a:z]
    cert=(REPO/'tests/macro_complete01/science03_refinement128_old_certificate.inc').read_text()
    for label,fragment in (('CERTIFICATE',cert),('COARSE',coarse),('SHAPE',shape)):
        marker='    ! '+label+'_INSERT';assert text.count(marker)==1;text=text.replace(marker,fragment)
    src=worker/'guards.f90';src.write_text(text,encoding='utf-8');obj=worker/'guards.o';exe=worker/'guards.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr)
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    diag=json.loads((ROOT/'refinement128-diagnostic'/(opt+'-result.json')).read_text());folder=Path(diag['folder'])
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt');owner=folder/'point-2754.macro.bin';params=folder/'point-2754.parameters.txt'
    trial=command([exe,inp,owner,params],dest)
    r.update(object=str(obj),object_sha256=sha(obj),link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),trial=trial,
        owner_sha256=sha(owner),parameters_sha256=sha(params),input_sha256=sha(inp),verbatim_certificate_sha256=sha(REPO/'tests/macro_complete01/science03_refinement128_old_certificate.inc'))
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,trial['stdout'],flush=True)
if __name__=='__main__':run(sys.argv[1])
