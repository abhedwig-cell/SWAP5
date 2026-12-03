"""Decode each literal captured candidate; no new material source request."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-diagnostic'
def run(opt):
    prior=json.loads((RAW/(opt+'-result.json')).read_text());b=prior['build'];entries=b['objects'];worker=Path(RES[opt]['path'])/('worker-science03-'+RAW.name+'-frames');worker.mkdir()
    src=REPO/'tests/macro_complete01/science03_arrival15_frames.f90';obj=worker/'frames.o';exe=worker/'frames.exe';rsp=worker/'link.rsp'
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    runs={}
    for p in Path(prior['folder']).glob('point-*.macro.bin'):
        trial=command([exe,p],RAW);assert trial['returncode']==0,trial
        runs[p.stem]=dict(input=str(p),input_sha256=sha(p),trial=trial)
    r=dict(build=b,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,link_response=str(rsp),link_response_sha256=sha(rsp),
        executable=str(exe),executable_sha256=sha(exe),runs=runs)
    (RAW/(opt+'-frames.json')).write_text(json.dumps(r,indent=2)+'\n');print(opt,'CAPTURED_CANDIDATES_NATIVE_ROUNDTRIP_EXACT',len(runs))
if __name__=='__main__':run(sys.argv[1])
