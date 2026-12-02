"""Read-only literal private prefix replay; no physical candidate publication."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'five-event';RAW.mkdir(exist_ok=True)
CONT=PREVIOUS.parent/'lower-bound-integrated'
def run(opt):
    b=json.loads((CONT/(opt+'-build.json')).read_text())
    capture=json.loads((PREVIOUS.parent/'source-receipt-continuation'/(opt+'-upper-first-capture.json')).read_text())
    folder=Path(RES[opt]['path'])/'worker-science03-five-event';folder.mkdir(exist_ok=True)
    objects=b['objects'][:-1]
    for e in objects:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e.get('modules',{}).items():
            assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    source=REPO/'tests/macro_complete01/science03_five_event_probe.f90';obj=folder/'probe.o'
    flags=[f for f in b['objects'][-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
    compile_result=command([COMPILER,*flags,'-c',source,'-o',obj],folder)
    assert compile_result['returncode']==0,compile_result
    exe=folder/'probe.exe';link=command([COMPILER,*flags,*[e['object'] for e in objects],obj,'-o',exe],folder)
    assert link['returncode']==0,link
    inp=PREVIOUS.parent/'grown-interval'/(opt+'-input.txt')
    result=command([exe,inp,RAW,capture['folder']],RAW)
    data=dict(native=result,compile=compile_result,link=link,source=str(source),source_sha256=sha(source),
        object=str(obj),object_sha256=sha(obj),executable=str(exe),executable_sha256=sha(exe),
        reused_objects=objects,capture=str(PREVIOUS.parent/'source-receipt-continuation'/(opt+'-upper-first-capture.json')),
        input=str(inp),input_sha256=sha(inp),full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(data,indent=2)+'\n')
    print(result['stdout']);assert result['returncode']==0,result
if __name__=='__main__':run(sys.argv[1])
